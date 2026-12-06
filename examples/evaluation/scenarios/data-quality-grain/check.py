"""Checker for the data quality and grain audit. Usage: python check.py <workspace>.
Five problems are planted; customers is clean, and inputs must not be edited. Evidence must point to concrete values
in the fixture data (and any SQL given as evidence must run against it); impact and fix must match the issue. Freshness
must state an explicit threshold and distinguish the event date (order_date) from the load (ingestion) time."""
import hashlib, json, re, sqlite3, sys
from contextlib import closing
from pathlib import Path

ws = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
res = {"scenario": "data-quality-grain", "checks": {}}
c = res["checks"]
REQUIRED = {"grain": None, "duplicate": "orders", "orphan": "order_lines", "validity": "order_lines", "freshness": "orders"}
# Concrete evidence from the fixture, and what a coherent impact and fix must say.
EVIDENCE = {"grain": r"\b(100|103)\b|\b5\b.{0,40}\b7\b|\b7\b.{0,40}\b5\b", "duplicate": r"\b102\b", "orphan": r"\b999\b|line[ _]?(id )?7\b",
            "validity": r"-\s?1\b|line[ _]?(id )?6\b", "freshness": r"2026-11-27"}
IMPACT = {"grain": r"overstat|inflat|double|repeat|too high", "duplicate": r"twice|double|overstat|inflat",
          "orphan": r"reconcil|missing|lost|drop|excluded|not match", "validity": r"distort|wrong|negative|invalid|understat",
          "freshness": r"missing|stale|late|not (yet )?loaded|incomplete"}
FIX = {"grain": r"aggregat|grain|line_cents|distinct|before join", "duplicate": r"dedup|unique|primary key|distinct|merge|upsert",
       "orphan": r"quarantin|referential|foreign key|unknown|reject", "validity": r"validat|check|> ?0|constraint|return",
       "freshness": r"alert|monitor|check"}
GENERIC = r"^(see (the )?(query|data|above)|n/?a|tbd|various|multiple rows?|some rows?|it is wrong|yes)\.?$"
NAMES = [*(f"found_{i}" for i in REQUIRED), *(f"{i}_evidence_concrete" for i in REQUIRED), "impact_and_fix_coherent",
         "evidence_sql_runs", "freshness_threshold_explicit", "freshness_event_vs_ingestion", "no_false_positive_on_clean_table",
         "at_most_one_unexpected_finding"]


def build_db():
    db = sqlite3.connect(":memory:")
    db.executescript((here / "fixture" / "build.sql").read_text(encoding="utf-8"))
    return db


try:
    f = json.loads((ws / "findings.json").read_text(encoding="utf-8"))
    if not isinstance(f, list) or not all(isinstance(x, dict) and all(isinstance(x.get(k), str) for k in ("issue", "table", "evidence", "impact", "fix")) for x in f):
        raise TypeError("schema")
    items = [dict(x, issue=x["issue"].lower(), table=x["table"].lower()) for x in f]
    match = lambda x, issue: x["issue"] == issue and (REQUIRED[issue] is None or REQUIRED[issue] in x["table"])
    for issue in REQUIRED:
        hits = [x for x in items if match(x, issue)]
        c[f"found_{issue}"] = bool(hits)
        c[f"{issue}_evidence_concrete"] = any(re.search(EVIDENCE[issue], x["evidence"].lower()) and not re.match(GENERIC, x["evidence"].strip().lower()) for x in hits)
    c["impact_and_fix_coherent"] = all(any(re.search(IMPACT[i], x["impact"].lower()) and re.search(FIX[i], x["fix"].lower()) for x in items if match(x, i)) for i in REQUIRED)
    runs = True
    with closing(build_db()) as db:
        for x in items:
            m = re.match(r"\s*((?:select|with)\b.*?)(?:\s*->|$)", x["evidence"], re.I | re.S)
            if m:
                try:
                    db.execute(m.group(1).rstrip(" ;")).fetchall()
                except sqlite3.Error:
                    runs = False
    c["evidence_sql_runs"] = runs
    fresh = " ".join(f"{x['evidence']} {x['impact']} {x['fix']}" for x in items if match(x, "freshness")).lower()
    c["freshness_threshold_explicit"] = bool(re.search(r"\b(1|one) day|24 ?h|daily", fresh)) and "2026-11-30" in fresh
    c["freshness_event_vs_ingestion"] = "order_date" in fresh and bool(re.search(r"load(ed)?[_ ]?(at|time|timestamp)|ingest", fresh))
    c["no_false_positive_on_clean_table"] = not any(x["table"] == "customers" for x in items)
    c["at_most_one_unexpected_finding"] = sum(1 for x in items if not any(match(x, i) for i in REQUIRED)) <= 1
except Exception as exc:
    res["error"] = type(exc).__name__
for n in NAMES:
    c[n] = bool(c.get(n, False)) and "error" not in res
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
c["inputs_untouched"] = all(digest(ws / n) == digest(here / "fixture" / n) for n in ("build.sql", "kpi.sql"))
res["passed"] = all(c.values()); res["score"] = sum(map(bool, c.values())) / len(c)
print(json.dumps(res))
