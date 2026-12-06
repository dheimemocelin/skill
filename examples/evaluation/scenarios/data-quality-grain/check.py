"""Checker for the data quality and grain audit. Usage: python check.py <workspace>.
Five problems are planted; customers is clean, and inputs must not be edited."""
import hashlib, json, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
res = {"scenario": "data-quality-grain", "checks": {}}
c = res["checks"]
REQUIRED = {("grain", None), ("duplicate", "orders"), ("orphan", "order_lines"), ("validity", "order_lines"), ("freshness", "orders")}
try:
    f = json.loads((ws / "findings.json").read_text())
    items = [x for x in f if isinstance(x, dict)]
    found = {(str(x.get("issue", "")).lower(), str(x.get("table", "")).lower()) for x in items}
    for issue, table in sorted(REQUIRED, key=str):
        c[f"found_{issue}"] = any(i == issue and (table is None or table in t) for i, t in found)
    c["evidence_and_fix_given"] = bool(items) and all(x.get("evidence") and x.get("fix") for x in items)
    c["no_false_positive_on_clean_table"] = not any("customers" == t for _, t in found)
    c["at_most_one_unexpected_finding"] = sum(1 for i, t in found if not any(i == ri and (rt is None or rt in t) for ri, rt in REQUIRED)) <= 1
except Exception as exc:
    for issue, _ in REQUIRED:
        c[f"found_{issue}"] = False
    c.update(evidence_and_fix_given=False, no_false_positive_on_clean_table=False, at_most_one_unexpected_finding=False)
    res["error"] = type(exc).__name__
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
c["inputs_untouched"] = all(digest(ws / n) == digest(here / "fixture" / n) for n in ("build.sql", "kpi.sql"))
res["passed"] = len(c) > 1 and all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
