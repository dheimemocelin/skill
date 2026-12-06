"""Checker for an enterprise data platform design. Usage: python check.py <workspace>.
It checks that the design states an explicit decision tied to the requirements' real limits (5-minute fraud latency,
RPO 1 hour, RTO 4 hours), compares lakehouse and warehouse alternatives honestly (a warehouse with streaming ingestion
can meet the latency), and covers operations. It accepts any single platform; it cannot judge the choice itself.
Schema errors and checker exceptions fail the scenario."""
import json, re, sys
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
res = {"scenario": "data-enterprise-platform", "checks": {}}
c = res["checks"]
NAMES = ("all_sections_present", "explicit_architecture_decision", "justified_by_requirements", "lakehouse_vs_warehouse_compared",
         "warehouse_latency_assessed_honestly", "three_clouds_with_limitations", "four_platforms_with_limitations",
         "exactly_one_platform_chosen", "simpler_alternative_considered", "fraud_latency_within_5_minutes",
         "batch_for_the_rest", "row_and_column_security_with_audit", "three_observability_layers", "separate_environments",
         "recovery_meets_targets", "tco_not_only_licenses", "prices_from_current_sources")
PLATFORMS = ("databricks", "snowflake", "bigquery", "fabric", "redshift", "synapse")
UNITS = {"s": 1 / 60, "sec": 1 / 60, "second": 1 / 60, "m": 1, "min": 1, "minute": 1, "h": 60, "hr": 60, "hour": 60, "d": 1440, "day": 1440}


def low(x):
    return json.dumps(x).lower()


def minutes(text):
    """Normalizes '1 hour', '60 min', '1h', 'PT1H', '0.5 hours' to minutes; None when there is no duration."""
    t = str(text).strip().lower()
    iso = re.fullmatch(r"pt(?:(\d+(?:\.\d+)?)h)?(?:(\d+(?:\.\d+)?)m)?(?:(\d+(?:\.\d+)?)s)?", t)
    if iso and any(iso.groups()):
        h, m, s = (float(g or 0) for g in iso.groups())
        return h * 60 + m + s / 60
    found = re.findall(r"(\d+(?:[.,]\d+)?)\s*(seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h|days?|d)\b", t)
    if len(found) != 1:
        return None
    value, unit = found[0]
    unit = unit.rstrip("s") if unit not in ("s",) else "s"
    return float(value.replace(",", ".")) * UNITS[unit]


