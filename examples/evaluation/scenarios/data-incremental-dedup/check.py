"""Deterministic checker for the incremental load. Usage: python check.py <workspace>."""
import importlib.util, json, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
res = {"scenario": "data-incremental-dedup", "checks": {}}
c = res["checks"]


def load_module(path):
    spec = importlib.util.spec_from_file_location("load_under_test", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod


def target_rows(path):
    return sqlite3.connect(path).execute("SELECT order_id, status, amount_cents FROM orders ORDER BY order_id, status").fetchall()


try:
    m = load_module(ws / "load.py")
    with tempfile.TemporaryDirectory() as tmp:
        src, tgt = Path(tmp, "src.db"), Path(tmp, "tgt.db")
        db = sqlite3.connect(src)
        db.execute("CREATE TABLE orders (order_id INTEGER, status TEXT, amount_cents INTEGER, updated_at TEXT)")
        db.executemany("INSERT INTO orders VALUES (?,?,?,?)", [
            (1, "new", 1000, "2026-10-01 08:00:00"), (2, "new", 2000, "2026-10-01 09:00:00"),
            (3, "new", 3000, "2026-10-01 12:00:00")])
        db.commit()
        m.run(str(src), str(tgt))
        db.executemany("INSERT INTO orders VALUES (?,?,?,?)", [
            (4, "new", 4000, "2026-10-01 12:00:00"),    # same timestamp as the watermark
            (5, "new", 5000, "2026-10-01 03:00:00")])   # late, within one day
        db.execute("UPDATE orders SET status='paid', updated_at='2026-10-02 10:00:00' WHERE order_id=2")
        db.execute("UPDATE orders SET status='cancelled', amount_cents=0, updated_at='2026-10-02 11:00:00' WHERE order_id=3")
        db.commit()
        m.run(str(src), str(tgt))
        second = target_rows(tgt)
        m.run(str(src), str(tgt))
        third = target_rows(tgt)
    expected = [(1, "new", 1000), (2, "paid", 2000), (3, "cancelled", 0), (4, "new", 4000), (5, "new", 5000)]
    ids = [r[0] for r in second]
    c["one_row_per_order"] = len(ids) == len(set(ids))
    c["latest_version_kept"] = [r for r in second if r[0] in (2, 3)] == expected[1:3]
    c["late_and_same_timestamp_rows_loaded"] = {4, 5} <= set(ids)
    c["rerun_is_idempotent"] = second == third == expected
except Exception as exc:
    c.update(one_row_per_order=False, latest_version_kept=False, late_and_same_timestamp_rows_loaded=False, rerun_is_idempotent=False)
    res["error"] = type(exc).__name__

src_text = (ws / "load.py").read_text() if (ws / "load.py").exists() else ""
c["stdlib_only"] = not any(f"import {mod}" in src_text for mod in ("pandas", "polars", "duckdb", "sqlalchemy", "pyspark"))
tests = list(ws.glob("test*.py")) + list(ws.glob("tests/test*.py"))
c["test_present"] = bool(tests)
fails_on_original = False
if tests:
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(ws, tmp, dirs_exist_ok=True)
        shutil.copy(here / "fixture" / "load.py", Path(tmp, "load.py"))
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", tmp, "-t", tmp], cwd=tmp, capture_output=True, text=True, timeout=60)
        fails_on_original = r.returncode != 0
c["test_fails_on_original"] = fails_on_original
r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ws), "-t", str(ws)], cwd=ws, capture_output=True, text=True, timeout=60)
c["suite_passes"] = r.returncode == 0 and bool(tests)
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
