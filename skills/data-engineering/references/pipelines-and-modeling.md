# Modeling, pipelines and governance

Read when designing tables or data contracts, building or changing a pipeline, evolving a schema, or setting up data quality monitoring.

## Modeling and contracts

- Declare the grain of every table in its name or documentation, and enforce it with a unique key.
- Separate facts (events, measures) from dimensions (descriptive attributes). Decide how dimension changes are kept: overwrite, or keep history with validity dates.
- A data contract for each produced dataset states its schema, types, nullability, keys, grain, freshness target, owner and allowed values. Changes to it are reviewed like API changes.
- Store money as integers in minor units or fixed-point decimals with the currency, and timestamps in UTC with the source time zone recorded.

## Idempotent and incremental pipelines

| Pattern | Use when |
|---|---|
| Full rebuild | Small data; simplest and most reliable |
| Incremental by watermark (updated_at, sequence ID) | Append or update sources with a reliable change column |
| Partition overwrite (per day or batch) | Late data arrives inside a known window |
| Merge/upsert on business key | Sources that send updates to existing records |
| Change data capture | Deletes must be propagated or the source has no change column |

Rules:
- Running a load twice gives the same result. Use a merge on a key or overwrite a partition; never blind appends.
- Persist the watermark only after the load commits. Reprocess an overlap window to catch late data.
- Backfills reuse the same code path, parameterized by range.
- Keep raw data immutable so any step can be replayed.

## Schema evolution

- Additive changes (new nullable column) are safe. Renames, type changes and removals need expand → migrate → contract: add the new column, backfill, move consumers, then drop the old one.
- Detect upstream schema drift at ingestion and fail or quarantine. Never silently coerce.
- Version contracts and tell the consumers named in the lineage before breaking changes.

## Lineage

For each output, record its sources, transformations, schedule and consumers (dashboards, models, exports). Use lineage to assess the impact of any change before making it, and to find every consumer of a wrong number.

## Quality checks and observability

| Check | Example |
|---|---|
| Freshness | The latest partition is no older than the target |
| Volume | Row count within the expected band of recent runs |
| Uniqueness | No duplicates on the declared grain key |
| Completeness | Required columns not null; all expected partitions present |
| Validity | Values in range or in the allowed set; referential integrity |
| Reconciliation | Totals match the source of truth within tolerance |

Run checks inside the pipeline. Critical failures block publication; others warn. Each alert says what failed, the impact and the first action. Track run duration, rows read and written, and the cost per run.

## Security and governance

- Classify columns by sensitivity. Restrict access by role. Mask or pseudonymize personal data in non-production environments and in analytics where identity is not needed.
- Apply retention and deletion rules, including deleting personal data on request through every derived table named in the lineage.
- Credentials come from the secret store. Access is auditable.
