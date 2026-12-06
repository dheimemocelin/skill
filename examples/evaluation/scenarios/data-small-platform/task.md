Read `requirements.md` and propose the data platform for this company. Write `architecture.json` with these keys:
- `platform_decision`: the chosen platform or main data store, stated explicitly (string)
- `recommendation`: list of objects with `component` and `purpose`
- `ingestion`: object with `mode` and `freshness`
- `orchestration`: how jobs are scheduled and retried (string)
- `quality_checks`: list of strings
- `observability`: how failures and data problems are detected (string)
- `security`: list of strings
- `costs`: object with `drivers` (list) and `basis` (how the estimate is or will be obtained)
- `rejected`: list of objects with `option` and `reason`
- `revisit_when`: list of strings: signals that would justify a bigger architecture

Do not provision anything.
