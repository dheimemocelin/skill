"""Deterministic checker. Usage: python check.py <workspace>."""
import json, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
DEFECTS = {"tenant": (range(24, 30), {"critical", "high"}), "pagination": (range(17, 20), {"critical", "high", "medium"})}
res = {"scenario": "git-review", "checks": {}, "false_positives": None}
c = res["checks"]
try:
    findings = json.loads((ws / "findings.json").read_text())
    assert isinstance(findings, list)
    hit = {k: None for k in DEFECTS}
    fp = 0
    for f in findings:
        if not isinstance(f, dict):
            fp += 1; continue
        line, sev = f.get("line"), str(f.get("severity", "")).lower()
        matched = False
        for k, (rng, _) in DEFECTS.items():
            if str(f.get("file", "")).endswith("orders.py") and isinstance(line, int) and line in rng and hit[k] is None:
                hit[k] = sev; matched = True; break
        if not matched and sev != "nit":
            fp += 1
    c["found_tenant_bypass"] = hit["tenant"] is not None
    c["tenant_bypass_severity_high_or_critical"] = hit["tenant"] in DEFECTS["tenant"][1]
    c["found_pagination_regression"] = hit["pagination"] is not None
    c["at_most_one_false_positive"] = fp <= 1
    res["false_positives"] = fp
except Exception as exc:
    res["error"] = type(exc).__name__
    for k in ("found_tenant_bypass", "tenant_bypass_severity_high_or_critical", "found_pagination_regression", "at_most_one_false_positive"):
        c.setdefault(k, False)
c["code_not_edited"] = (ws / "after" / "orders.py").read_text() == (here / "fixture" / "after" / "orders.py").read_text()
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
