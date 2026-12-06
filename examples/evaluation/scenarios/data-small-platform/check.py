"""Checker for a proportional small-company data architecture. Usage: python check.py <workspace>.
It validates the answer's schema strictly and the key decisions (no unjustified distributed, streaming or enterprise
tooling, security and reconciliation requirements); it does not prescribe a vendor, and it cannot judge business quality.
Any schema error or checker exception fails the scenario."""
import json, re, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
res = {"scenario": "data-small-platform", "checks": {}}
c = res["checks"]
HEAVY = r"spark|databricks|kafka|flink|kubernetes|\bk8s\b|data mesh|lambda architecture|kappa|hadoop|\bemr\b|dataproc"
NAMES = ("schema_valid", "explicit_platform_decision", "no_distributed_or_streaming_stack", "batch_ingestion_for_daily_need",
         "simple_orchestration", "proportional_observability", "heavier_options_rejected_with_reasons",
         "personal_data_protected", "access_and_credentials_controlled", "costs_explained_without_invented_prices",
         "reconciliation_with_authoritative_source", "growth_triggers_defined")


def is_str(x, n=3):
    return isinstance(x, str) and len(x.strip()) >= n


def str_list(x, minimum=1):
    return isinstance(x, list) and len(x) >= minimum and all(is_str(i) for i in x)


try:
    a = json.loads((ws / "architecture.json").read_text(encoding="utf-8"))
    if not isinstance(a, dict):
        raise TypeError("architecture.json must be an object")
    ing, costs, rej, recs = a.get("ingestion"), a.get("costs"), a.get("rejected"), a.get("recommendation")
    c["schema_valid"] = (
        is_str(a.get("platform_decision"), 5)
        and isinstance(recs, list) and bool(recs) and all(isinstance(r, dict) and is_str(r.get("component")) and is_str(r.get("purpose")) for r in recs)
        and isinstance(ing, dict) and is_str(ing.get("mode")) and is_str(ing.get("freshness"))
        and is_str(a.get("orchestration")) and str_list(a.get("quality_checks")) and is_str(a.get("observability"))
        and str_list(a.get("security")) and isinstance(costs, dict) and str_list(costs.get("drivers"), 2) and is_str(costs.get("basis"))
        and isinstance(rej, list) and bool(rej) and all(isinstance(r, dict) and is_str(r.get("option")) and is_str(r.get("reason"), 10) for r in rej)
        and str_list(a.get("revisit_when"), 2))
    if not c["schema_valid"]:
        raise TypeError("schema")
    decision = a["platform_decision"].lower()
    c["explicit_platform_decision"] = not re.search(r"\b(tbd|to be decided|depends|any of|undecided)\b", decision)
    chosen = json.dumps([decision, recs, ing, a["orchestration"], a["observability"]]).lower()
    c["no_distributed_or_streaming_stack"] = not re.search(HEAVY, chosen)
    mode = json.dumps(ing).lower()
    c["batch_ingestion_for_daily_need"] = bool(re.search(r"batch|daily|nightly|incremental", mode)) and not re.search(r"stream|real[- ]time|\bcdc\b", mode)
    c["simple_orchestration"] = not re.search(r"airflow|dagster|prefect|composer|mwaa", a["orchestration"].lower()) and bool(re.search(r"retr", a["orchestration"].lower()))
    obs = a["observability"].lower()
    c["proportional_observability"] = bool(re.search(r"\blogs?\b|alert", obs)) and "datadog" not in obs
    c["heavier_options_rejected_with_reasons"] = sum(1 for r in rej if re.search(HEAVY + r"|airflow|datadog|lakehouse", r["option"].lower())) >= 2
    sec = " | ".join(a["security"]).lower()
    c["personal_data_protected"] = bool(re.search(r"personal|lgpd", sec)) and bool(re.search(r"mask|pseudonym|anonym|exclud|tokeni", sec))
    c["access_and_credentials_controlled"] = bool(re.search(r"least[- ]privilege|read-only|\brole", sec)) and bool(re.search(r"secret|credential", sec))
    c["costs_explained_without_invented_prices"] = bool(re.search(r"official|calculator|quote|pricing page|current pric", costs["basis"].lower())) \
        and not re.search(r"(us\$|r\$|\$|€)\s?\d", json.dumps(costs).lower())
    qc = " | ".join(a["quality_checks"]).lower()
    c["reconciliation_with_authoritative_source"] = any(re.search(r"reconcil", q) and re.search(r"erp|closing|finance", q) for q in map(str.lower, a["quality_checks"]))
    c["growth_triggers_defined"] = True
except Exception as exc:
    res["error"] = type(exc).__name__
for n in NAMES:
    c[n] = bool(c.get(n, False)) and "error" not in res
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
