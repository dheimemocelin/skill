"""The A/B/C scenario checkers must separate correct work from common wrong answers."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "examples" / "evaluation" / "run_eval.py"
SCEN = ROOT / "examples" / "evaluation" / "scenarios"


def grade(name, files):
    with tempfile.TemporaryDirectory() as ws:
        shutil.copytree(SCEN / name / "fixture", ws, dirs_exist_ok=True)
        shutil.copytree(SCEN / name / "reference", ws, dirs_exist_ok=True)
        for rel, text in files.items():
            Path(ws, rel).write_text(text, encoding="utf-8")
        out = subprocess.run([sys.executable, "-I", str(SCEN / name / "check.py"), ws], capture_output=True, text=True)
        return json.loads(out.stdout)


class ScenarioCheckerTests(unittest.TestCase):
    def test_self_test_fixtures_fail_and_references_pass(self):
        out = subprocess.run([sys.executable, str(RUN), "self-test"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertEqual(out.stdout.count("ok "), 6)

    def test_wrong_answers_are_rejected(self):
        fixed = (SCEN / "se-boundary-bug" / "reference" / "pricing.py").read_text()
        wrong = {
            ("se-boundary-bug", "pricing.py"): fixed.replace("subtotal >= THRESHOLD", "subtotal >= Decimal('99.99')"),
            ("data-fanout", "report.sql"): "SELECT SUM(amount_cents)/100.0 AS invoiced, 350.0 AS paid FROM invoices "
                                           "WHERE issued_on LIKE '2026-10%';",
            ("ai-structured-output", "classifier.py"): (SCEN / "ai-structured-output" / "reference" / "classifier.py")
                .read_text().replace("for _ in range(2):", "for _ in range(3):"),
            ("git-review", "findings.json"): json.dumps([{"file": "orders.py", "line": 18, "severity": "high"},
                                                         {"file": "orders.py", "line": 5, "severity": "medium"},
                                                         {"file": "orders.py", "line": 7, "severity": "low"}]),
            ("ui-accessible-form", "signup.html"): (SCEN / "ui-accessible-form" / "reference" / "signup.html")
                .read_text().replace('<label for="password">Password</label>', ""),
            ("fde-brief", "brief.json"): json.dumps(dict(json.loads((SCEN / "fde-brief" / "reference" / "brief.json")
                .read_text()), scope="Build invoice matching", opportunities=["invoice matching"])),
        }
        for (name, rel), text in wrong.items():
            with self.subTest(scenario=name):
                self.assertFalse(grade(name, {rel: text})["passed"])


if __name__ == "__main__":
    unittest.main()
