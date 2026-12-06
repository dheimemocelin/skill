# Architecture simplification

Read when a data platform is costly, slow to change or hard to operate, or before adding a new component to an existing platform. The goal is less complexity with the same or better guarantees, not fewer features.

## Inventory

For each component (store, pipeline, orchestrator, service, dashboard, extract), record: purpose, owner, consumers, last read and write, dependencies, contracts, cost, security or legal requirements, and the tests that protect its behavior. Use access logs, query history, lineage, orchestrator metadata and billing, not memory.

## Look for

- Duplicate pipelines and transformations computing the same thing.
- Several owners or several sources of truth for the same entity or metric, often with different totals.
- Business rules repeated in SQL, code and BI tools.
- Data stored with no consumer; tables and dashboards no one reads.
- Layers or copies with no distinct purpose (a layer that only renames columns).
- Redundant orchestrators, warehouses or catalogs.
- Unused databases and services still running.
- Over-provisioned infrastructure: distributed or always-on clusters for small data, streaming for daily needs.
- Unnecessary dependencies and complex execution paths (many hops to produce one table).
- Fragile or environment-dependent tests that block change.

## Classify each component

| Decision | When |
|---|---|
| Keep | Has consumers or legal or security requirements, and fits its job |
| Simplify | Needed, but heavier than its job requires (replace a cluster with SQL or a single-node engine, streaming with batch) |
| Consolidate | Duplicates another component or rule; merge into one owner and one definition |
| Defer | Not needed yet but planned; pause, downsize or stop paying until the need is confirmed |
| Remove | No consumers, no requirements, no dependencies, confirmed with owners |

Something unused can still be required: audit logs, legal retention, disaster recovery copies and security controls stay.

## Before changing anything

- Verify dependencies and consumers (lineage, query and access logs, network connections, scheduled jobs).
- Check contracts, legal retention, security requirements and recovery plans.
- Identify the behavior protected by existing tests; add characterization tests for the current outputs where none exist.
- Agree a single definition with the owners when consolidating conflicting metrics, and explain the difference.

## Change safely

- Change incrementally, one component at a time, highest value and lowest risk first.
- Run old and new side by side and reconcile outputs (row counts, keys, totals by period) before switching consumers.
- Keep a rollback (paused but intact old path, final backup, configuration switch) until the new path has run cleanly through a full business cycle.
- Remove only after owners confirm, with a final backup where data is involved.
- Measure the result: cost, run time, failure rate, number of components and hops, time to make a change.

Do not remove necessary functionality just to reduce code, dependencies or cost, and do not rebuild a working system without a justified gain.
