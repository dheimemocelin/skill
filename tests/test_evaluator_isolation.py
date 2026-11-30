"""The evaluators must never read-modify-write the user's personal Codex configuration."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_agent_smoke_tests as smoke  # noqa: E402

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
            with self.assertRaisesRegex(smoke.IsolationUnavailable, "never modified"):
                with smoke.isolated_codex_home(self.root):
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


if __name__ == "__main__":
    unittest.main()
