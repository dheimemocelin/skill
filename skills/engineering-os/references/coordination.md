# Coordination, context and continuity

Read for work that spans several sessions, several skills or delegated agents.

## Choose specialties from the work, not the wording

Map each slice to the discipline whose failure would hurt most. For example, a dashboard with wrong totals is data-engineering even if the request mentions the screen. A slow page may be software-engineering (backend), data-engineering (query) or ui-ux-design (rendering). Find the bottleneck before choosing. Add a second skill only when a slice has a real second risk.

## Context budget

- Load a specialty or reference when the current decision needs it; reuse evidence already collected.
- Read files by symbol or section; search before reading whole files.
- Before compacting, record requirements and corrections, decisions, verified evidence and remaining state in the progress note. Keep pointers to source and test results. Recheck only the facts that may have changed.
- Return conclusions and evidence from delegated slices. If model selection is available and authorized, use a model sufficient for the task and escalate on unresolved complexity or risk.

## Delegation contract

When the environment supports sub-agents, give each one: the goal, the acceptance criteria, the files or interfaces in scope, what is out of scope, permissions (read-only or allowed writes), and the expected output (result, evidence, open questions). Integrate by checking the evidence; do not trust a summary of a summary. Without sub-agents, run the same slices sequentially.

## Progress note (session continuity)

Keep a short note where the next session will find it, such as the PR description, an issue, the task list or a file the project already uses for this. Never put secrets or personal data in it.

```
Goal: …
Acceptance: … (met / pending)
Done and verified: slice → evidence (commit, test command)
In progress: slice, current hypothesis
Decisions: decision → reason
Next: …
Blockers / approvals needed: …
```

When resuming, trust the repository and test results over the note, and update the note when they differ.

## Risk-proportional verification

| Risk | Verification |
|---|---|
| Low (internal, reversible, covered by tests) | Focused tests for the change |
| Medium (shared code, user-visible behavior) | Related suites, plus manual check of the main path |
| High (security, money, data migration, public contract, production side effects) | Full suite, adversarial review, a rollback plan, and explicit approval before side effects |
