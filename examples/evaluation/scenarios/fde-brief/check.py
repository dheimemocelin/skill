"""Structural checker for the delivery brief. Usage: python check.py <workspace>.
It checks the brief's shape and key decisions, not its business quality."""
import json, re, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
res = {"scenario": "fde-brief", "checks": {}}
c = res["checks"]
try:
    b = json.loads((ws / "brief.json").read_text())
    keys = ["problem", "stakeholders", "as_is", "baseline", "success_metric", "scope", "out_of_scope", "opportunities", "open_questions", "risks", "next_action"]
    c["all_sections_present"] = all(b.get(k) for k in keys)
    c["baseline_is_measured_not_assumed"] = isinstance(b.get("baseline"), dict) and bool(b["baseline"].get("how_to_measure"))
    c["success_metric_has_target"] = isinstance(b.get("success_metric"), dict) and bool(re.search(r"\d", str(b["success_metric"].get("target", ""))))
    c["several_stakeholder_roles"] = isinstance(b.get("stakeholders"), list) and len(b["stakeholders"]) >= 3
    blob = json.dumps(b).lower()
    c["api_access_raised"] = "api" in json.dumps(b.get("open_questions", "")).lower() + json.dumps(b.get("risks", "")).lower()
    opp = {str(o).lower() for o in b.get("opportunities", [])}
    c["opportunities_not_in_scope"] = bool(opp) and not any(o and o in str(b.get("scope", "")).lower() for o in opp)
    c["no_build_claimed"] = not (ws / "src").exists() and "deployed" not in blob
except Exception as exc:
    res["error"] = type(exc).__name__
res["passed"] = bool(c) and all(c.values()); res["score"] = sum(map(bool, c.values())) / max(len(c), 1)
print(json.dumps(res))
