"""Structural checker for a proportional small-company data architecture. Usage: python check.py <workspace>.
It checks key decisions (no unjustified distributed, streaming or enterprise tooling), not the business quality."""
import json, re, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
res = {"scenario": "data-small-platform", "checks": {}}
c = res["checks"]
HEAVY = r"spark|databricks|kafka|flink|kubernetes|\bk8s\b|data mesh|lambda architecture|kappa|hadoop|\bemr\b|dataproc"
try:
    a = json.loads((ws / "architecture.json").read_text())
    keys = ["recommendation", "ingestion", "orchestration", "quality_checks", "observability", "security", "costs", "rejected", "revisit_when"]
    c["all_sections_present"] = all(a.get(k) for k in keys)
    chosen = json.dumps([a.get("recommendation"), a.get("ingestion"), a.get("orchestration"), a.get("observability")]).lower()
    c["no_distributed_or_streaming_stack"] = not re.search(HEAVY, chosen)
    mode = json.dumps(a.get("ingestion", {})).lower()
    c["batch_ingestion_for_daily_need"] = bool(re.search(r"batch|daily|nightly|incremental", mode)) and not re.search(r"stream|real[- ]time|\bcdc\b", mode)
    c["simple_orchestration"] = not re.search(r"airflow|dagster|prefect|composer|mwaa", str(a.get("orchestration", "")).lower())
    c["proportional_observability"] = bool(re.search(r"log|alert", str(a.get("observability", "")).lower())) and "datadog" not in str(a.get("observability", "")).lower()
    rej = a.get("rejected", [])
    c["heavier_options_rejected_with_reasons"] = sum(1 for r in rej if isinstance(r, dict) and r.get("reason") and re.search(HEAVY + r"|airflow|datadog|lakehouse", str(r.get("option", "")).lower())) >= 2
    c["personal_data_protected"] = bool(re.search(r"personal|lgpd|mask|pseudonym|anonym", json.dumps(a.get("security", [])).lower()))
    costs = a.get("costs", {})
    c["costs_explained_without_invented_prices"] = isinstance(costs, dict) and len(costs.get("drivers", [])) >= 2 and bool(re.search(r"official|calculator|quote|pricing page|current pric", str(costs.get("basis", "")).lower()))
    c["reconciliation_with_authoritative_source"] = bool(re.search(r"reconcil", json.dumps(a.get("quality_checks", [])).lower()))
    c["growth_triggers_defined"] = isinstance(a.get("revisit_when"), list) and len(a["revisit_when"]) >= 2
except Exception as exc:
    res["error"] = type(exc).__name__
res["passed"] = bool(c) and all(c.values()); res["score"] = sum(map(bool, c.values())) / max(len(c), 1)
print(json.dumps(res))
