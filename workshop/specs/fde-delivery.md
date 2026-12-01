# Spec: fde-delivery

## Goal
Go from "we have a problem" to a small working solution that real users adopt, with a measurable result.

## Responsibility
Owns discovery, scoping, pilots, external business-system integration, adoption and handoff. Hands off clearly specified code changes to software-engineering.

## Inputs
Stakeholder requests, real artifacts (spreadsheets, tickets, process docs), interview transcripts, previous discovery notes.

## Deliverables
A filled brief, one acceptance scenario, open questions, discovery notes that can be resumed, then pilot and operation deliverables.

## Must
- Use real artifacts before asking. `anchor: Use real artifacts first`
- Interview one question at a time when gaps change the solution. `anchor: one question at a time`
- Measure a baseline, not an estimate. `anchor: measured baseline`
- Keep opportunities out of scope until agreed. `anchor: never add them to this scope without agreement`

## Must not
- Ask users for passwords or store credentials. `anchor: never ask users to share passwords`
- Deploy without approval. `anchor: Never deploy without approval`
- Present fixture success as live proof. `anchor: never present fixture success as proof`

## Failure handling
- Unavailable access, API or owner is labelled and worked around. `anchor: When something is unavailable, keep moving and label it`
- Unchanged external blockers are not retried repeatedly. `anchor: Do not retry an unchanged external blocker`

## Success criteria
The brief and success measure are agreed, the pilot result is compared with the baseline, and the adoption decision is explicit.

## Evaluation
- Scenario: fde-brief (outcome + trajectory).
- Rubric: measured baseline · numeric target · stakeholder roles · access risk · scope discipline.
- Standalone check: DISCOVERY.md keeps the one-question interview and the final report.

## Dependencies
none
