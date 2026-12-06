# Ingestion, processing and orchestration

Read when building or fixing data ingestion, transformations, query performance or scheduling.

## Choose the load pattern by the freshness actually needed

| Pattern | Use when |
|---|---|
| Full load | Small tables, or sources without reliable change tracking; simplest and self-correcting |
| Incremental by watermark (updated_at, sequence) | The source has a reliable change column and deletes are rare or soft |
| Partition overwrite | Data arrives by period and late data stays within a known window |
| Merge / upsert on business key | Sources send updates to existing records |
| Change data capture (log-based) | Hard deletes must be propagated, no change column exists, or latency must be minutes |
| Micro-batch or streaming | A consumer decision genuinely needs minutes or seconds |

Do not recommend CDC or streaming when batch meets the freshness requirement. **ETL** (transform before loading) fits small or strictly governed targets; **ELT** (load raw, transform in the warehouse or lakehouse) fits most analytics platforms because raw data stays replayable.

## Ingestion rules

- **Idempotence:** running any load twice gives the same result. Use merge on a key, partition overwrite or delete-and-insert for the interval; never blind appends of mutable data.
- **Watermarks:** commit the new watermark in the same transaction as the data, or only after the data is committed. Use an inclusive boundary or an overlap window and deduplicate on the key, so records sharing the boundary timestamp or arriving late are not lost.
- **Late and out-of-order data:** define how late data can be and reprocess that window; in streaming, use event time with watermarks and an explicit lateness policy.
- **Delivery semantics:** assume at-least-once end to end and make sinks idempotent (deduplicate by key plus source position or event ID). Exactly-once requires transactional or idempotent sinks with offsets committed together with the output.
- **APIs:** follow pagination to the end (cursor-based preferred), respect rate limits with backoff and jitter, retry only retryable errors, checkpoint progress so a failed run resumes, and record request windows for replay. Webhooks: verify signatures, store the raw event first, acknowledge fast, process asynchronously and deduplicate.
- **Databases:** read from replicas or exports, not the primary at peak; for CDC plan the initial snapshot, re-snapshots for new tables, log retention on the source (unconsumed replication slots retain logs), and schema-change windows.
- **ERP, CRM and SaaS:** prefer official APIs or export features, respect licensing and API quotas, and map their identifiers to your keys.
- **Schema drift:** decide per source whether to evolve, freeze (fail) or discard new columns or rows; never coerce silently. Route records that fail validation to a quarantine or dead-letter table or queue with the reason, and alert.
- **Backfill:** use the same code path parameterized by interval; run it in bounded chunks; reconcile afterwards.

## Processing

**Pick the engine by the workload, not the fashion.** If the data and its largest join fit on one machine, warehouse SQL, DuckDB or Polars are simpler, cheaper and faster to develop than Spark. Measure memory and run time before moving to a distributed engine.

SQL and query optimization:
- Read the execution plan before rewriting a slow query.
- Filter early on partition and clustering columns so the engine can prune partitions and push predicates down to storage.
- Select only needed columns; avoid `SELECT *` on wide tables.
- Check join cardinality and fan-out (compare row counts before and after), pre-aggregate the many side to the join key, and use window functions instead of self-joins where possible.
- Use incremental models or materialized views for expensive, repeated transformations.

Distributed processing (Spark and similar):
- Shuffles dominate cost: reduce them with broadcast joins for small dimensions, pre-aggregation and partitioning aligned with joins.
- Skew: detect via task duration outliers; use adaptive query execution skew handling or salting of hot keys.
- Memory and spill: spill to disk means partitions are too large or memory too small; tune partition sizes before adding hardware.
- Control parallelism and output file counts; avoid many small output files.
- Streaming (Structured Streaming, Flink, Beam): checkpoints in durable storage, state size monitored, savepoints or equivalent for planned upgrades, idempotent sinks.

Python for data engineering: keep transformation functions pure and testable, process in batches or lazily rather than loading everything into memory, use typed schemas, and keep I/O at the edges.

## Orchestration

| Need | Use |
|---|---|
| A few independent scheduled jobs | Cron, a systemd timer, a cloud scheduler or the warehouse's scheduled queries, with retries, alerts and logs |
| Several dependent steps in one tool | That tool's own scheduling (dbt jobs, warehouse tasks, declarative pipelines driven by freshness targets) |
| Many interdependent pipelines across tools, backfills, partitions, data-aware triggers | A full orchestrator (Airflow, Dagster, Prefect or a managed equivalent) |

A full orchestrator is justified when dependencies, backfills and visibility across many pipelines become hard to manage, and someone can operate it. Rules for any scheduler:
- Tasks are idempotent and parameterized by their logical interval, never by "now".
- Prefer data-aware or asset-based triggers (run when the input is updated) over chains of time offsets.
- Bound retries with backoff; distinguish retryable failures from data errors that need a person.
- Limit concurrency per resource (database, API quota).
- Keep heavy work out of the orchestrator process; pass references (paths, table names), not data, between tasks.
- Make backfill a first-class, partition-scoped operation.
- Avoid two orchestrators for the same pipelines.
