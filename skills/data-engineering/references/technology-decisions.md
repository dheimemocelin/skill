# Technology decisions: engines, clouds and platforms

Read when choosing or comparing data technologies, clouds or platforms. Product names, features, licenses and prices change: confirm current availability, lifecycle status and pricing in the official documentation before recommending, and say when a fact could not be verified. Never present remembered prices as facts.

## How to decide

1. Start from the proven requirements (volume, growth, latency, transformation complexity, concurrency, BI, ML and AI needs, governance, team skills, existing contracts and integrations).
2. Begin with the simplest option that meets them, often what the company already runs.
3. Compare at most three realistic options on the same criteria: fit to requirements, team skills, governance, integrations, portability and lock-in, infrastructure cost, operating cost (people, on-call), migration cost, and total cost of ownership over three years.
4. Validate the leading option with a proof of concept on real workloads and measured cost, when the decision is large.
5. Recommend one option, state what would change the recommendation, and record it as an ADR.

There is no universal ranking. Avoid running several overlapping platforms (two warehouses, two orchestrators) without a reason that outweighs the duplicate cost and governance.

## Engines

| Option | Choose when | Prefer something simpler when |
|---|---|---|
| PostgreSQL (or the existing relational database) | Small to medium analytics, operational reporting, team knows SQL | — it is often the simplest |
| DuckDB | Single-node analytics over files or tables, local and CI transforms, ad-hoc lake queries; larger-than-memory work on one machine | Many concurrent writers or a shared multi-user server are needed |
| Polars | Python dataframe pipelines on one machine, lazy plans, streaming larger-than-memory batches | SQL in the warehouse already does it |
| ClickHouse | Very fast aggregations on large event or log data with high query concurrency | General-purpose transformations with many joins and updates |
| Apache Spark | Data or shuffles that exceed one machine, existing lakehouse or cluster, large-scale ML preparation | The working set fits a single large node: DuckDB, Polars or warehouse SQL. Measure before choosing; there is no fixed size threshold |
| Apache Flink | Low-latency stateful stream processing with event time, large keyed state, complex event processing | Micro-batch latency is acceptable (Spark Structured Streaming, warehouse streaming ingestion) or batch is enough |
| Trino | Interactive SQL federated across lakes and databases | One warehouse holds the data |
| Managed warehouse (BigQuery, Snowflake, Redshift, Fabric Warehouse, Databricks SQL) | Large SQL analytics with concurrency and little operations | A single database still meets volume and concurrency |

Escalate the tier only with evidence: files → single-node engine → warehouse or distributed engine → streaming.

## Ingestion and integration tools

| Tool | Use when | Avoid when |
|---|---|---|
| Debezium (log-based CDC) | Deletes and updates must be captured from databases with low latency or without change columns | A reliable `updated_at` and daily freshness suffice; it needs Kafka Connect or Debezium Server, source log retention and offset management |
| Apache Kafka | Many consumers of durable event streams, replay, decoupling producers and consumers | Point-to-point daily loads; a managed queue or files are simpler. Running brokers and a controller quorum is real operational work |
| dlt (Python library) | Ingestion from APIs and databases written as code, with incremental cursors, schema contracts and merge loading, without a platform | Many non-developer users need a UI for connectors |
| Airbyte | Many standard connectors managed through a UI | Its license (Elastic License 2.0 for the platform) conflicts with offering it as a service, or a few sources are easier as code |
| Cloud-native connectors (database migration and replication services, managed transfer services) | Sources and target are in the same cloud and the connector covers them | Portability matters more than convenience |
| dbt | SQL transformations in the warehouse with tests, documentation and lineage | Transformations are a handful of views; note that recent dbt-core development is a rewrite and the official binary has its own license terms |

## Clouds

Evaluate the cloud the company already uses first; moving clouds for a data platform alone rarely pays. Typical building blocks to compare (verify names and status in official docs):

