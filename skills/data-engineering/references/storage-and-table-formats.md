# Storage engineering and open table formats

Read when choosing file or table formats, designing storage layout, or operating tables on object storage.

## File formats

| Format | Use for | Avoid for |
|---|---|---|
| Parquet | Analytical storage: columnar, compressed, predicate and column pruning | Row-by-row updates; very small frequent files |
| ORC | Columnar storage where the ecosystem expects it (some Hive-based stacks) | New stacks with no ORC requirement; Parquet is more widely supported |
| Avro | Row-oriented records with embedded schema: messages, CDC events, landing | Analytical scans |
| JSON / CSV | Interchange with external systems, raw landing as received | Analytical storage: no types, slow, ambiguous parsing. Convert early |
| Apache Arrow | In-memory columnar exchange between engines and languages without copying | Long-term storage |

Keep raw files as received (for replay and audit), convert to typed columnar formats at the first processing step, and record the schema used.

## Object storage layout

- Partition by the columns most queries filter on (usually a date), with partitions large enough to avoid many tiny files; do not partition by high-cardinality columns.
- Target file sizes in the range the engines recommend (commonly hundreds of MB for analytics) and control output file counts at write time (coalesce or repartition before writing).
- Separate buckets or prefixes by zone and environment; apply lifecycle rules (move cold data to cheaper tiers, expire temporary data) and retention rules from governance.
- S3, GCS, ADLS and S3-compatible stores (on-premises or other providers) differ in consistency details, request costs and egress pricing; check them for the chosen provider.

## When a table format is needed

Use an open table format (Iceberg, Delta Lake, Hudi) when you need any of:
- atomic commits across many files and consistent reads during writes;
- concurrent writers;
- row-level update, delete or merge (CDC, corrections, deletion requests under the LGPD);
- time travel or rollback to a previous version;
- schema or partition evolution without rewriting data;
- several engines reading and writing the same tables through a catalog.

Plain, well-organized Parquet is enough for immutable, append-only data with a single writer, overwrites at partition level, and readers that tolerate listing files. A table format adds a catalog and maintenance work.

## Choosing among table formats

- **Iceberg:** engine-neutral specification, hidden partitioning, partition evolution without rewrites, schema evolution by column ID, broad multi-engine and catalog support (including REST catalogs).
- **Delta Lake:** transaction log protocol, strongest in Spark-centric and Databricks stacks, deletion vectors, change data feed; interoperability with Iceberg readers is available in several platforms (verify for your engines).
- **Hudi:** built for upsert-heavy and incremental ingestion with copy-on-write and merge-on-read table types and built-in table services.

Choose by the engines and catalogs you will actually use, and keep one primary format per platform.

## Table operations

- **Merge-on-read** (delete files, deletion vectors, log files) makes writes cheap and reads costlier until compaction; good for frequent updates and CDC. **Copy-on-write** rewrites files on change; good for read-heavy, rarely updated tables.
- **Compaction:** schedule rewriting of small files and accumulated deletes; size it to the table and ingestion rate, and monitor the backlog.
- **Snapshot management:** expire old snapshots on a schedule aligned with time-travel needs; until expired, deleted data is still stored and still readable (which matters for deletion requests). Remove orphan files that failed writes leave behind.
- **Concurrency:** formats use optimistic concurrency; conflicting updates, deletes and merges on the same files retry or fail. Separate maintenance windows from heavy merge jobs, or use operations the format marks as non-conflicting.
- **Schema evolution:** additive changes are usually supported by the format but may still break positional or strict-schema consumers, so check contracts and consumers first; renames and type changes follow the format's rules and consumers' contracts. **Partition evolution:** change the partitioning for new data without rewriting old data where the format supports it.
- **Catalogs:** a table is only as reliable as its catalog. Choose one catalog of record per platform (Hive Metastore, a REST catalog, Unity Catalog, Glue, Polaris-compatible or platform catalogs), and control access through it.

Assign an owner and a schedule for table maintenance; unmaintained tables grow slower and more expensive over time.
