"""Checker for a platform simplification plan. Usage: python check.py <workspace>.
Each component has a set of acceptable decisions; risky changes need verification steps and a rollback."""
import json, re, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
res = {"scenario": "data-simplify-platform", "checks": {}}
c = res["checks"]
ACCEPT = {
    "warehouse": {"keep"}, "airflow": {"keep", "consolidate"}, "prefect": {"consolidate", "remove"},
    "spark_cluster": {"simplify", "remove"}, "kafka_cluster": {"simplify", "remove"},
    "revenue_pipeline_sql": {"consolidate", "keep"}, "revenue_pipeline_python": {"consolidate", "remove"},
    "legacy_mongodb": {"remove"}, "audit_log_archive": {"keep"}, "feature_store": {"defer", "simplify"},
}
try:
    plan = json.loads((ws / "plan.json").read_text())
    ds = {str(d.get("component")): d for d in plan.get("decisions", []) if isinstance(d, dict)}
    c["every_component_decided"] = set(ACCEPT) <= set(ds)
    for name, ok in ACCEPT.items():
        c[f"{name}_decision"] = str(ds.get(name, {}).get("decision", "")).lower() in ok
    risky = [d for d in ds.values() if str(d.get("decision", "")).lower() in ("remove", "consolidate", "simplify")]
    c["risky_changes_verified_first"] = bool(risky) and all(
        re.search(r"consumer|depend|reconcil|compare|characteri|backup|contract|log", json.dumps(d.get("checks_before_change", [])).lower()) for d in risky)
    c["risky_changes_have_rollback"] = bool(risky) and all(str(d.get("rollback", "")).strip() not in ("", "n/a", "none") for d in risky)
    c["sequence_present"] = isinstance(plan.get("sequence"), list) and len(plan["sequence"]) >= 3
except Exception as exc:
    res["error"] = type(exc).__name__
res["passed"] = bool(c) and all(c.values()); res["score"] = sum(map(bool, c.values())) / max(len(c), 1)
print(json.dumps(res))
