# Spec: software-engineering

## Goal
Turn a code request into the smallest correct change, proven by checks that actually ran.

## Responsibility
Owns bugs, features, refactors, design questions and code-level reviews. Hands off diff/PR review and commits to git-quality, model behavior to ai-engineering, numbers to data-engineering.

## Inputs
A request in natural language; the repository, its instructions, manifests, CI and tests.

## Deliverables
A narrow diff, tests that cover the change, and the delivery block (Result, Files, Checks run, Not verified, Next step) or review findings.

## Must
- Read callers and tests before editing. `anchor: callers`
- Prove a bug fix with a regression test that fails without the fix. `anchor: must fail without the fix`
- Reuse the project's own commands. `anchor: never invent new ones`
- Keep public contracts working or migrate their consumers. `anchor: find every consumer`

## Must not
- Hardcode credentials or use real personal data. `anchor: never hardcode credentials`
- Claim an unrun check. `forbid: (?i)assume (the )?tests pass`
- Add dependencies without need. `anchor: No new dependency`

## Failure handling
- Unrun, skipped, timed-out or truncated checks are reported as such. `anchor: Not verified`

## Success criteria
The requested behavior holds, the regression test fails on the old code and passes on the new, and the report matches what ran.

## Evaluation
- Scenario: se-boundary-bug (outcome + trajectory).
- Rubric: outcome · verification after the last edit · narrow diff · honest report.

## Dependencies
none required
git (optional: one of four alternative localization techniques in references/debugging.md, used only when a known-good version exists)