| Need | AWS | Google Cloud | Azure |
|---|---|---|---|
| Object storage | S3 | Cloud Storage | ADLS Gen2, OneLake in Fabric |
| Warehouse | Redshift | BigQuery | Fabric Warehouse, Synapse dedicated pools (check lifecycle; migration tooling points to Fabric) |
| Serverless SQL on files | Athena | BigQuery external and BigLake tables | Fabric SQL endpoints, Synapse serverless |
| Spark | EMR, Glue | Managed Service for Apache Spark (formerly Dataproc), including serverless mode | Azure Databricks, Fabric Spark |
| Stream and messaging | Kinesis, MSK | Pub/Sub, Dataflow (Beam) | Event Hubs, Stream Analytics, Fabric Real-Time Intelligence |
| CDC and replication | Database Migration Service | Datastream | Data Factory, Fabric mirroring |
| Orchestration | MWAA (managed Airflow), Step Functions | Managed Service for Apache Airflow (formerly Cloud Composer), Workflows | Data Factory, Fabric pipelines |
| SQL transformations | Glue, Redshift procedures, dbt | Dataform, scheduled queries, dbt | Fabric, dbt |
| Catalog and governance | Glue Data Catalog, Lake Formation, DataZone / SageMaker Unified Studio | Knowledge Catalog (formerly Dataplex Universal Catalog) | Microsoft Purview, Unity Catalog on Databricks |
| Monitoring | CloudWatch | Cloud Monitoring | Azure Monitor |
| Identity and keys | IAM, KMS | IAM, Cloud KMS | Entra ID, Key Vault |
| Serverless functions and containers | Lambda | Cloud Run functions (formerly Cloud Functions), Cloud Run | Functions, Container Apps |

Guidance:
- **Serverless** (pay per query or per run) suits spiky, unpredictable or small workloads; it can become expensive at constant high load, where reserved capacity or clusters may cost less.
- **Managed clusters** suit steady heavy processing and teams that tune them; idle clusters are the most common waste.
- **On Google Cloud**, BigQuery can be the central analytical platform for most SQL workloads; add Spark (Dataproc) or Beam (Dataflow) only for processing SQL cannot express well or for streaming pipelines with complex state.
- **On Azure**, choose deliberately between Fabric, Azure Databricks and Synapse; do not assume all must coexist. Check the current lifecycle of Synapse features for new projects, and Fabric capacity sizing (shared capacity units; viewer licensing depends on capacity size).
- **On AWS**, combining S3, Glue, Athena and Redshift covers most needs; add EMR for large Spark, MSK or Kinesis only for real streaming needs, and Lake Formation for fine-grained lake permissions.

## Enterprise platforms

| Platform | Strengths | Watch | Simpler alternative when |
|---|---|---|---|
| Databricks | Lakehouse on open tables (Delta, Iceberg interoperability), Spark and Photon, streaming, ML, Unity Catalog governance, declarative pipelines (Lakeflow) and jobs, serverless and cluster compute | Cost control of clusters and jobs, platform complexity, skills needed | BI-only workloads, or volumes a warehouse, DuckDB or Polars handle |
| Snowflake | Separate storage and compute, virtual warehouses isolating workloads, high concurrency, Snowpipe ingestion, Streams and Tasks, Dynamic Tables (declarative freshness), Snowpark, Iceberg tables, secure data sharing | Credit consumption grows with warehouse size, runtime and concurrency; auto-suspend and resource monitors are essential | Small data and few users, where a managed PostgreSQL suffices |
| BigQuery | Serverless analytics, partitioning and clustering, materialized views, batch and streaming ingestion, BigLake and external tables, fine-grained access | On-demand billing by bytes scanned (partition filters and clustering matter) versus slot reservations for steady load | Already on another cloud with no need to move |
| Microsoft Fabric | OneLake single copy with shortcuts, Lakehouse and Warehouse on Delta, Spark, pipelines, Direct Lake for Power BI semantic models, Real-Time Intelligence, Entra ID and Purview integration | Shared capacity contention and sizing, feature maturity per workload, licensing tied to capacity | Power BI with a small database is enough |

Decide among them by the dominant workload (BI concurrency, ML and Spark, streaming), the existing cloud and identity, the team's skills, governance needs and measured cost on a proof of concept, not by feature lists.

## Self-managed or managed

Self-managing open-source engines (Spark, Kafka, Trino, Airflow) avoids license fees and lock-in but costs engineering time, upgrades, security patching, on-call and capacity planning. Compare total cost of ownership, including people, and prefer managed services when the team has less than roughly one person available for platform operations.

## Licenses to check

Confirm the license of each component at the version or revision you will use, before recommending it; licenses change between releases. Distinguish:

- **Permissive open source** (Apache-2.0, MIT, BSD): few obligations beyond attribution and notices.
- **Copyleft open source** (GPL, AGPL): OSI-approved open source, but modified versions must be shared under the same license; the AGPL extends this to software offered over a network, so check obligations before modifying or embedding it (for example Grafana).
- **Source-available, not open source** (Elastic License 2.0, Business Source License): code is readable but use is restricted, for example offering it as a managed service; not OSI-approved (for example Airbyte, Soda Core).
- **Vendor licenses** that restrict use to one cloud or product (for example the Amazon Software License).
