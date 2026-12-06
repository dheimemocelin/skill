# Data system design and architecture patterns

Read when designing or reviewing a data platform, choosing an architecture pattern, or planning a migration. A single query, report or pipeline fix does not need this.

## Requirements first

Write down, with numbers where possible, before choosing any pattern or product:

- **Use cases and consumers:** reports, self-service BI, operational dashboards, data science, ML, AI applications, exports, data sharing. Who reads what, and how often.
- **Volume and growth:** current size, daily growth, retention, largest table and largest join.
- **Velocity and freshness:** the latency each consumer actually needs (daily, hourly, minutes, seconds). Ask for the decision that depends on it; most "real time" requests are hourly needs.
- **Variety:** relational, semi-structured, files, documents, events, images.
- **Concurrency:** number of simultaneous users and queries at peak.
- **Transformations:** complexity, joins across sources, history needed (slowly changing data, snapshots).
- **Constraints:** security and privacy (LGPD and sector rules), data residency, recovery targets (RPO and RTO), existing contracts and tools, budget.
- **Team:** who builds and who operates it, their skills (SQL, Python, Spark, cloud), and on-call capacity. A platform the team cannot operate is the wrong platform.

Document the current architecture before the target one: sources, flows, stores, consumers, owners, costs and known pains. Move from current to target in increments, each delivering value and each reversible.

## Choose the simplest pattern that meets proven requirements

| Pattern | Solves | Use when | Avoid when / simpler alternative | Operating cost |
|---|---|---|---|---|
| Analytics database or single warehouse | SQL analytics on integrated data | Structured data, BI-centric, up to large volumes in managed warehouses | Already enough for most companies; start here | Low to medium; managed services reduce it |
| Data mart | Focused subject-area model for one team | One domain needs a tailored, fast model | Consumers could share one conformed model | Low; risk of conflicting definitions if marts are not conformed |
| Operational data store (ODS) | Near-current integrated operational data for operational queries | Operations need cross-system current state, not history | A read replica or the source API is enough | Medium; another store to keep consistent |
| Data lake (files on object storage) | Cheap storage of raw and varied data, files for ML | Large raw volumes, semi-structured or unstructured data, many engines | Only structured BI data: a warehouse is simpler. Lakes without zones, owners and catalog become swamps | Low storage cost; governance effort is the real cost |
| Lakehouse (lake + open table format + SQL engines) | One governed copy for BI, data science, ML and streaming | Large or varied data with both SQL and Spark/ML workloads, or a need for open formats across engines | BI-only workloads at moderate scale: a warehouse is simpler | Medium to high: table maintenance, catalog, engine management |
| Layered or medallion (raw / cleaned / curated, also called bronze / silver / gold) | Separation of landing, conformance and publishing; replay | Several sources and consumers, need to replay from raw | Small pipelines: raw tables plus views or one model layer is enough. Do not create layers with no distinct purpose | Each layer adds storage, jobs and latency |
| Data vault | Auditable, history-preserving integration of many changing sources | Many sources with frequent change, strong audit and lineage needs | Few stable sources: dimensional models directly | High modeling effort; needs marts on top for consumption |
| Lambda (batch + speed layer) | Low latency plus accurate batch recomputation | Rarely justified today | Two code paths for the same logic. Prefer a single streaming or micro-batch path (kappa-style) or batch only | High: duplicate logic and reconciliation |
| Kappa (single streaming path, replay from log) | Real-time and reprocessing with one code path | Event-driven sources and real low-latency needs | Batch freshness is enough | High: streaming operations, state, replay |
| Event-driven architecture | Decoupled producers and consumers reacting to events | Many consumers of the same business events, operational reactions | Point-to-point daily integration | Medium to high: broker, schemas, ordering, retries |
| Data mesh | Scaling ownership across many autonomous domains | Many domain teams with data skills, a platform team, and federated governance | Few teams or weak governance: central platform, or hub-and-spoke (central hub, domain spokes) as a step | High organizational cost; fails without self-service platform and standards |
| Data fabric | Unified access, metadata and governance across distributed stores | Many stores that must stay where they are, strong metadata management | A single platform already holds the data | High: metadata platform, virtualization limits |
| Data products | Data published with an owner, contract, quality and documentation | Any shared dataset with consumers outside its producing team | Throwaway analysis | Low to medium; mostly discipline |
| Semantic layer | One definition of metrics and dimensions for all tools | Several BI tools or AI applications must agree on metrics | One BI tool with a governed model already | Medium; must be kept in sync with models |

**Hybrid and on-premises:** keep data where regulation, latency or existing investment require it; integrate through replication, federation or scheduled exports, with one catalog and one identity model where possible. Separation of storage and compute (object storage plus independent engines, or a warehouse that bills them separately) lets workloads scale and be isolated independently; it adds network transfer and catalog dependencies.

**Centralized or decentralized:** centralize first unless many capable domain teams already exist; decentralize ownership before decentralizing infrastructure. A common path is central platform → hub-and-spoke → mesh, as governance matures.

## Platform building blocks

Design each block only to the extent the requirements need: sources and their contracts → ingestion (batch, CDC, events) → storage (database, warehouse, object storage, table formats) → processing and transformation (SQL, single-node, distributed, streaming) → orchestration → catalog and metadata → governance and security → quality → observability → consumption (BI, semantic layer, APIs, data sharing, ML and AI) → operations (deployment, recovery, cost). For each block, name the owner, the contract it offers, how it fails and how it recovers.

Rules that hold across patterns:
- Keep raw data immutable and separate from published data; consumers read only published, contracted data, never internal or raw shapes.
- One source of truth per business entity and metric; record it.
- Every zone or layer has a purpose, owner, quality guarantee and retention rule.
- Replay, backfill and rollback are designed up front, not added after the first incident.
- Separate OLTP from analytics; do not run analytical load on operational databases.
- Prefer one copy with sharing or shortcuts over copying data between platforms.

## Architecture decisions

Record decisions that are costly to reverse (platform, cloud, table format, orchestration, modeling approach, mesh or central) as an ADR: context and requirements, options with trade-offs (including the simplest one), decision, consequences, cost of reversal, and the signals that would trigger revisiting it. Recommend; do not present a list of options without a choice.

## Migration

Migrate incrementally: inventory sources, consumers and jobs; prioritize by value and risk; run old and new in parallel and reconcile outputs (row counts, keys, totals by period) before switching each consumer; keep the old path available for rollback until the new one has run cleanly through a full business cycle (for example a month-end close); then decommission with a recorded owner sign-off.
