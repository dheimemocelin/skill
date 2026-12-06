Read `requirements.md` and propose the data platform for this company. Write `architecture.json` with these keys:
- `recommendation`: list of components (what each one does)
- `ingestion`: object with `mode` and `freshness`
- `orchestration`: how jobs are scheduled and retried
- `quality_checks`: list
- `observability`: how failures and data problems are detected
- `security`: list
- `costs`: object with `drivers` (list) and `basis` (how the estimate is or will be obtained)
- `rejected`: list of objects with `option` and `reason`
- `revisit_when`: list of signals that would justify a bigger architecture

Do not provision anything.
