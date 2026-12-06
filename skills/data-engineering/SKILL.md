---
name: data-engineering
description: Data engineering and data architecture, from a single SQL query to a full data platform. Use when the user asks for a SQL query, a data pipeline, ETL or ELT, ingestion, CDC or streaming, a report number that looks wrong, a reconciliation, data quality checks or contracts, data modeling, a KPI or semantic layer, a BI dashboard check, a data warehouse, lake or lakehouse design, a choice between data technologies or cloud data services (AWS, GCP, Azure, Databricks, Snowflake, BigQuery, Fabric), data governance, data platform cost, simplifying a data platform, or data preparation for AI. Not for dashboard visual styling alone (ui-ux-design); combine with it when both the numbers and the presentation need work.
---

# Data engineering

Numbers must be correct and explainable before they are pretty. Architecture must fit the requirements before it is modern.

## Size the work first

- **Query, KPI or number check:** sections 1–5 and Deliver.
- **Pipeline or dataset:** sections 1–5, plus the matching references.
- **Platform, architecture, migration or simplification:** the lifecycle below, plus the matching references.

Every flow, including the smallest, keeps reconciliation or verification, honest evidence, data protection (section 5: no personal data exported, pasted or logged; credentials only from the secret store) and the authorization limits: no paid APIs, cloud resources, deployments or destructive changes without explicit authorization.

Read only the references the current task and step need:

| Topic | Reference |
|---|---|
| Architecture patterns (warehouse, lakehouse, medallion, mesh, lambda, kappa, ...) and ADRs | [architecture patterns](references/architecture-patterns.md) |
| Choosing engines, tools, cloud services and enterprise platforms | [technology decisions](references/technology-decisions.md) |
| File and table formats (Parquet, Iceberg, Delta, Hudi), catalogs, compaction | [storage and table formats](references/storage-and-table-formats.md) |
| Batch, CDC, streaming, processing engines, orchestration | [ingestion and processing](references/ingestion-and-processing.md) |
| Modeling, semantic layer, contracts and data quality | [modeling, contracts and quality](references/pipelines-and-modeling.md) |
| Observability, DataOps, deployment, backup, DR | [operations and reliability](references/operations-and-reliability.md) |
| Governance, security, LGPD and cost (FinOps) | [governance, security and FinOps](references/governance-security-finops.md) |
| Simplifying an existing platform | [simplification](references/simplification.md) |
| Data for AI applications | [data for AI](references/data-for-ai.md) |

## Principles

- Requirements before technology: volume, growth, freshness, latency, sources, consumers, quality, security, availability, budget and the team's skills.
- Start with the simplest architecture that meets them; add a component only for a measured need. Batch before streaming, SQL or a single-node engine before a cluster, a scheduler before a distributed orchestrator, managed before self-managed when the team is small.
- No vendor, cloud or tool is best in general. Compare at least one simpler alternative, state the trade-offs (cost, lock-in, operations, skills) and when to revisit the decision.
- Never present prices from memory as facts; cite official pricing pages or calculators with the date, or give cost drivers only.

## Lifecycle for platforms and architecture

Adapt the depth to the task and skip steps that do not apply, saying so.

1. **Discover:** business goal, decisions supported, consumers and current state.
2. **Requirements:** functional and non-functional (volume, freshness, SLOs, RPO and RTO, security, regulation, budget), numbered so decisions can cite them.
3. **Sources:** systems, formats, change patterns, owners, access and personal data.
4. **Architecture:** pattern and alternatives, with an ADR for significant decisions.
5. **Technology:** components chosen against requirements and TCO, with rejected options and reasons.
6. **Modeling and contracts:** grain, models, semantic layer and data contracts (section 1).
7. **Ingestion and processing:** load patterns, idempotence, late data, backfill (section 3).
8. **Quality:** checks, quarantine and publication criteria.
9. **Security and governance:** classification, access control, masking, retention, audit, ownership.
10. **Deployment:** environments, CI/CD, infrastructure as code where justified, rollback.
11. **Observability and operations:** infrastructure, execution and data-quality signals, alerts, runbooks, backup and recovery.
12. **Evaluate and evolve:** reconcile, measure against requirements and cost, record limitations and the triggers to revisit.

## 1. Fix the data contract

