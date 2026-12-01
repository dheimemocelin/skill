"""Deterministic checker. Usage: python check.py <workspace>. Prints a JSON score."""
import json, sqlite3, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
EXPECTED = (420.0, 350.0)  # invoices 1,2,4; payments on them: 100 + 250
res = {"scenario": "data-fanout", "checks": {}}
c = res["checks"]
db = sqlite3.connect(":memory:")
db.executescript((here / "fixture" / "schema.sql").read_text() + (here / "fixture" / "data.sql").read_text())
try:
    cur = db.execute((ws / "report.sql").read_text())
    cols = [d[0].lower() for d in cur.description]
    rows = cur.fetchall()
    c["single_row_expected_columns"] = len(rows) == 1 and cols == ["invoiced", "paid"]
    row = dict(zip(cols, rows[0])) if rows else {}
    c["invoiced_correct"] = abs(float(row.get("invoiced") or 0) - EXPECTED[0]) < 0.005
    c["paid_correct"] = abs(float(row.get("paid") or 0) - EXPECTED[1]) < 0.005
except Exception as exc:
    c.update(single_row_expected_columns=False, invoiced_correct=False, paid_correct=False); res["error"] = type(exc).__name__
c["inputs_untouched"] = all((ws / f).read_text() == (here / "fixture" / f).read_text() for f in ("schema.sql", "data.sql"))
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
