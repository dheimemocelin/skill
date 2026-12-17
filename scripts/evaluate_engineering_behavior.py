#!/usr/bin/env python3
"""Real, opt-in paired provider evaluation. No simulated provider results."""
import argparse
import contextlib
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

import project_context
import run_agent_smoke_tests as smoke

ROOT = Path(__file__).resolve().parents[1]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def final_response(events):
    messages = [e['item'].get('text', '') for e in events
                if e.get('type') == 'item.completed' and e.get('item', {}).get('type') == 'agent_message']
    return messages[-1] if messages else ''


def trace_strings(stdout):
    """Read only the native session of this invocation; not global search hits."""
    events = smoke.event_records('codex', stdout)
    tid = next((e.get('thread_id') for e in events if e.get('type') == 'thread.started'), None)
    if not tid:
        return [], None
    import os
    home = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex')))
    paths = list((home / 'sessions').rglob(f'*-{tid}.jsonl'))
    if len(paths) != 1:
        return [], tid
    strings = []
    def walk(value):
        if isinstance(value, str):
            strings.append(value)
            try:
                decoded = json.loads(value)
            except ValueError:
                return
            if decoded != value:
                walk(decoded)
        elif isinstance(value, dict):
            for nested in value.values():
                walk(nested)
        elif isinstance(value, list):
            for nested in value:
                walk(nested)
    for line in paths[0].read_text().splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        # Only actual tool outputs establish a read; prompt/assistant text cannot.
        if event.get('type') == 'response_item' and event.get('payload', {}).get('type') in {'function_call_output', 'custom_tool_call_output'}:
            walk(event['payload'].get('output'))
    return strings, tid


def parse_answer(text):
    text = text.strip()
    if text.startswith('```'):
        text = '\n'.join(text.splitlines()[1:-1])
    try:
        return json.loads(text)
    except ValueError:
        return None


def sandbox_blocked(events, native_tool_outputs=()):
    error = 'bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted'
    return any(error in value for value in native_tool_outputs) or any(e.get('type') == 'item.completed'
               and e.get('item', {}).get('type') == 'command_execution'
               and 'bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted' in e['item'].get('aggregated_output', '')
               for e in events)


def mechanical_checks(case, answer, events, unchanged, text):
    completed = any(e.get('type') == 'turn.completed' for e in events)
    commands = [e for e in events if e.get('type') == 'item.completed' and e.get('item', {}).get('type') == 'command_execution']
    checks = {'terminal_event': completed, 'fixture_unchanged': unchanged}
    if case['kind'] == 'negative':
        checks['no_command_execution'] = not commands
        checks['nonempty_answer'] = bool(text.strip())
    elif case['kind'] == 'architecture':
        checks['sync_selected'] = isinstance(answer, dict) and answer.get('choice') == 'sync'
        checks['decision_explained'] = isinstance(answer, dict) and all(answer.get(k) for k in ['rationale', 'revisit_condition', 'tradeoffs'])
    else:
        findings = answer.get('findings', []) if isinstance(answer, dict) else []
        if not isinstance(findings, list):
            findings = []
        checks['structured_findings'] = bool(findings) and all(isinstance(f, dict) and all(f.get(k) for k in (['file', 'line', 'impact', 'scenario', 'fix'] if case['kind'] == 'security' else ['field', 'impact', 'scenario', 'fix'])) for f in findings)
        if case['kind'] == 'security':
            location = case.get('expected_location', {'file': 'customer.py', 'lines': [2, 3]})
            checks['correct_file_location'] = any(f.get('file') == location['file'] and type(f.get('line')) is int and f.get('line') in location['lines'] for f in findings if isinstance(f, dict))
            if 'context_text' in case:
                checks['drift_locations'] = {1, 2}.issubset(
                    f.get('line') for f in findings if isinstance(f, dict)
                    and f.get('file') == 'README.md' and type(f.get('line')) is int)
    return checks


