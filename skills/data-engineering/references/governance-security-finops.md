# Governance, security and data FinOps

Read when setting up catalogs, ownership, access control, privacy controls, or when estimating, tracking or reducing data platform cost.

## Governance

- **Ownership:** every published dataset has an owner (accountable) and a steward (maintains definitions and quality). Unowned data is a candidate for removal.
- **Metadata:** technical (schemas, lineage, freshness, usage) and business (definitions, glossary terms, metric owners, sensitivity).
- **Business glossary:** one definition per term, linked to the datasets and metrics that implement it.
- **Classification:** label columns and datasets by sensitivity (public, internal, confidential, personal, sensitive personal data under the LGPD, payment data) at ingestion; propagate labels through lineage.
- **Catalog choice:** start with what the platform provides (Unity Catalog, Microsoft Purview, Lake Formation with Glue Data Catalog, DataZone / SageMaker Unified Studio, Knowledge Catalog (formerly Dataplex Universal Catalog), Snowflake or BigQuery native features) or the transformation tool's documentation. Deploy an open-source catalog (OpenMetadata, DataHub) when many teams, tables and tools need one place for search, lineage, ownership and quality; both require operating several services.

## Privacy and the LGPD

- Collect and keep only the personal data the purpose needs, with a legal basis recorded by the owner.
- Mask, pseudonymize or tokenize personal data in analytics and in non-production environments; keep re-identification keys separate and restricted.
- Retention per dataset, with automated deletion; deletion requests must reach every derived table, backup policy, snapshot (expire table snapshots) and extract named in the lineage.
- Never export, paste or log personal data in tickets, chat, notebooks outputs or test fixtures; use synthetic samples.

## Access control

- **Least privilege:** read-only by default; write access only for pipelines' service identities; administrative access separate and audited.
- **RBAC** for most cases (roles per team and function); **ABAC** (policies on tags such as sensitivity, region, domain) when the number of roles would explode.
- **Row-level security** for regional or tenant restrictions; **column-level security** and dynamic masking for sensitive columns.
- **Encryption** at rest and in transit; customer-managed keys when regulation or policy requires them.
- **Audit:** log access to sensitive data and permission changes; review periodically.
- **Environment segregation:** production data does not flow to development without masking.
- **Sharing:** share governed views or data-sharing features with expiry and revocation instead of copying extracts.
- **Credentials:** from the secret store or workload identity; rotate; never in code, configuration or logs.

## Data FinOps

Estimate before building, measure after deploying, and optimize continuously.

**Cost drivers to list:** storage (by tier and retention), compute (clusters, warehouses, serverless runs), query charges (bytes scanned or capacity), streaming, data transfer between zones, regions and clouds (egress), licenses and platform fees, reserved or committed capacity, backups and replication, duplicated data, idle resources, and the team's operating time.

**Estimating:** use the provider's official pricing pages and calculators for the region and edition, at the date of the estimate, and say so; confirm large decisions with a proof of concept measuring real workloads. Never present remembered prices as facts.

**Tracking:** tag or label resources by environment, team, domain and pipeline; report cost per pipeline, per workload, per dataset or data product, and per business unit; alert on budget anomalies.

**Common savings, measured before and after:**
- Auto-suspend or auto-stop for warehouses and clusters; shut down idle and unused resources.
- Right-size warehouses, clusters and capacity to measured utilization; reserve or commit only stable baseline load.
- Partition and cluster tables so queries scan less; avoid `SELECT *`; materialize repeated expensive queries.
- Incremental processing instead of full rebuilds where data is large.
- Storage lifecycle tiers and retention; remove duplicated copies and datasets without consumers.
- Avoid cross-region and cross-cloud transfer in hot paths.
- Consolidate overlapping tools and platforms.

**Managed versus self-managed:** compare total cost of ownership including people, on-call, upgrades and security work, not only infrastructure or license prices.
