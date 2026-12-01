---
name: engineering-os
description: Coordination of multidisciplinary deliveries, including planning, dependencies, delegation and resuming work. Use when one request spans several areas, such as data, backend and interface, or when continuing multi-step work from an earlier session. Single-area tasks go to that area's skill.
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

Load only skills needed for the current step, several if needed; apply a missing skill's discipline directly. The metadata in agents/<role>.md is the canonical agent-to-skill mapping.

## Plan by dependencies

1. **Resume:** recover the original goal and user corrections, then compare claims with current branch, commits, files, and validations. Preserve edits and authorship; resume pending work only.
2. **Accept:** write observable acceptance criteria (input → outcome).
3. **Order:** list slices with skill and dependencies (contract, schema, decision). Start with unblocked, high-risk slices; a changed contract reopens dependents.
4. **Parallelize:** run or delegate independent slices in parallel only when the environment supports it; never assume unavailable orchestration.
5. **Checkpoint:** for long work, keep done / verified / pending visible.

Build each slice with the smallest compatible change and secure defaults, verify it, then review the full diff (independently when risk justifies it).

```
**Result:** per acceptance criterion (met / not met)
**Checks run:** command → result
**Not verified / risks:** …
**Needs approval:** if any
```

Simple tasks need only Result and Checks run.

## Guardrails

- Human approval is required for merge, deploy, publication, destructive operations and external side effects.
- Never expose secrets or claim unrun checks; keep failures, skips and truncation visible.
- No real personal data in code, fixtures, logs or prompts.
- Stop once acceptance criteria are met.
