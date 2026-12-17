---
name: engineering-os
description: Coordinate cross-disciplinary work, plan dependencies, delegate independent slices and resume multi-stage deliveries. Understand repositories, draft or audit AGENTS.md and check context drift. Use specialists directly for single-area tasks.
---

# Engineering OS

For repository discovery or instructions, see [Project Context Engineering](references/project-context.md). Default to direct work or one specialist; size the process to complexity and risk:

- **Fast Path:** clear, local, low-risk change with no public contract or data impact. Go directly to the relevant specialty, run focused checks and report briefly.
- **Standard Path:** bounded work with known contracts. State acceptance criteria, sequence only dependent steps and verify affected components together.
- **Deep Engineering:** material security, data, production or public-contract risk, or unresolved dependencies. Plan by dependencies and apply risk-based review and verification.

Reassess the path when evidence expands scope or risk. Project requirements and essential checks apply on every path.

## Route

| Part of the task | Skill |
|---|---|
| Code, API, bugs, architecture | software-engineering |
| LLM, RAG, agents, MCP, evaluations | ai-engineering |
| SQL, pipelines, metrics, reconciliation | data-engineering |
| Screens, usability, accessibility | ui-ux-design |
| Business problem, pilot, adoption | fde-delivery |
| Review, commit, PR, release | git-quality |

Load only skills needed for the current step. Apply missing disciplines directly. Route by risk. The metadata in agents/<role>.md is the canonical agent-to-skill mapping.

**Ambiguity:** inspect evidence first. If the answer changes a decision, ask one question at a time. Use the native question tool if available and offer a recommendation. Do not interview for simple tasks.

## Plan by dependencies

1. **Resume:** recover the original goal and corrections; compare claims with current branch, commits, files, and validations. Preserve edits and authorship; resume pending work only.
2. **Accept:** write observable acceptance criteria (input → outcome).
3. **Order:** list slices with skill and dependencies (contract, schema, decision). Start with unblocked, high-risk slices; a changed contract reopens dependents.
4. **Delegate selectively:** use independent slices when their isolation or parallel execution materially helps. Account for briefing, review and integration; never assume unavailable orchestration.
5. **Checkpoint:** for long or multi-session work, keep a progress note for the next session and load context per slice; see [coordination](references/coordination.md).

Make the smallest compatible change with secure defaults. Avoid unrelated edits. Verify per risk and review the full diff independently when warranted. When UI changed, include visual quality and accessibility checks.

```
**Result:** per acceptance criterion (met / not met)
**Checks run:** command → result
**Not verified / risks:** …
**Needs approval:** merge, deploy, data change, if any
```

For Fast Path, report the result and checks; include any unresolved gap that affects acceptance.

## Guardrails

- Human approval is required for merge, deploy, publication, destructive operations and external side effects.
- Never expose secrets or claim unrun checks; keep failures, skips and truncation visible.
- No real personal data in code, fixtures, logs or prompts.
- Stop when acceptance is met.