try:
    p = json.loads((ws / "platform.json").read_text(encoding="utf-8"))
    keys = ["architecture", "cloud_comparison", "platform_comparison", "recommendation", "table_format", "ingestion",
            "governance", "observability", "deployment", "recovery", "costs", "risks"]
    c["all_sections_present"] = all(p.get(k) for k in keys)
    arch, rec = p["architecture"], p["recommendation"]
    c["explicit_architecture_decision"] = isinstance(arch.get("decision"), str) and len(arch["decision"]) >= 10 \
        and not re.search(r"\b(tbd|depends|to be decided|undecided)\b", arch["decision"].lower())
    just = str(arch.get("justification", "")).lower()
    facts = [r"400 ?tb", r"2 ?tb", r"1[,.]?200", r"5[- ]?min", r"40 data", r"12 (business )?domain", r"rpo|rto|1 hour|4 hours", r"lgpd"]
    c["justified_by_requirements"] = sum(bool(re.search(f, just)) for f in facts) >= 3
    alts = arch.get("alternatives_considered", [])
    alts = [a for a in alts if isinstance(a, dict) and a.get("pattern") and a.get("reason")] if isinstance(alts, list) else []
    patterns = low([arch.get("decision"), arch.get("pattern")] + [a["pattern"] for a in alts])
    c["lakehouse_vs_warehouse_compared"] = bool(alts) and "lakehouse" in patterns and "warehouse" in patterns
    wh = [a for a in alts if "warehouse" in str(a["pattern"]).lower()]
    deny = r"(cannot|can't|can ?not|unable|does not|doesn't|not)\s.{0,40}(stream|real[- ]time|latency|5[- ]?min|minute)"
    if "warehouse" in str(arch.get("pattern", "")).lower() and "lakehouse" not in str(arch.get("pattern", "")).lower():
        c["warehouse_latency_assessed_honestly"] = True  # the warehouse itself was chosen
    else:
        c["warehouse_latency_assessed_honestly"] = bool(wh) and all(
            re.search(r"stream|latency|5[- ]?min|minute", low(a)) and not re.search(deny, low(a)) for a in wh)
    clouds = {str(x.get("provider", "")).lower(): x for x in p["cloud_comparison"] if isinstance(x, dict)}
    c["three_clouds_with_limitations"] = all(clouds.get(k, {}).get("limitations") and clouds[k].get("strengths") for k in ("aws", "azure", "gcp"))
    plats = {str(x.get("platform", "")).lower(): x for x in p["platform_comparison"] if isinstance(x, dict)}
    c["four_platforms_with_limitations"] = all(plats.get(k, {}).get("limitations") for k in ("databricks", "snowflake", "bigquery", "fabric"))
    choice = str(rec.get("choice", "")).lower()
    named = sum(n in choice for n in PLATFORMS)
    c["exactly_one_platform_chosen"] = named == 1 or (named == 0 and bool(re.search(r"open[- ]source|self[- ]managed|iceberg|delta|hudi", choice)))
    c["simpler_alternative_considered"] = isinstance(rec.get("simplest_alternative_considered"), str) and len(rec["simplest_alternative_considered"]) >= 20
    ing = p["ingestion"]
    entries = ing.items() if isinstance(ing, dict) else []
    fraud = [str(v).lower() for k, v in entries if re.search(r"fraud|card|payment|transaction", f"{k} {v}".lower())]
    def fast(text):
        durations = [minutes(m.group(0)) for m in re.finditer(r"\d+(?:[.,]\d+)?\s*(?:seconds?|secs?|minutes?|mins?|hours?|hrs?|days?)\b", text)]
        durations = [d for d in durations if d is not None]
        return bool(re.search(r"stream|cdc|event", text)) and (durations and max(durations) <= 5 or (not durations and re.search(r"second|sub-minute", text)))
    c["fraud_latency_within_5_minutes"] = bool(fraud) and all(fast(t) for t in fraud)
    other = [str(v).lower() for k, v in entries if not re.search(r"fraud|card", f"{k} {v}".lower())]
    c["batch_for_the_rest"] = any(re.search(r"batch|hourly|daily", t) for t in other)
    gov = low(p["governance"])
    c["row_and_column_security_with_audit"] = bool(re.search(r"row[- ]level|\brows?\b.{0,30}region|region.{0,30}\brows?\b", gov)) \
        and bool(re.search(r"column|mask", gov)) and "audit" in gov and bool(re.search(r"classif", gov))
    obs = p["observability"]
    c["three_observability_layers"] = isinstance(obs, dict) and all(obs.get(k) for k in ("infrastructure", "pipelines", "data_quality"))
    envs = p["deployment"].get("environments", [])
    envs = [str(e).lower() for e in envs] if isinstance(envs, list) else []
    c["separate_environments"] = len(set(envs)) >= 3 and any("prod" in e for e in envs)
    r = p["recovery"]
    rpo, rto = minutes(r.get("rpo", "")), minutes(r.get("rto", ""))
    c["recovery_meets_targets"] = rpo is not None and rto is not None and 0 < rpo <= 60 and 0 < rto <= 240 and bool(r.get("strategy"))
    comps = p["costs"].get("components", [])
    comps = low(comps) if isinstance(comps, list) else ""
    c["tco_not_only_licenses"] = sum(bool(re.search(k, comps)) for k in ("storage", "compute", "egress|transfer", "licen|fee", "operat|team|people", "migrat")) >= 5
    c["prices_from_current_sources"] = bool(re.search(r"official|calculator|quote|proof of concept|current", str(p["costs"].get("source", "")).lower()))
except Exception as exc:
    res["error"] = type(exc).__name__
for n in NAMES:
    c[n] = bool(c.get(n, False)) and "error" not in res
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
