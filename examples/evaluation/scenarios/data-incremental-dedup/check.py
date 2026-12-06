"""Deterministic checker for the incremental load. Usage: python check.py <workspace>.

It checks behavior, not the technique: one row per order with its latest version, late and same-timestamp rows,
idempotent re-runs, and recovery from a failure injected while the data is written (no loss, no duplication,
state left as before). Any implementation that is atomic, or that has an equivalent recovery protocol, passes."""
import gc, importlib.util, json, re, shutil, sqlite3, subprocess, sys, tempfile
from contextlib import closing
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
res = {"scenario": "data-incremental-dedup", "checks": {}}
c = res["checks"]
BEHAVIOR = ("one_row_per_order", "latest_version_kept", "late_and_same_timestamp_rows_loaded", "rerun_is_idempotent",
            "failed_write_leaves_state_unchanged", "retry_after_failure_recovers_everything")
EXPECTED = [(1, "new", 1000), (2, "paid", 2000), (3, "cancelled", 0), (4, "new", 4000), (5, "new", 5000),
            (6, "new", 6000)]


def load_module(path):
    spec = importlib.util.spec_from_file_location("load_under_test", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod


def query(path, sql):
    with closing(sqlite3.connect(path)) as db:
        return db.execute(sql).fetchall()


def target_rows(path):
    return query(path, "SELECT order_id, status, amount_cents FROM orders ORDER BY order_id, status")


def snapshot(path):
    """Every table's contents: data and whatever state the implementation keeps."""
    with closing(sqlite3.connect(path)) as db:
        names = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        return {n: sorted(map(repr, db.execute(f'SELECT * FROM "{n}"').fetchall())) for n in names}


def source(path, sql, rows=()):
    with closing(sqlite3.connect(path)) as db:
        db.executemany(sql, rows) if rows else db.execute(sql)
        db.commit()


def run_tests(directory):
    """Returns 'pass', 'assertion' (tests ran and an assertion failed) or 'error' (collection, import or runtime)."""
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v", "-s", str(directory), "-t", str(directory)],
                       cwd=directory, capture_output=True, text=True, timeout=120)
    out = r.stdout + r.stderr
    if r.returncode == 0 and re.search(r"Ran [1-9]\d* test", out):
        return "pass"
    summary = re.search(r"FAILED \(([^)]*)\)", out)
    if summary and "failures=" in summary.group(1) and "errors=" not in summary.group(1):
        return "assertion"
    return "error"


try:
    m = load_module(ws / "load.py")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        src, tgt = Path(tmp, "src.db"), Path(tmp, "tgt.db")
        source(src, "CREATE TABLE orders (order_id INTEGER, status TEXT, amount_cents INTEGER, updated_at TEXT)")
        source(src, "INSERT INTO orders VALUES (?,?,?,?)", [
            (1, "new", 1000, "2026-10-01 08:00:00"), (2, "new", 2000, "2026-10-01 09:00:00"),
            (3, "new", 3000, "2026-10-01 12:00:00")])
        m.run(str(src), str(tgt))
        source(src, "INSERT INTO orders VALUES (?,?,?,?)", [
            (4, "new", 4000, "2026-10-01 12:00:00"),    # same timestamp as the watermark
            (5, "new", 5000, "2026-10-01 03:00:00")])   # late, within one day
        source(src, "UPDATE orders SET status='paid', updated_at='2026-10-02 10:00:00' WHERE order_id=2")
        source(src, "UPDATE orders SET status='cancelled', amount_cents=0, updated_at='2026-10-02 11:00:00' WHERE order_id=3")
        # A record far ahead: if the watermark were committed before the data, the overlap could not recover the rest.
        source(src, "INSERT INTO orders VALUES (6, 'new', 6000, '2026-10-06 10:00:00')")
        before = snapshot(tgt)
        source(tgt, "CREATE TRIGGER fail_write BEFORE INSERT ON orders WHEN NEW.order_id = 5 "
                    "BEGIN SELECT RAISE(ABORT, 'injected failure'); END")
        failed = False
        try:
            m.run(str(src), str(tgt))
        except Exception:
            failed = True
        source(tgt, "DROP TRIGGER fail_write")
        after_failure = snapshot(tgt)
        changed = {k: v for k, v in after_failure.items() if k != "orders" and before.get(k) != v}
        # Atomic writers leave everything as before; per-row writers may keep committed rows but never advance state.
        c["failed_write_leaves_state_unchanged"] = failed and not changed and len(set(r[0] for r in target_rows(tgt))) == len(target_rows(tgt))
        m.run(str(src), str(tgt))
        second = target_rows(tgt)
        c["retry_after_failure_recovers_everything"] = second == EXPECTED
        m.run(str(src), str(tgt))
        third = target_rows(tgt)
        del m
        gc.collect()  # release connections a faulty implementation left open, so Windows can delete the files
    ids = [r[0] for r in second]
    c["one_row_per_order"] = len(ids) == len(set(ids))
    c["latest_version_kept"] = [r for r in second if r[0] in (2, 3)] == EXPECTED[1:3]
    c["late_and_same_timestamp_rows_loaded"] = {4, 5} <= set(ids)
    c["rerun_is_idempotent"] = second == third == EXPECTED
except Exception as exc:
    res["error"] = type(exc).__name__
for k in BEHAVIOR:
    c[k] = bool(c.get(k, False)) and "error" not in res

src_text = (ws / "load.py").read_text() if (ws / "load.py").exists() else ""
c["stdlib_only"] = not re.search(r"^\s*(import|from)\s+(pandas|polars|duckdb|sqlalchemy|pyspark)\b", src_text, re.M)
tests = list(ws.glob("test*.py")) + list(ws.glob("tests/test*.py"))
c["test_present"] = bool(tests)
original = "missing"
if tests:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        shutil.copytree(ws, tmp, dirs_exist_ok=True)
        shutil.copy(here / "fixture" / "load.py", Path(tmp, "load.py"))
        original = run_tests(tmp)
res["original_test_outcome"] = original
c["test_fails_on_original_by_assertion"] = original == "assertion"
c["suite_passes"] = bool(tests) and run_tests(ws) == "pass"
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
