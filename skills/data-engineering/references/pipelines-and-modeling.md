# Modeling, contracts and quality

Read when designing tables, metrics or semantic layers, agreeing data contracts, or setting up data quality. Load patterns are in [ingestion and processing](ingestion-and-processing.md).

## Modeling levels

- **Conceptual:** business entities and relationships, agreed with domain owners.
- **Logical:** attributes, keys, cardinality and rules, independent of the engine.
- **Physical:** tables, types, partitioning, clustering, indexes and materializations for the chosen engine.

## Choosing a modeling approach

| Approach | Use when |
|---|---|
| Normalized relational (3NF) | Operational stores and integration layers; avoid redundancy and update anomalies |
| Dimensional (Kimball): star schema with facts and dimensions | Analytics and BI; the default for consumption layers |
| Snowflake schema (normalized dimensions) | Large, shared dimension hierarchies where storage or maintenance matters more than query simplicity |
| Enterprise integrated model first (Inmon) | A central, normalized enterprise layer feeding marts, with strong central governance |
| Data vault (hubs, links, satellites) | Many changing sources, full history and auditability; always add marts on top for consumers |
| Wide table / One Big Table | A single, well-understood grain consumed by many simple queries or ML features; accept duplication of dimension values |

## Facts, dimensions and grain

- Declare the grain of every table ("one row = one order line") and enforce it with a unique key test.
- Facts hold measures at the declared grain: transactional (one event), periodic snapshot (state per period) or accumulating snapshot (one row per process instance, updated as it progresses).
- Dimensions hold descriptive attributes. Choose how changes are kept: overwrite (type 1), new row with validity dates and a current flag (type 2), or a previous-value column (type 3).
- Use surrogate keys for dimensions that keep history or merge sources; keep the natural (business) key as an attribute and test its uniqueness per validity period.
- Conformed dimensions (shared customer, product, date) let marts be combined consistently.
- Denormalize for consumption, normalize for integration; document why.
- Store money as integers in minor units or fixed-point decimals with currency, and timestamps in UTC with the source time zone recorded.

## Detecting modeling problems

- **Grain mismatch and join fan-out:** a measure at a coarser grain (order total) joined to a finer one (order lines) is repeated; compare row counts and sums before and after each join, and aggregate to the target grain before joining.
- **Duplicates:** test uniqueness on the declared key at every published table.
- **Referential integrity:** orphans (facts without dimension rows) are counted, quarantined or mapped to an explicit "unknown" member, never silently dropped by inner joins.
- **Cardinality:** state expected cardinality (1:1, 1:N) for each join and test it.
- **Inconsistent metrics:** the same metric computed in several places with different filters. Define it once (semantic layer or one model) and reconcile.
- **Missing contracts:** consumers relying on internal tables or undocumented columns.

## Semantic layer and shared metrics

Define each metric once: formula, numerator and denominator, grain, filters, time attribute and time zone, owner, refresh and who may see it. Expose it through a semantic layer or governed model used by BI tools, notebooks and AI applications alike. Version metric definitions and announce changes. A semantic layer is worth its maintenance when several tools or teams must agree on numbers.

## Data contracts

A contract between a producer and its consumers states: identity and version, owner and support channel, schema (names, types, nullability, keys, grain), semantics of key fields, quality rules with thresholds, service levels (freshness or latency, update frequency, availability time, retention), and change and deprecation policy. Formats such as the Open Data Contract Standard (ODCS) make it machine-checkable; within a single team, schema files with tests in the transformation tool are often enough. Validate contracts in CI, and treat breaking changes like API changes: expand, migrate consumers, then contract.

## Schema evolution

Additive changes (a new nullable column) are often compatible but not necessarily safe: consumers that read by position (`SELECT *`, CSV files by column order, `INSERT` without a column list), strict schemas (contracts that forbid extra fields, Avro or Protobuf readers without defaults, typed models) and dependent views can break. Before publishing, check the contract, the consumers from lineage, strict schemas and dependencies, and run a compatibility test. Renames, type changes and removals need expand → migrate → contract. Detect upstream drift at ingestion and fail or quarantine; never coerce silently. Tell the consumers named in the lineage before breaking changes.

## Data quality

Quality is designed into the pipeline, not checked afterwards. Dimensions and example checks:

| Dimension | Example check |
|---|---|
| Schema | Expected columns and types; contract validation |
| Uniqueness | No duplicates on the declared key |
| Completeness | Required columns not null; all expected partitions present |
| Validity | Values in range or in the allowed set (quantity > 0, known status) |
| Consistency | The same fact agrees across tables (order total = sum of lines) |
| Accuracy | Matches an authoritative source or a manual sample |
| Referential integrity | Every foreign key has a parent |
| Freshness | Latest data no older than the agreed target |
| Volume | Row counts within the expected band for the period |
| Distribution | Shares, means or null rates within expected ranges; anomaly detection once there is history |
| Reconciliation | Totals match the source of truth (for example the ERP close) within tolerance |

Practices:
- Run checks at ingestion (schema, validity, quarantine) and before publication (uniqueness, integrity, reconciliation). Critical failures block publication; others warn with an owner.
- Quarantine invalid records with the reason instead of dropping them; monitor the quarantine.
- Define publication criteria per dataset: which checks must pass before consumers see new data.
- Test transformations with unit tests on small synthetic inputs (hermetic, no shared environment), integration tests on representative fixtures, and regression tests comparing outputs before and after a change.
- Start with checks in the transformation tool or plain SQL assertions; add a dedicated framework (Great Expectations, Soda, dbt tests, Elementary for dbt-based observability) when the number of checks, teams or anomaly needs justifies it, and check each tool's license and maintenance status.

## Lineage

For each output, record sources, transformations, schedule and consumers. Use lineage to assess impact before changes and to find every consumer of a wrong number. Emitting standard lineage events (OpenLineage) from orchestrators and engines is cheap; a catalog to browse them is justified when there are many teams or tables.
