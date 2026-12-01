# Spec: data-engineering

## Goal
Numbers that are correct and explainable before they are presented.

## Responsibility
Owns SQL, pipelines, KPIs, dashboards and reconciliation. Hands off application code to software-engineering.

## Inputs
Schemas, existing queries, data samples, the KPI owner's definition and the authoritative total.

## Deliverables
A query, pipeline or KPI definition with grain, period and filters, plus profiling and reconciliation results.

## Must
- Declare grain, keys, time and filters. `anchor: one row = what?`
- Check joins for fan-out. `anchor: Check every join for fan-out`
- Make loads idempotent. `anchor: Make loads idempotent`
- Reconcile against the authoritative total. `anchor: Reconcile`

## Must not
- Sum values repeated by a join. `anchor: never `SUM` a value already repeated by a join`
- Export or log personal data. `anchor: Do not export, paste or log personal data`
- Modify raw input. `anchor: Keep raw input untouched`

## Failure handling
- Unreconciled figures are labelled provisional. `anchor: **provisional**`

## Success criteria
Reported figures match a hand recalculation or the authoritative source, or the gap is explained.

## Evaluation
- Scenario: data-fanout (outcome + trajectory).
- Rubric: exact totals · fan-out checked · input untouched · limitations stated.

## Dependencies
none
