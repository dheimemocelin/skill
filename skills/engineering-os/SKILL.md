---
name: engineering-os
description: Coordination of multidisciplinary deliveries, including planning, dependencies, delegation and resuming work. Use when a task spans several disciplines at once, such as a feature touching backend, database, UI and release, a data pipeline feeding a dashboard, or an AI feature with an API and an interface, or when the user asks to build or ship something end-to-end, or to resume multi-stage work from an earlier session. For a single-area task, use that specialty skill directly.
---

# Engineering OS

Use for cross-disciplinary work. Default to direct work or one specialist; size the process to complexity and risk:

- **Simple** (one area, clear, low risk): no plan; use the matching skill, run focused checks, report briefly.
- **Complex** (several areas, unclear contracts, data, security or external risk): plan by dependencies.

## Route

| Part of the task | Skill |
|---|---|
| Code, API, bugs, architecture | software-engineering |
| LLM, RAG, agents, MCP, evaluations | ai-engineering |
| SQL, pipelines, metrics, reconciliation | data-engineering |
| Screens, usability, accessibility | ui-ux-design |
| Business problem, pilot, adoption | fde-delivery |
| Review, commit, PR, release | git-quality |

Load only skills needed for the current step, several if needed; apply a missing skill's discipline directly. Choose by where failure would hurt most, not by wording. The metadata in agents/<role>.md is the canonical agent-to-skill mapping.

**Ambiguity:** if routing, scope or order is unclear, read the evidence, then ask one question at a time. Use the native question tool if available, otherwise ask in conversation, and give a recommended option. Do not interview for simple tasks.

## Plan by dependencies

1. **Resume:** recover the original goal and user corrections, then compare claims with current branch, commits, files, and validations. Preserve edits and authorship; resume pending work only.
2. **Accept:** write observable acceptance criteria (input → outcome).
3. **Order:** list slices with skill and dependencies (contract, schema, decision). Start with unblocked, high-risk slices; a changed contract reopens dependents.
4. **Parallelize:** run or delegate independent slices in parallel only when the environment supports it; never assume unavailable orchestration.
5. **Checkpoint:** for long or multi-session work, keep a progress note for the next session and load context per slice; see [coordination](references/coordination.md).

Build each slice with the smallest compatible change, secure defaults and no unrelated edits, verify it per risk, then review the full diff (independently when risk justifies it). When UI changed, include visual quality and accessibility checks.

```
**Result:** per acceptance criterion (met / not met)
**Checks run:** command → result
**Not verified / risks:** …
**Needs approval:** merge, deploy, data change, if any
```

Simple tasks: Result and Checks run only.

## Guardrails

- Human approval is required for merge, deploy, publication, destructive operations and external side effects.
- Never expose secrets or claim unrun checks; keep failures, skips and truncation visible.
- No real personal data in code, fixtures, logs or prompts.
- Stop when acceptance is met.
