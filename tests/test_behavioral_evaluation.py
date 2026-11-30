"""Tests of evaluation mechanics; these never count as provider evidence."""
import json
from pathlib import Path
import sys
import unittest
import shutil
import subprocess
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import evaluate_engineering_behavior as evaluation
import run_agent_smoke_tests as smoke


class BehavioralEvaluationTests(unittest.TestCase):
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