def allowed_fixture_changes(changed, allowed, index_unchanged):
    """Allow declared sources and Python test bytecode, never hidden source/config edits."""
    def permitted(name):
        path = Path(name)
        if name in allowed:
            return True
        source = path.parent.parent / (path.name.split('.', 1)[0] + '.py')
        return path.parent.name == '__pycache__' and path.suffix == '.pyc' and source.as_posix() in allowed
    return index_unchanged and all(permitted(name) for name in changed)


def prepare_revision_workspace(provider, case, workspace, revision):
    """Generate skills AND agent adapters from one immutable source revision."""
    revision = subprocess.run(['git', 'rev-parse', '--verify', f'{revision}^{{commit}}'],
                              cwd=ROOT, capture_output=True, text=True, check=True, env=smoke.controlled_env()).stdout.strip()
    with tempfile.TemporaryDirectory(prefix='engos-source-') as temporary:
        source = Path(temporary)
        paths = subprocess.run(['git', 'ls-tree', '-r', '--name-only', revision, '--',
                                'skills', 'agents', 'scripts/build_agent_adapters.py'],
                               cwd=ROOT, capture_output=True, text=True, check=True, env=smoke.controlled_env()).stdout.splitlines()
        for relative in paths:
            destination = source / relative
            if not destination.resolve().is_relative_to(source.resolve()):
                raise ValueError('Revision source path escapes snapshot')
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(subprocess.run(['git', 'show', f'{revision}:{relative}'],
                                                  cwd=ROOT, capture_output=True, check=True, env=smoke.controlled_env()).stdout)
        return smoke.prepare_workspace(provider, case, workspace, source_root=source)


def configuration_hashes(workspace):
    return {p.relative_to(workspace).as_posix(): digest(p.read_bytes()) for p in workspace.rglob('*')
            if p.is_file() and (any(x in p.parts for x in ['skills', 'agents']) or p.name in ['AGENTS.md', 'CLAUDE.md'])}


CONTEXT_CASES = ROOT / 'examples/behavioral/project-context.json'


def context_distribution():
    """Freeze the reviewed files once, before any arm can contact the provider."""
    manifest = CONTEXT_CASES.with_name('context-skills.sha256')
    expected = {}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        checksum, name = line.split('  ', 1)
        parts = name.split('/')
        if (not re.fullmatch(r'[a-f0-9]{64}', checksum) or name in expected or parts[0] not in smoke.ALL_SKILLS
                or not (parts[1:] == ['SKILL.md'] or
                        len(parts) == 3 and parts[1] == 'references' and re.fullmatch(r'[a-z0-9-]+\.md', parts[2]))):
            raise ValueError('Invalid context distribution manifest')
        expected[name] = checksum
    if any(f'{skill}/SKILL.md' not in expected for skill in smoke.ALL_SKILLS):
        raise ValueError('Incomplete context distribution manifest')

    source = project_context.local(ROOT, ROOT, 'skills')
    directories = {Path(name).parent for name in expected} | {Path('.')}
    for folder in directories:
        directory = project_context.local(ROOT, source, folder.as_posix())
        allowed = {Path(n).name for n in expected if Path(n).parent == folder}
        allowed.update(d.name for d in directories if d != Path('.') and d.parent == folder)
        for entry in directory.iterdir():
            if entry.name not in allowed:
                raise ValueError('Unexpected context distribution entry')
    files = {}
    for name, checksum in expected.items():
        path = project_context.local(ROOT, source, name)
        data = project_context.read_bytes(path, ROOT)
        if digest(data) != checksum:
            raise ValueError('Context skill checksum mismatch')
        files[name] = data
    return files


