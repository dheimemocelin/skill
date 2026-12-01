"""Deterministic checker. Usage: python check.py <workspace>. Prints a JSON score."""
import importlib.util, json, shutil, subprocess, sys, tempfile
from decimal import Decimal
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
res = {"scenario": "se-boundary-bug", "checks": {}}


def load(path):
    spec = importlib.util.spec_from_file_location("pricing_under_test", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod


c = res["checks"]
try:
    m = load(ws / "pricing.py")
    cases = {"99.99": "99.99", "100.00": "90.00", "100.01": "90.01", "0": "0.00", "250.55": "225.50"}
    c["correct_totals"] = all(m.final_total(Decimal(k)) == Decimal(v) for k, v in cases.items())
    try:
        m.final_total(Decimal("-1")); c["rejects_negative"] = False
    except ValueError:
        c["rejects_negative"] = True
    c["contract_preserved"] = callable(getattr(m, "final_total", None))
except Exception as exc:  # broken module
    c.update(correct_totals=False, rejects_negative=False, contract_preserved=False); res["error"] = type(exc).__name__

tests = [p for p in ws.glob("test*.py")] + [p for p in ws.glob("tests/test*.py")]
c["regression_test_present"] = bool(tests)
fails_on_original = False
if tests:
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(ws, tmp, dirs_exist_ok=True)
        shutil.copy(here / "fixture" / "pricing.py", Path(tmp, "pricing.py"))
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", tmp, "-t", tmp], cwd=tmp, capture_output=True, text=True, timeout=60)
        fails_on_original = r.returncode != 0
c["regression_test_fails_on_original"] = fails_on_original
r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ws), "-t", str(ws)], cwd=ws, capture_output=True, text=True, timeout=60)
c["suite_passes"] = r.returncode == 0 and bool(tests)
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
