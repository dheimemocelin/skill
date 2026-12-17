"""The evaluators must never read-modify-write the user's personal Codex configuration."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_agent_smoke_tests as smoke

PERSONAL = b"# personal settings\nmodel = \"example\"\n"
# A fake provider that reports which CODEX_HOME it saw and tries to persist trust there.
FAKE_CODEX = (
    "import json, os, pathlib\n"
    "home = pathlib.Path(os.environ['CODEX_HOME'])\n"
    "(home / 'config.toml').open('a').write('\\n[projects.\"fake\"]\\ntrust_level = \"trusted\"\\n')\n"
    "print(json.dumps({'type': 'observed_home', 'home': str(home)}))\n"
)


class EvaluatorIsolationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.personal = self.root / "personal-codex"
        self.personal.mkdir()
        (self.personal / "config.toml").write_bytes(PERSONAL)

    def environment(self, **extra):
        values = {"CODEX_HOME": str(self.personal), **extra}
        cleared = {} if "CODEX_API_KEY" in extra else {"CODEX_API_KEY": ""}
        return patch.dict(os.environ, {**values, **cleared})

    def test_without_api_key_stops_before_any_configuration_change(self):
        with self.environment():
            os.environ.pop("CODEX_API_KEY", None)
            with self.assertRaisesRegex(smoke.IsolationUnavailable, "never modified"), smoke.isolated_codex_home(self.root):
                self.fail("must not enter")
        self.assertEqual((self.personal / "config.toml").read_bytes(), PERSONAL)

    def test_isolated_home_trusts_only_fixture_and_is_removed(self):
        with self.environment(CODEX_API_KEY="placeholder-not-a-key"):
            with smoke.isolated_codex_home(self.root) as home:
                self.assertEqual(Path(os.environ["CODEX_HOME"]), home)
                self.assertNotEqual(home.resolve(), self.personal.resolve())
                self.assertIn(json.dumps(str(self.root.resolve())), (home / "config.toml").read_text())
            self.assertEqual(os.environ["CODEX_HOME"], str(self.personal))
            self.assertFalse(home.exists())
        self.assertEqual((self.personal / "config.toml").read_bytes(), PERSONAL)

    def test_smoke_case_never_writes_personal_configuration(self):
        command = [sys.executable, "-I", "-c", FAKE_CODEX]
        case = next(c for c in smoke.CASES if c.name == "concept")
        runs = smoke.ROOT / ".smoke-runs"
        runs.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=runs) as evidence, \
                self.environment(CODEX_API_KEY="placeholder-not-a-key"), \
                patch.object(smoke, "provider_command", return_value=(command, "fake")):
            smoke.run_case("codex", case, Path(evidence), 60)
            observed = json.loads((Path(evidence) / "concept" / "stdout.jsonl").read_text())["home"]
        self.assertEqual((self.personal / "config.toml").read_bytes(), PERSONAL)
        self.assertNotEqual(Path(observed).resolve(), self.personal.resolve())


    def test_provider_credential_reaches_only_the_provider_process(self):
        secrets = {"CODEX_API_KEY": "synthetic-codex-key", "OPENAI_API_KEY": "synthetic-openai-key",
                   "ANTHROPIC_API_KEY": "synthetic-anthropic-key"}
        provider = ("import json, os\n"
                    "print(json.dumps({'type': 'provider_env', 'seen': sorted(k for k in " + repr(sorted(secrets)) + " if k in os.environ),"
                    " 'codex_key_ok': os.environ.get('CODEX_API_KEY') == 'synthetic-codex-key'}))\n")
        # The validator stands in for project tests and agent-written code run by the evaluator.
        validator = (sys.executable, "-I", "-c", f"import os, sys; sys.exit(1 if set({sorted(secrets)!r}) & set(os.environ) else 0)")
        case = smoke.Case("env-probe", None, "probe", {}, {}, commands=(validator,))
        runs = smoke.ROOT / ".smoke-runs"
        runs.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=runs) as evidence, self.environment(**secrets), \
                patch.object(smoke, "provider_command", return_value=([sys.executable, "-I", "-c", provider], "fake")):
            outcome = smoke.run_case("codex", case, Path(evidence), 60)
            observed = json.loads((Path(evidence) / "env-probe" / "stdout.jsonl").read_text())
        self.assertEqual(observed["seen"], ["CODEX_API_KEY"])
        self.assertTrue(observed["codex_key_ok"])
        self.assertEqual([v["exit_code"] for v in outcome["independent_fixture_validations"]], [0])

    def test_controlled_environment_strips_every_provider_credential(self):
        with self.environment(CODEX_API_KEY="synthetic", OPENAI_API_KEY="synthetic", ANTHROPIC_API_KEY="synthetic", PLAIN="kept"):
            env = smoke.controlled_env()
            self.assertFalse(set(smoke.PROVIDER_SECRETS) & set(env))
            self.assertNotIn("PLAIN", env)
            self.assertEqual(env["PATH"], os.environ["PATH"])
            self.assertEqual(set(smoke.provider_env("claude")) & set(smoke.PROVIDER_SECRETS), {"ANTHROPIC_API_KEY"})

    def test_unrelated_variables_are_absent_from_child_processes(self):
        import subprocess
        sentinel = {"EOS_UNRELATED_CANARY": "synthetic", "AWS_SESSION_TOKEN": "synthetic",
                    "PYTHONPATH": "synthetic", "NODE_OPTIONS": "synthetic", "GIT_CONFIG_COUNT": "0"}
        with self.environment(**sentinel, CODEX_API_KEY="fake", ANTHROPIC_API_KEY="fake"):
            for env in [smoke.controlled_env(), smoke.provider_env("codex"), smoke.provider_env("claude")]:
                probe = subprocess.run([sys.executable, "-I", "-c",
                                        "import os,sys;sys.exit(bool(set(sys.argv[1:]) & os.environ.keys()))",
                                        *sentinel], env=env, check=False)
                self.assertEqual(probe.returncode, 0)
            with self.assertRaises(ValueError):
                smoke.provider_env("unknown")

    def test_isolated_codex_config_excludes_credentials_from_agent_commands(self):
        import tomllib
        policy = tomllib.loads(smoke.trust_config(self.root))["shell_environment_policy"]
        self.assertEqual(set(policy["exclude"]), set(smoke.PROVIDER_SECRETS))
        self.assertEqual(set(policy["include_only"]), set(smoke.RUNTIME_KEYS))
        self.assertFalse(set(policy["include_only"]) & set(smoke.PROVIDER_SECRETS))

    def test_every_evaluator_subprocess_has_an_explicit_environment(self):
        import ast
        for script in ("run_agent_smoke_tests.py", "evaluate_engineering_behavior.py"):
            tree = ast.parse((smoke.ROOT / "scripts" / script).read_text(encoding="utf-8"))
            calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                     and node.func.attr in {"run", "Popen", "call", "check_call", "check_output"}
                     and getattr(node.func.value, "id", None) == "subprocess"]
            self.assertTrue(calls)
            for node in calls:
                with self.subTest(script=script, line=node.lineno):
                    self.assertIn("env", {keyword.arg for keyword in node.keywords})


if __name__ == "__main__":
    unittest.main()