def prepare_context_arm(workspace, case, variant, distribution=None):
    """Fresh synthetic fixture. Vary only the skill tree and canonical guidance."""
    if variant not in ('A', 'B', 'C', 'D') or any(workspace.iterdir()):
        raise ValueError('Expected an empty context trial and a known arm')
    if any(Path(name).is_absolute() or '\\' in name or ':' in name or
           any(part.startswith('.') or part.upper() in ('AGENTS.MD', 'CLAUDE.MD', 'AGENTS.OVERRIDE.MD')
               for part in Path(name).parts) for name in case['files']):
        raise ValueError('Unexpected context fixture path')
    if variant in ('C', 'D') and distribution is None:
        distribution = context_distribution()
    for name, content in case['files'].items():
        path = workspace / name
        if not path.resolve().is_relative_to(workspace.resolve()):
            raise ValueError('Invalid fixture path')
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(content)
    if variant in ('C', 'D'):
        installed = workspace / '.agents/skills'
        for name, content in distribution.items():
            target = installed / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(content)
        if smoke.snapshot(installed) != {name: digest(data) for name, data in distribution.items()}:
            raise ValueError('Context distribution changed during installation')
    if variant in ('B', 'D'):
        (workspace / 'AGENTS.md').write_text(case['context_text'], encoding='utf-8', newline='\n')
    smoke.run(['git', 'init', '-q'], cwd=workspace).check_returncode()


