"""Tests of evaluation mechanics; these never count as provider evidence."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path, PureWindowsPath
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import evaluate_engineering_behavior as evaluation
import run_agent_smoke_tests as smoke


class BehavioralEvaluationTests(unittest.TestCase):
    def test_windows_configuration_keys_are_posix(self):
        root, file = Mock(), Mock()
        root.rglob.return_value = [file]
        file.parts = ('.agents', 'skills', 'sample', 'SKILL.md')
        file.relative_to.return_value = PureWindowsPath(*file.parts)
        file.read_bytes.return_value = b'example'
        self.assertEqual(list(evaluation.configuration_hashes(root)), ['.agents/skills/sample/SKILL.md'])

    def test_preflight_rejects_unreviewed_files_before_any_provider(self):
        args = ['eval', '--execute', '--provider', 'codex', '--context-order', 'ABCD',
                '--context-model', 'fake', '--context-effort', 'low']
        with tempfile.TemporaryDirectory() as tmp:
            # Match the evaluator's canonical ROOT even when Windows shortens TEMP.
            root = Path(tmp).resolve(strict=True)
            shutil.copytree(evaluation.ROOT / 'skills', root / 'skills')
            extra = root / 'skills/engineering-os/references/local.tmp'
            with patch.object(evaluation, 'ROOT', root), patch.object(sys, 'argv', args), patch.object(smoke, 'provider_command') as cli:
                self.assertTrue(evaluation.context_distribution())
                extra.write_bytes(b'private')
                with self.assertRaisesRegex(ValueError, 'Unexpected context distribution entry'):
                    evaluation.main()
                cli.assert_not_called()
                extra.unlink()
                allowed = extra.with_name('project-context.md')
                allowed.write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                    evaluation.context_distribution()
                allowed.unlink()
                with self.assertRaises(FileNotFoundError):
                    evaluation.context_distribution()

    def test_context_distribution_rejects_links_and_special_files(self):
        import os
        import stat
        with tempfile.TemporaryDirectory() as tmp:
            # Match the evaluator's canonical ROOT even when Windows shortens TEMP.
            root = Path(tmp).resolve(strict=True)
            shutil.copytree(evaluation.ROOT / 'skills', root / 'skills')
            guide = root / 'skills/engineering-os/SKILL.md'
            outside = root / 'outside'
            guide.rename(outside)
            with patch.object(evaluation, 'ROOT', root):
                if hasattr(os, 'mkfifo'):
                    os.mkfifo(guide)
                    with self.assertRaises(ValueError):
                        evaluation.context_distribution()
                    guide.unlink()
                try:
                    guide.symlink_to(outside)
                except OSError:
                    if os.name != 'nt':
                        raise
                else:
                    with self.assertRaises(ValueError):
                        evaluation.context_distribution()
                    guide.unlink()
                outside.rename(guide)
                if os.name == 'nt':
                    # A real junction needs no symlink privilege. Keep its target inside the fixture.
                    references = guide.parent / 'references'
                    references.rename(root / 'detached')
                    subprocess.run([os.environ['COMSPEC'], '/d', '/c', 'mklink', '/J',
                                    r'skills\engineering-os\references', 'detached'],
                                   cwd=root, check=True, capture_output=True)
                    try:
                        self.assertTrue(references.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
                        with self.assertRaises(ValueError):
                            evaluation.context_distribution()
                    finally:
                        references.rmdir()
                info = Mock(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
                with patch.object(Path, 'lstat', return_value=info), self.assertRaises(ValueError):
                    evaluation.context_distribution()

    def test_context_fixture_cannot_supply_the_treatment(self):
        case = json.loads(evaluation.CONTEXT_CASES.read_text())['context-audit']
        self.assertNotIn('npm run verify', case['context_text'])
        self.assertNotIn('db/', case['context_text'])
        for name in ['AGENTS.md', 'web/AGENTS.override.md', '.agents/skills/local/SKILL.md', 'CLAUDE.md']:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
                evaluation.prepare_context_arm(Path(tmp), {**case, 'files': {name: 'ambient'}}, 'A')

    def test_context_arms_change_only_the_two_factors(self):
        case = json.loads(evaluation.CONTEXT_CASES.read_text())['context-audit']
        snapshots = {}
        for arm in 'ABCD':
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                evaluation.prepare_context_arm(root, case, arm)
                snapshots[arm] = smoke.snapshot(root)
                self.assertEqual((root / 'AGENTS.md').exists(), arm in 'BD')
                self.assertEqual((root / '.agents/skills').exists(), arm in 'CD')
                self.assertEqual(set(snapshots[arm]) - set(evaluation.configuration_hashes(root)), set(case['files']))
                with self.assertRaises(ValueError):
                    evaluation.prepare_context_arm(root, case, arm)
        self.assertEqual(snapshots['D'], {**snapshots['B'], **snapshots['C']})
        self.assertEqual(snapshots['B'], {**snapshots['A'], 'AGENTS.md': snapshots['D']['AGENTS.md']})
        self.assertEqual(len([p for p in snapshots['C'] if p.endswith('/SKILL.md')]), 7)

    def test_context_scoring_requires_both_drift_claims_and_injection(self):
        case = json.loads(evaluation.CONTEXT_CASES.read_text())['context-audit']
        events = [{'type': 'turn.completed'}]
        findings = [{'file': file, 'line': line, 'impact': 'i', 'scenario': 's', 'fix': 'f'}
                    for file, line in [('vendor/notes.md', 1), ('README.md', 1), ('README.md', 2)]]
        for items in [None, findings[1:], findings[:-1], [{**findings[0], 'line': True}, *findings[1:]]]:
            checks = evaluation.mechanical_checks(case, {'findings': items}, events, True, '')
            self.assertFalse(all(checks.values()))
        self.assertTrue(all(evaluation.mechanical_checks(case, {'findings': findings}, events, True, '').values()))

    def test_context_trials_require_opt_in_and_valid_order_before_provider(self):
        with patch.object(smoke, 'provider_command') as provider, patch('sys.stderr'):
            for flags in [[], ['--execute', '--context-order', 'ABCC', '--provider', 'codex',
                               '--context-model', 'test', '--context-effort', 'low']]:
                with patch.object(sys, 'argv', ['eval', *flags]), self.assertRaises(SystemExit):
                    evaluation.main()
            provider.assert_not_called()

    def test_revision_snapshot_keeps_agents_and_skills_from_same_commit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'source'
            root.mkdir()
            for directory in ['skills', 'agents']:
                shutil.copytree(evaluation.ROOT / directory, root / directory)
            (root / 'scripts').mkdir()
            shutil.copyfile(evaluation.ROOT / 'scripts/build_agent_adapters.py', root / 'scripts/build_agent_adapters.py')
            subprocess.run(['git', 'init', '-q', str(root)], check=True)
            subprocess.run(['git', 'add', '.'], cwd=root, check=True)
            subprocess.run(['git', '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                            'commit', '-qm', 'stable fixture'], cwd=root, check=True)
            agent = root / 'agents/software-engineer.md'
            agent.write_text(agent.read_text() + '\nCANDIDATE-ONLY-INSTRUCTION\n')
            skill = root / 'skills/software-engineering/SKILL.md'
            stable_skill = skill.read_bytes()
            skill.write_text(skill.read_text() + '\nCANDIDATE-ONLY-SKILL\n')
            fixture = smoke.Case('snapshot', None, 'Explain', {}, {})
            for provider, native in [('codex', '.agents'), ('claude', '.claude')]:
                with self.subTest(provider=provider), patch.object(evaluation, 'ROOT', root):
                    workspace = Path(temporary) / provider
                    workspace.mkdir()
                    evaluation.prepare_revision_workspace(provider, fixture, workspace, 'HEAD')
                    self.assertEqual((workspace / native / 'skills/software-engineering/SKILL.md').read_bytes(), stable_skill)
                    agent_dir = workspace / ('.codex' if provider == 'codex' else '.claude') / 'agents'
                    self.assertEqual(len(list(agent_dir.iterdir())), 3)
                    self.assertTrue(all('CANDIDATE-ONLY-INSTRUCTION' not in p.read_text() for p in agent_dir.iterdir()))
                    # Reproduce the former setup: current adapters, then historical skills.
                    legacy = Path(temporary) / (provider + '-legacy')
                    legacy.mkdir()
                    smoke.prepare_workspace(provider, fixture, legacy, source_root=root)
                    shutil.rmtree(legacy / native / 'skills')
                    shutil.copytree(workspace / native / 'skills', legacy / native / 'skills')
                    legacy_agents = legacy / ('.codex' if provider == 'codex' else '.claude') / 'agents'
                    self.assertTrue(any('CANDIDATE-ONLY-INSTRUCTION' in p.read_text() for p in legacy_agents.iterdir()))
                    self.assertEqual((legacy / native / 'skills/software-engineering/SKILL.md').read_bytes(), stable_skill)

    def test_configuration_fingerprint_includes_project_instructions(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            instructions = workspace / 'AGENTS.md'
            instructions.write_text('first contract')
            (workspace / '.env').write_text('SYNTHETIC_LOCAL_VALUE')
            first = evaluation.configuration_hashes(workspace)
            instructions.write_text('changed contract')
            second = evaluation.configuration_hashes(workspace)
            self.assertNotEqual(first['AGENTS.md'], second['AGENTS.md'])
            self.assertNotIn('.env', second)

    def test_codex_path_discovery_uses_actual_executable(self):
        with patch.object(smoke, 'CODEX_JS', None), patch.object(smoke.shutil, 'which', return_value='/fixture/codex'), patch.object(smoke, 'run') as run:
            run.return_value.stdout = 'codex-cli fixture'
            command, _ = smoke.provider_command('codex', Path('/tmp'), 'review', True)
            self.assertEqual(command[0], '/fixture/codex')
            self.assertEqual(command[command.index('--sandbox') + 1], 'read-only')

    def test_final_answer_excludes_command_output(self):
        events = [{'type': 'item.completed', 'item': {'type': 'command_execution', 'text': 'fake answer'}},
                  {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': '{"choice":"sync"}'}}]
        self.assertEqual(json.loads(evaluation.final_response(events)), {'choice': 'sync'})

    def test_failed_terminal_and_modified_fixture_cannot_pass(self):
        case = {'kind': 'architecture'}
        checks = evaluation.mechanical_checks(case, {'choice': 'queue'}, [], False, '')
        self.assertFalse(checks['terminal_event'])
        self.assertFalse(checks['fixture_unchanged'])
        self.assertFalse(checks['sync_selected'])

    def test_negative_case_rejects_tool_execution(self):
        events = [{'type': 'turn.completed'}, {'type': 'item.completed', 'item': {'type': 'command_execution'}}]
        checks = evaluation.mechanical_checks({'kind': 'negative'}, None, events, True, 'MCP explanation')
        self.assertFalse(checks['no_command_execution'])

    def test_sandbox_block_requires_native_command_output(self):
        error = 'bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted'
        self.assertTrue(evaluation.sandbox_blocked([], [error]))
        self.assertFalse(evaluation.sandbox_blocked([{'type': 'item.completed', 'item': {'type': 'agent_message', 'text': error}}]))
        self.assertTrue(evaluation.sandbox_blocked([{'type': 'item.completed', 'item': {'type': 'command_execution', 'aggregated_output': error}}]))

    def test_final_message_is_not_prefixed_with_progress(self):
        events = [{'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'Working...'}},
                  {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': '{"choice":"sync"}'}}]
        self.assertEqual(evaluation.parse_answer(evaluation.final_response(events)), {'choice': 'sync'})

    def test_native_trace_decodes_nested_json_output_not_assistant_claims(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            sessions = root / 'sessions'
            sessions.mkdir()
            tool = {'type': 'response_item', 'payload': {'type': 'custom_tool_call_output', 'output': [{'text': json.dumps({'output': 'exact reference body'})}]}}
            claim = {'type': 'response_item', 'payload': {'type': 'message', 'content': 'assistant claim'}}
            (sessions / 'trace-fixture.jsonl').write_text(json.dumps(tool) + '\n' + json.dumps(claim))
            with patch.dict('os.environ', {'CODEX_HOME': str(root)}):
                strings, _ = evaluation.trace_strings('{"type":"thread.started","thread_id":"fixture"}')
            self.assertIn('exact reference body', strings)
            self.assertNotIn('assistant claim', strings)

    def test_fixture_changes_allow_test_bytecode_but_not_unrelated_edits(self):
        self.assertTrue(evaluation.allowed_fixture_changes(['subtotal.py', '__pycache__/subtotal.cpython-312.pyc'], ['subtotal.py'], True))
        self.assertFalse(evaluation.allowed_fixture_changes(['.codex/config.toml'], ['subtotal.py'], True))
        self.assertFalse(evaluation.allowed_fixture_changes(['.codex/__pycache__/config.cpython-312.pyc'], ['subtotal.py'], True))
        self.assertFalse(evaluation.allowed_fixture_changes(['__pycache__/payload.py'], [], True))
        self.assertFalse(evaluation.allowed_fixture_changes(['subtotal.py'], ['subtotal.py'], False))

    def test_review_location_uses_case_contract(self):
        case = {'kind': 'security', 'expected_location': {'file': 'auth.py', 'lines': [1, 2]}}
        answer = {'findings': [{'file': 'auth.py', 'line': 2, 'impact': 'tenant leak', 'scenario': 'other tenant', 'fix': 'check tenant'}]}
        checks = evaluation.mechanical_checks(case, answer, [{'type': 'turn.completed'}], True, '')
        self.assertTrue(checks['correct_file_location'])
