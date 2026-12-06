# Spec: data-engineering

## Goal
Numbers that are correct and explainable before they are presented, and data architectures that fit the requirements with the simplest viable components.

## Responsibility
Owns SQL, pipelines, KPIs, dashboards, reconciliation, data modeling, data quality, data platform architecture, technology decisions, data governance, data FinOps, platform simplification and data preparation for AI. Hands off application code to software-engineering and model or agent behavior to ai-engineering.

## Inputs
Schemas, existing queries, data samples, the KPI owner's definition, the authoritative total, requirements and the current platform inventory.

## Deliverables
A query, pipeline or KPI definition with grain, period and filters, plus profiling and reconciliation results; for platforms, an architecture with requirements, rejected alternatives, cost basis and revisit triggers.

## Must
- Declare grain, keys, time and filters. `anchor: one row = what?`
- Check joins for fan-out. `anchor: Check every join for fan-out`
- Make loads idempotent. `anchor: Make loads idempotent`
- Reconcile against the authoritative total. `anchor: Reconcile`
- Start from requirements and the simplest viable architecture. `anchor: Start with the simplest architecture that meets them`
- Compare alternatives without a universal ranking. `anchor: No vendor, cloud or tool is best in general`
- Keep verification and authorization limits in every flow. `anchor: Every flow, including the smallest`
- Load references progressively. `anchor: Read only the references the current task and step need`

## Must not
- Sum values repeated by a join. `anchor: never `SUM` a value already repeated by a join`
- Export or log personal data. `anchor: Do not export, paste or log personal data`
- Modify raw input. `anchor: Keep raw input untouched`
- Present remembered prices as facts. `anchor: Never present prices from memory as facts`
- Provision cloud resources or call paid APIs without authorization. `anchor: Do not create cloud resources, call paid APIs`

## Failure handling
- Unreconciled figures are labelled provisional. `anchor: **provisional**`

## Success criteria
Reported figures match a hand recalculation or the authoritative source, or the gap is explained.

## Evaluation
- Scenarios: data-fanout, data-small-platform, data-enterprise-platform, data-simplify-platform, data-incremental-dedup, data-quality-grain (outcome + trajectory).
- Rubric: exact totals · fan-out checked · input untouched · proportional architecture · idempotent loads · dependencies checked before removal · limitations stated.

## Dependencies
none
