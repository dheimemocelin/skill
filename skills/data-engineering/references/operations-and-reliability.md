# Observability, DataOps, deployment and reliability

Read when deploying a data platform or pipeline, setting up monitoring and alerts, or planning recovery and operations.

## Three kinds of observability

| Kind | Questions | Typical signals |
|---|---|---|
| Infrastructure | Is the platform healthy? | CPU, memory, disk, broker and cluster health, streaming lag, quota use |
| Pipeline execution | Did the jobs run as expected? | Run status, duration, retries, backlog, throughput, records read and written, cost per run, lineage of runs |
| Data quality | Is the data right? | Freshness, volume, schema changes, nulls, duplicates, validity, distribution anomalies, reconciliation |

Cover each kind with the lightest tool that works, and do not answer data questions with infrastructure tools or the reverse.

## Proportional tooling

1. **Small platform:** structured logs per run (run ID, dataset, interval, rows, duration, status), a run-status table, quality checks in the pipeline and alerts by e-mail or chat on failure or staleness. Cloud-native monitoring (CloudWatch, Cloud Monitoring, Azure Monitor) for the managed services in use.
2. **Growing platform:** metrics in Prometheus with Grafana dashboards (or the cloud equivalent), OpenTelemetry for vendor-neutral collection, OpenLineage events from orchestrators and engines, data tests and anomaly detection in the transformation layer (for example Elementary on dbt).
3. **Large or multi-team platform:** a data catalog with lineage and quality (OpenMetadata, DataHub or a platform catalog), and an enterprise observability service (Datadog or similar) or a specialized data observability product when the coverage, correlation and on-call workflows justify the license.

Never recommend an enterprise observability platform by default. Its cost grows with hosts, metric cardinality and log volume. Check each component's license too: some open-source dashboards are AGPL (open source with network copyleft), and some data-quality tools are source-available under the Elastic License 2.0 (not open source).

Metric hygiene: bounded label cardinality (never run IDs, user IDs or partition values as labels), explicit retention, and recording rules or aggregates for expensive queries.

## SLIs, SLOs and alerts

- Define service levels per published dataset: freshness (available by a time), completeness, quality pass rate and pipeline success rate. Agree SLOs with consumers; SLAs only where contractual.
- Alert on symptoms consumers feel (data late, SLO burn, failed publication, volume anomaly, schema drift) and route each alert to the dataset owner. Show causes (CPU, lag) on dashboards, not in pages.
- Each alert says what failed, the impact, the affected consumers (from lineage) and the first action, with a runbook link.

## Incidents and recovery

- Runbook per critical pipeline: how to detect, stop bad data from propagating (pause publication, mark data as provisional), find the root cause (lineage, run logs, recent changes), fix, reprocess the affected intervals idempotently, reconcile, and tell consumers.
- After an incident: root cause analysis without blame, a regression check or test for the failure, and a follow-up owner.
- Reprocessing uses the same code path as normal runs, bounded by interval, with reconciliation before republishing.

## Deployment

- **Version everything:** pipeline code, SQL models, schemas and contracts, orchestration definitions, infrastructure and configuration, in the repository.
- **Environments:** development, test (or staging) and production with separate data, credentials and permissions. Use synthetic or masked data outside production.
- **CI/CD:** lint and unit tests, contract validation, transformation tests on fixtures, a build of the deployable artifact, deployment to test, data checks, then promotion to production. Deploy workflows with concurrency control.
- **Infrastructure as code:** use the IaC tool the organization already uses (Terraform or OpenTofu, CDK, Bicep, Pulumi, or a platform's bundles) when the infrastructure is more than a few managed services or must be reproducible across environments. Do not impose Kubernetes, Terraform or distributed systems when a managed service and a scheduler suffice.
- **Schema migrations:** reversible where possible, expand → migrate → contract for breaking changes, tested against a copy of production schemas.
- **Secrets:** from the secret store or workload identity, never in code, notebooks, configuration files or logs.
- **Network security:** private connectivity to sources and stores where available, no public endpoints for databases, least-privilege service identities.

## Reliability and recovery

- Set **RPO** (how much data may be lost) and **RTO** (how long data may be unavailable) per dataset with the business; design to them, not beyond.
- **Backups:** databases with point-in-time recovery; object storage with versioning or replication; table formats with snapshot retention matching recovery needs; catalogs and metadata backed up too. Test restores.
- **Disaster recovery:** recreate infrastructure from code, replicate data to another region or site when RTO and regulation require it, and keep raw data replayable. Run recovery drills.
- **Rollback:** keep the previous version of code, models and tables deployable; publish new tables alongside old ones and switch consumers (views, aliases, flags) so rollback is a switch, not a rebuild.
- **High availability** only where the SLO requires it; it multiplies cost.
- **Scalability:** scale on measured bottlenecks (queue age, run duration against the window, concurrency waits), and plan capacity for growth with headroom.