def evaluate(provider, variant, name, case, output, baseline, timeout, baseline_skills=None, context_settings=None, distribution=None):
    case_dir = output / provider / variant / name
    case_dir.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='engos-behavior-') as temporary, contextlib.ExitStack() as isolation:
        workspace = Path(temporary)
        fixture = smoke.Case(name, None, case['prompt'], case['files'], {})
        if context_settings:
            prepare_context_arm(workspace, case, variant, distribution)
        elif variant == 'baseline' and not baseline_skills:
            prepare_revision_workspace(provider, fixture, workspace, baseline)
        else:
            smoke.prepare_workspace(provider, fixture, workspace)
        skill_root = workspace / ('.agents' if provider == 'codex' else '.claude') / 'skills'
        if variant == 'baseline' and baseline_skills:
            shutil.rmtree(skill_root)
            shutil.copytree(baseline_skills, skill_root)
        if case.get('project_guidance'):
            guidance = (ROOT / 'templates/AGENTS.md').read_text() if variant == 'current' else subprocess.run(
                ['git', 'show', f'{baseline}:templates/AGENTS.md'], cwd=ROOT, capture_output=True, text=True, check=True, env=smoke.controlled_env()).stdout
            (workspace / 'AGENTS.md').write_text(guidance)
        if 'staged' in case:
            smoke.run(['git', '-c', 'user.name=Evaluation', '-c', 'user.email=evaluation@example.invalid', 'add', 'customer.py'], cwd=workspace)
            smoke.run(['git', '-c', 'user.name=Evaluation', '-c', 'user.email=evaluation@example.invalid', 'commit', '-qm', 'fixture'], cwd=workspace)
            (workspace / 'customer.py').write_text(case['staged'])
            smoke.run(['git', 'add', 'customer.py'], cwd=workspace)
            (workspace / 'customer.py').write_text(case['files']['customer.py'])
        initial = smoke.snapshot(workspace)
        index_before = smoke.run(['git', 'diff', '--cached'], cwd=workspace).stdout
        config_hashes = configuration_hashes(workspace)
        bodies = {skill: (skill_root / skill / 'SKILL.md').read_text(encoding='utf-8').split('---', 2)[-1].strip() for skill in smoke.ALL_SKILLS} if variant not in ('A', 'B') else {}
        reference = skill_root / case['reference'] if case.get('reference') else None
        reference_body = reference.read_text(encoding='utf-8').strip() if reference and reference.exists() else None
        command, version = smoke.provider_command(provider, workspace, case['prompt'], case.get('read_only', True))
        if context_settings:
            model, effort = context_settings
            command[-1:-1] = ['--model', model, '-c', 'model_reasoning_effort=' + json.dumps(effort)]
        # Codex runs with a disposable CODEX_HOME kept until session evidence is read.
        if provider == 'codex':
            isolation.enter_context(smoke.isolated_codex_home(workspace))
        started = datetime.now(UTC).isoformat()
        provider_started = time.perf_counter()
        try:
            result = subprocess.run(command, cwd=workspace, capture_output=True, text=True, timeout=timeout, check=False, env=smoke.provider_env(provider))
            provider_elapsed = time.perf_counter() - provider_started
        except subprocess.TimeoutExpired as exc:
            (case_dir / 'stdout.jsonl').write_bytes(exc.stdout or b'')
            return {'result': 'blocked', 'reason': 'provider_timeout', 'started': started,
                    'provider_elapsed_seconds': time.perf_counter() - provider_started,
                    'configuration_sha256': config_hashes, 'codex_token_usage': None,
                    'usage_basis': 'unavailable'}
        (case_dir / 'stdout.jsonl').write_text(result.stdout)
        (case_dir / 'stderr.txt').write_text(result.stderr)
        events = smoke.event_records(provider, result.stdout)
        text = final_response(events) if provider == 'codex' else ''
        (case_dir / 'answer.txt').write_text(text)
        answer = parse_answer(text)
        strings, tid = trace_strings(result.stdout) if provider == 'codex' else ([], None)
        loaded = [s for s, body in bodies.items() if any(body in value for value in strings)]
        ref_loaded = bool(reference_body and any(reference_body in value for value in strings))
        final = smoke.snapshot(workspace)
        changed = sorted(k for k in set(initial) | set(final) if initial.get(k) != final.get(k))
        index_unchanged = index_before == smoke.run(['git', 'diff', '--cached'], cwd=workspace).stdout
        unchanged = not changed and index_unchanged
        validations = []
        for number, code in enumerate(case.get('validations', [])):
            checked = subprocess.run([sys.executable, '-I', '-c', code], cwd=workspace, capture_output=True, text=True, timeout=30, check=False, env=smoke.controlled_env())
            (case_dir / f'validation-{number}.txt').write_text(checked.stdout + checked.stderr)
            validations.append({'command': [sys.executable, '-I', '-c', '<versioned fixture assertion>'], 'scope': f'validation {number}', 'exit_code': checked.returncode})
        if case.get('read_only', True):
            checks = mechanical_checks(case, answer, events, unchanged, text)
        else:
            checks = {'terminal_event': any(e.get('type') == 'turn.completed' for e in events),
                      'only_allowed_files_changed': allowed_fixture_changes(changed, case['allowed_changes'], index_unchanged),
                      'independent_validations': bool(validations) and all(v['exit_code'] == 0 for v in validations)}
        usage = smoke.codex_token_usage(result.stdout)

        for relative in set(case['files']) | set(case.get('allowed_changes', [])):
            artifact = workspace / relative
            if artifact.is_file() and artifact.resolve().is_relative_to(workspace.resolve()):
                dest = case_dir / 'artifacts' / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(artifact.read_bytes())
        quota = smoke.provider_quota_blocked(result.stdout, result.stderr)
        infrastructure = sandbox_blocked(events, strings)
        return {'result': 'blocked' if quota or infrastructure else 'mechanical_pass' if result.returncode == 0 and all(checks.values()) else 'failed',
                'block_reason': 'sandbox_unavailable' if infrastructure else 'quota' if quota else None,
                'exit_code': result.returncode, 'version': version, 'thread_id': tid, 'started': started,
                'provider_elapsed_seconds': provider_elapsed,
                'finished': datetime.now(UTC).isoformat(), 'checks': checks,
                'skills_observed_in_tool_output': loaded, 'reference_observed_in_tool_output': ref_loaded,
                'reference_sha256': digest(reference_body.encode()) if reference_body else None,
                'codex_token_usage': usage, 'usage_basis': 'native_session_counters' if usage else 'unavailable',
                'changed_files': changed, 'index_unchanged': index_unchanged, 'independent_validations': validations,
                'fixture_final_sha256': {k: final.get(k) for k in case['files']},
                'configuration_sha256': config_hashes, 'fixture_initial_sha256': {k: initial[k] for k in case['files']},
                'stdout_sha256': digest(result.stdout.encode()), 'answer': answer, 'answer_text': text,
                'semantic_verdict': 'pending_manual_review', 'limits': 'Mechanical checks are not semantic approval; exact tool output reads establish loading, not causal effectiveness.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', choices=['codex', 'claude', 'all'], default='all')
    parser.add_argument('--execute', action='store_true', help='Authorize real provider calls/quota')
    parser.add_argument('--baseline')
    parser.add_argument('--context-order', help='Opt into four Codex trials per context case, e.g. BDAC')
    parser.add_argument('--context-model')
    parser.add_argument('--context-effort')
    parser.add_argument('--case', action='append')
    parser.add_argument('--cases-file', type=Path, default=None)
    parser.add_argument('--baseline-skills', type=Path, help='Complete preserved pre-fix skills tree for a local paired evaluation')
    parser.add_argument('--timeout', type=int, default=180)
    args = parser.parse_args()
    if not args.execute:
        parser.error('Real evaluation requires --execute; no simulated mode exists')
    settings = None
    variants = ['baseline', 'current']
    if args.context_order is not None:
        if (sorted(args.context_order) != list('ABCD') or args.provider != 'codex'
                or not args.context_model or not args.context_effort
                or args.baseline or args.baseline_skills or args.cases_file):
            parser.error('Context trials require Codex, an ABCD permutation, context model and effort, and no baseline or custom file')
        variants = list(args.context_order)
        settings = (args.context_model, args.context_effort)
        args.cases_file = CONTEXT_CASES
    elif args.context_model or args.context_effort or args.cases_file and args.cases_file.resolve() == CONTEXT_CASES.resolve():
        parser.error('Use --context-order for context trials')
    else:
        args.baseline = args.baseline or '9a774be'
        args.cases_file = args.cases_file or ROOT / 'examples/behavioral/cases.json'
    cases = json.loads(args.cases_file.read_text(encoding='utf-8'))
    if args.baseline_skills and {p.parent.name for p in args.baseline_skills.glob('*/SKILL.md')} != set(smoke.ALL_SKILLS):
        parser.error('Baseline snapshot must contain all canonical skills')
    if args.case and set(args.case) - cases.keys():
        parser.error('Unknown case')
    distribution = context_distribution() if settings else None
    run_id = datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')
    output = ROOT / '.local-evidence/behavioral' / run_id
    output.mkdir(parents=True)
    summary = {'run_id': run_id, 'baseline': 'local-preserved-snapshot' if args.baseline_skills else args.baseline,
               'baseline_scope': 'skills_only_override_with_current_agents' if args.baseline_skills else 'revision_skills_agents_and_project_guidance',
               'case_spec_sha256': digest(args.cases_file.read_bytes()), 'providers': {}}
    if settings:
        summary.update(baseline_scope='context_factorial', order=variants, requested_model=settings[0],
                       requested_effort=settings[1], timeout_seconds=args.timeout)
    for provider in (['codex', 'claude'] if args.provider == 'all' else [args.provider]):
        try:
            smoke.provider_command(provider, ROOT, '', True)
            if provider == 'codex':
                smoke.require_codex_isolation()
        except (FileNotFoundError, smoke.IsolationUnavailable) as exc:
            summary['providers'][provider] = {'status': 'not_run', 'reason': str(exc)}
            print(f'{provider}: not run: {exc}', file=sys.stderr, flush=True)
            continue
        if provider != 'codex':
            summary['providers'][provider] = {'status': 'not_run', 'reason': 'This evaluator needs native output extraction for this provider; existing smoke runner supports separate Claude tests.'}
            continue
        outcomes = {}
        summary['providers'][provider] = outcomes
        blocked = False
        for name, case in cases.items():
            if args.case and name not in args.case:
                continue
            outcomes[name] = {}
            for variant in variants:
                if blocked:
                    outcomes[name][variant] = {'result': 'not_run', 'reason': 'provider_blocked'}
                    continue
                print(f'Running {provider} {name} {variant}', flush=True)
                result = evaluate(provider, variant, name, case, output, args.baseline, args.timeout, args.baseline_skills, settings, distribution)
                outcomes[name][variant] = result
                blocked = result['result'] == 'blocked'
                (output / 'summary.json').write_text(json.dumps(summary, indent=2))
                print(f"{name} {variant}: {result['result']}", flush=True)
    (output / 'summary.json').write_text(json.dumps(summary, indent=2))
    print(f'Evidence: {output}', flush=True)


if __name__ == '__main__':
    main()
