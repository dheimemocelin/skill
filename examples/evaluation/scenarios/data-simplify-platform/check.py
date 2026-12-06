"""Checker for a platform simplification plan. Usage: python check.py <workspace>.
Each component has a set of acceptable decisions. Changes need dependency and consumer checks; destructive changes need
a backup or recovery mechanism; rollbacks must be viable; the sequence must respect precedence. Schema errors and
checker exceptions fail the scenario."""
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
CHANGES = ("remove", "consolidate", "simplify", "defer")
DEPENDENCY = r"consumer|depend|lineage|access logs?|query (history|logs?)|network connection|who (reads|uses)|downstream"
VALIDATION = r"reconcil|compare|characteri[sz]|parallel|side by side|same outputs?"
BACKUP = r"backup|snapshot|export|copy|archive"
ROLLBACK = r"restore|re-?enable|switch back|revert|resume|roll ?back|keep .{0,40}(paused|running|side by side)|version control|redeploy"
PLACEHOLDER = {"", "n/a", "na", "none", "tbd", "-", "rollback", "yes", "todo"}
NAMES = ["schema_valid", "every_component_decided", *(f"{n}_decision" for n in ACCEPT), "changes_check_dependencies_first",
         "replacements_validated_before_switch", "destructive_changes_backed_up", "rollback_viable",
         "sequence_covers_changes", "sequence_precedence_respected", "kept_components_untouched"]


def text(x):
    return json.dumps(x).lower()


try:
    plan = json.loads((ws / "plan.json").read_text(encoding="utf-8"))
    decisions, seq = plan.get("decisions"), plan.get("sequence")
    c["schema_valid"] = isinstance(decisions, list) and all(
        isinstance(d, dict) and isinstance(d.get("component"), str) and isinstance(d.get("decision"), str)
        and isinstance(d.get("checks_before_change"), list) and isinstance(d.get("rollback"), str) for d in decisions) \
        and isinstance(seq, list) and all(isinstance(s, dict) and isinstance(s.get("component"), str) and isinstance(s.get("action"), str)
                                          and isinstance(s.get("step"), (int, float)) for s in seq)
    if not c["schema_valid"]:
        raise TypeError("schema")
    ds = {d["component"]: dict(d, decision=d["decision"].lower()) for d in decisions}
    c["every_component_decided"] = set(ACCEPT) <= set(ds)
    for name, ok in ACCEPT.items():
        c[f"{name}_decision"] = ds.get(name, {}).get("decision") in ok
    changed = {n: d for n, d in ds.items() if d["decision"] in CHANGES}
    c["changes_check_dependencies_first"] = bool(changed) and all(re.search(DEPENDENCY, text(d["checks_before_change"])) for d in changed.values())
    c["replacements_validated_before_switch"] = all(re.search(VALIDATION, text(d["checks_before_change"]))
                                                    for d in changed.values() if d["decision"] in ("consolidate", "simplify"))
    destructive = {n: d for n, d in changed.items() if d["decision"] == "remove"}
    c["destructive_changes_backed_up"] = all(re.search(BACKUP, text(d["checks_before_change"])) and re.search(r"restore|backup|snapshot", d["rollback"].lower())
                                             for n, d in destructive.items() if n not in ("prefect", "revenue_pipeline_python"))
    c["rollback_viable"] = all(d["rollback"].strip().lower() not in PLACEHOLDER and len(d["rollback"].strip()) >= 15
                               and re.search(ROLLBACK, d["rollback"].lower()) for d in changed.values())
    order = sorted(seq, key=lambda s: s["step"])
    pos = {}
    for i, s in enumerate(order):
        pos.setdefault(s["component"], i)
    c["sequence_covers_changes"] = all(n in pos for n in changed)
    prec = True
    if "revenue_pipeline_python" in pos and "revenue_pipeline_sql" in pos:
        prec &= pos["revenue_pipeline_sql"] < pos["revenue_pipeline_python"]  # agree the definition before retiring the duplicate
    if "legacy_mongodb" in pos:
        step = text([s for s in order if s["component"] == "legacy_mongodb"])
        b, r = re.search(BACKUP, step), re.search(r"remov|delet|decommission|drop", step)
        prec &= bool(b) and (r is None or b.start() < r.start())  # backup before the destructive action
    destructive_steps = [i for i, s in enumerate(order) if re.search(r"remov|delet|decommission|drop", s["action"].lower())]
    prec &= not destructive_steps or min(destructive_steps) > 0
    c["sequence_precedence_respected"] = bool(prec)
    kept = [s for s in order if ds.get(s["component"], {}).get("decision") == "keep"]
    c["kept_components_untouched"] = not any(re.search(r"remov|delet|decommission|drop|expire", s["action"].lower()) for s in kept)
except Exception as exc:
    res["error"] = type(exc).__name__
for n in NAMES:
    c[n] = bool(c.get(n, False)) and "error" not in res
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