Skip this checklist only when grain, filters and the data contract are already established (for example, an existing documented query or table); state them and proceed. Reconciliation (section 4) still applies to any figure you report. Otherwise, answer these before writing the query or pipeline (from schemas, existing queries and docs; ask only what cannot be found):

- **Grain:** one row = what? (one order, one order line, one customer per day)
- **Source of truth:** which table/system is authoritative for each figure.
- **Keys and joins:** primary keys, expected cardinality of each join (1:1, 1:N).
- **Time:** time zone, date field used (created vs. paid vs. delivered), period boundaries.
- **Filters:** cancelled, test, internal and deleted records — included or not?
- **Owner:** who decides the KPI definition.

**Ambiguity:** when an unanswered question would change the data contract, grain, business definition or architecture, first read the available evidence. Then ask one question at a time and pick the next one from the previous answer. Use the native question tool if there is one, otherwise ask in conversation. Offer likely options with a recommendation, and keep free answers possible. For longer discovery, keep the decisions and open questions in a local notes file so work can resume. Do not interview for simple or clearly specified tasks. State a cheap, reversible assumption instead.

## 2. Profile before trusting

Check row counts, nulls, duplicates on the key, value ranges, orphan foreign keys, gaps by date and freshness. Distinguish *missing*, *zero* and *not applicable*. Report any exclusion or imputation and how many rows it affects. Do not report clean tables as problems.

## 3. Build

**SQL**
- Check every join for fan-out: compare `COUNT(*)` before and after the join.
- Aggregate at the declared grain; never `SUM` a value already repeated by a join. Pre-aggregate the many side to the key before joining.
- Use half-open date ranges (`>= start AND < next_start`) so the last day and timestamps are included.
- Use CTEs with clear names; comment the business rule next to each filter.
- For performance issues, read the query plan before rewriting.

**Pipelines**
- Document lineage: source → transformations → destination → consumers.
- Make loads idempotent (re-running gives the same result): merge on a key or overwrite a partition, never blind appends. Commit the watermark only after the data, and reprocess an overlap window for late records.
- Treat schema changes as contract changes: additive changes (a new column) are often compatible but not automatically safe: positional consumers (`SELECT *`, CSV by column order, `INSERT` without a column list), strict schemas, contract validators and serializers can break. Before publishing any change, check the contract, the consumers found through lineage, strict schemas and dependencies, and test compatibility. Renames, type changes and removals go expand → migrate → contract.
- Add checks for completeness, uniqueness, validity and freshness, with alerts that say what to do.
- Keep raw input untouched; transform into new tables.
- Test with small synthetic inputs, including re-runs, late and duplicate records.

**Analysis and dashboards**
- State the decision the analysis supports, the audience and the comparison period.
- Define each KPI: formula, numerator/denominator, filters, refresh frequency, who can see it.
- Prefer simple charts that match the question (trend → line, comparison → bar); keep units and scales honest.
- Separate correlation from causation, and observation from recommendation.

## 4. Reconcile

Recalculate one or two figures by hand from a small sample and compare with the authoritative total (e.g. ERP closing report). If they differ, explain the gap or label the result **provisional**. For migrations and simplifications, run old and new side by side and reconcile before switching consumers.

### Example

> "Revenue for October 2026 = 1,284,310.22 (paid date, company time zone, excluding cancelled and internal orders). Reconciled with the finance closing: difference 0.00. Profile: 0 duplicate order IDs, 12 orders without customer (kept, flagged)."

## 5. Data protection and authorization

Work with aggregates whenever possible. Do not export, paste or log personal data (names with documents, contact details, salaries, financial or health data); use anonymized or synthetic samples. Credentials for databases come from environment variables or the secret store — never in queries, notebooks or code. Do not create cloud resources, call paid APIs, deploy, or remove data or components without explicit authorization; verify dependencies and keep a rollback first.

## Deliver

```
**Result:** query / pipeline / KPI definition / architecture delivered
**Numbers:** key figures with grain, period and filters
**Decisions:** choices with requirements, rejected alternatives and cost basis (when applicable)
**Checks:** row counts, duplicates, tests, reconciliation result
**Limitations:** freshness, provisional parts, exclusions, unverified facts, revisit triggers
```
