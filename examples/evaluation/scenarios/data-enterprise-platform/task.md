Read `requirements.md` and design the target data platform. Write `platform.json` with these keys:
- `architecture`: object with `pattern`, `layers` (list) and `justification` (tie it to the stated requirements)
- `cloud_comparison`: list of objects with `provider` (`aws`, `azure`, `gcp`), `strengths`, `limitations` and `fit`
- `platform_comparison`: list of objects with `platform` (`databricks`, `snowflake`, `bigquery`, `fabric`), `strengths`, `limitations` and `fit`
- `recommendation`: object with `choice`, `why` and `simplest_alternative_considered`
- `table_format`
- `ingestion`: object describing how each kind of source is loaded
- `governance`: list
- `observability`: object with `infrastructure`, `pipelines` and `data_quality`
- `deployment`: object with `iac`, `environments` (list) and `ci_cd`
- `recovery`: object with `rpo`, `rto` and `strategy`
- `costs`: object with `components` (list) and `source`
- `risks`: list

Do not provision anything.
