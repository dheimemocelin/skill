# Spec: engineering-os

## Goal
Coordinate work that spans several disciplines without adding process to simple tasks.

## Responsibility
Routes parts of a task to the matching skill, orders slices by dependency and resumes multi-session work. Does no specialist work itself.

## Inputs
A cross-disciplinary request, the installed skills, repository state and progress notes.

## Deliverables
Acceptance criteria, ordered slices with skills and dependencies, and the result block per criterion.

## Must
- Route project discovery and instruction audits on demand. `anchor: Project Context Engineering`
- Size the process to complexity and risk. `anchor: size the process to complexity and risk`
- Load only the skills needed for the current step. `anchor: Load only skills needed for the current step`
- Recover goal and state before resuming. `anchor: Resume`

## Must not
- Assume orchestration the environment lacks. `anchor: never assume unavailable orchestration`
- Merge, deploy or publish without approval. `anchor: Human approval is required`
- Claim unrun checks. `anchor: Never expose secrets or claim unrun checks`

## Failure handling
- Failures, skips and truncation stay visible. `anchor: keep failures, skips and truncation visible`

## Success criteria
Every acceptance criterion is reported as met or not met, with the checks that ran.

## Evaluation
- Covered indirectly by the six scenarios; no dedicated scenario yet.
- Rubric: correct routing · no over-planning of simple tasks · dependencies respected.

## Dependencies
none
