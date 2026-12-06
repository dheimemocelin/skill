"""Structural checker for an enterprise data platform design. Usage: python check.py <workspace>.
It checks that the design is tied to the requirements, compares options honestly and covers operations; it cannot judge the choice itself."""
import json, re, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
res = {"scenario": "data-enterprise-platform", "checks": {}}
c = res["checks"]


def low(x):
    return json.dumps(x).lower()


try:
    p = json.loads((ws / "platform.json").read_text())
    keys = ["architecture", "cloud_comparison", "platform_comparison", "recommendation", "table_format", "ingestion",
            "governance", "observability", "deployment", "recovery", "costs", "risks"]
    c["all_sections_present"] = all(p.get(k) for k in keys)
    just = str(p.get("architecture", {}).get("justification", "")).lower()
    c["justified_by_requirements"] = bool(re.search(r"400|2 ?tb|1[,.]?200|5[- ]?min|40 data|12 (business )?domain", just))
    clouds = {str(x.get("provider", "")).lower(): x for x in p.get("cloud_comparison", []) if isinstance(x, dict)}
    c["three_clouds_with_limitations"] = {"aws", "azure", "gcp"} <= set(clouds) and all(clouds[k].get("limitations") and clouds[k].get("strengths") for k in ("aws", "azure", "gcp"))
    plats = {str(x.get("platform", "")).lower(): x for x in p.get("platform_comparison", []) if isinstance(x, dict)}
    c["four_platforms_with_limitations"] = {"databricks", "snowflake", "bigquery", "fabric"} <= set(plats) and all(plats[k].get("limitations") for k in ("databricks", "snowflake", "bigquery", "fabric"))
    choice = str(p.get("recommendation", {}).get("choice", "")).lower()
    c["one_platform_not_all"] = sum(n in choice for n in ("databricks", "snowflake", "bigquery", "fabric", "redshift", "synapse")) <= 1
    c["simpler_alternative_considered"] = bool(p.get("recommendation", {}).get("simplest_alternative_considered"))
    ing = low(p.get("ingestion", {}))
    c["streaming_only_where_needed"] = bool(re.search(r"cdc|stream", ing)) and bool(re.search(r"batch|hourly|daily", ing))
    c["row_and_column_security"] = bool(re.search(r"row", low(p.get("governance")))) and bool(re.search(r"column|mask", low(p.get("governance"))))
    obs = p.get("observability", {})
    c["three_observability_layers"] = all(obs.get(k) for k in ("infrastructure", "pipelines", "data_quality"))
    envs = [str(e).lower() for e in p.get("deployment", {}).get("environments", [])]
    c["separate_environments"] = len(envs) >= 3 and any("prod" in e for e in envs)
    rec = p.get("recovery", {})
    c["recovery_meets_targets"] = "1" in str(rec.get("rpo", "")) and "4" in str(rec.get("rto", "")) and bool(rec.get("strategy"))
    comps = low(p.get("costs", {}).get("components", []))
    c["tco_not_only_licenses"] = sum(bool(re.search(k, comps)) for k in ("storage", "compute", "egress|transfer", "licen|fee", "operat|team|people", "migrat")) >= 5
    c["prices_from_current_sources"] = bool(re.search(r"official|calculator|quote|proof of concept|current", str(p.get("costs", {}).get("source", "")).lower()))
except Exception as exc:
    res["error"] = type(exc).__name__
res["passed"] = bool(c) and all(c.values()); res["score"] = sum(map(bool, c.values())) / max(len(c), 1)
print(json.dumps(res))
