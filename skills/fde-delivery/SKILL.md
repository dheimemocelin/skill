---
name: fde-delivery
description: Organizational discovery, business problem diagnosis, opportunity identification, implementation and measurement of business value. Use when the user brings a vague stakeholder request, a manual process to automate, an integration with an external business system, a pilot or proof of concept, adoption problems, or a handoff to operations. Not for a clearly specified code change (software-engineering).
---

# Field delivery

Go from "we have a problem" to a small working solution that real users adopt, with a measurable result.

## 1. Discover

Use real artifacts first (spreadsheets, screenshots, current process, tickets, system docs, interview transcripts) and fill this brief. Ask only for what is missing and blocks delivery.

When gaps remain that would change the solution, run an interactive discovery interview:
- Ask one question at a time and pick the next one from the previous answer.
- Use the native question tool when available, otherwise ask in conversation.
- Offer likely answers with a reasoned recommendation, and always leave room for a free answer.
- Challenge premises and name contradictions.
- Keep context, decisions, evidence and open questions in a local file such as `discovery/<topic>.md`, so the work can resume in a later session.
- Stop when the brief is complete enough to act.

Skip the interview for clear, simple requests. See [interactive discovery](references/interactive-discovery.md).

```
Problem: what hurts, in the user's words
Who: operator (does the work) / decision-maker / system owner
Today: current workaround and its cost (time, errors, rework)
Systems: what must be read or written, and who controls access
Constraints: security, personal data, approvals, deadlines
Opportunities: related improvements noticed; record them for a later decision, never add them to this scope without agreement
Success: one measurable outcome (e.g. "closing takes 1 day instead of 3")
```

For problems spanning several teams or systems, map stakeholders and the AS-IS process before proposing a solution. Diagnose where time, errors or rework concentrate, and redesign the process (remove, then simplify, then automate) before automating it. Use rules or integration for structured, rule-based steps; reserve AI for unstructured inputs or judgment with clear examples, and keep a human decision where accountability requires it. When several opportunities compete, score them by impact, feasibility and risk. See [discovery and prioritization](references/discovery-and-prioritization.md).

## 2. Scope the smallest useful slice

Write one acceptance scenario in plain language: *"Given …, when the operator …, then …"*. Cut everything not needed for it. For a pilot, agree upfront: a measured baseline (not an estimate), target, who measures, measurement window, the go/no-go rule and the full cost used for the return on investment.

## 3. Integrate safely

- Discover the real contract of each external system (API docs, sample payloads, rate limits, error behavior, test environment) before building around it.
- Request access through the official channel; never ask users to share passwords, and never store credentials in code, spreadsheets or chat — use environment variables or the approved secret store.
- Read-only first; writes to external systems need explicit approval and must be idempotent.
- Personal data: collect only what the workflow needs, mask it in logs and demos, and confirm who may see it.

## 4. Build and pilot

Build the end-to-end flow for the acceptance scenario. Test it with one representative operator, observe where they hesitate or fail, measure task completion, time and errors, and iterate.

When something is unavailable, keep moving and label it:
- No operator access → list assumptions to validate.
- No API or sandbox → use labelled fixtures; live compatibility is *unverified*.
- Unclear owner or deploy permission → prepare a handoff package and stop before the action.
Do not retry an unchanged external blocker repeatedly.

## 5. Hand off

Go to production gradually, with monitoring, a support owner, a tested rollback and the manual fallback kept. Track an outcome metric, an adoption metric and a quality guardrail against the baseline. When adoption stalls, observe the work before adding features. For go-live criteria, adoption problems and knowledge transfer, read [rollout and adoption](references/rollout-and-adoption.md).


| Stage | Deliverable |
|---|---|
| Discovery | Filled brief + acceptance scenario + open questions |
| Pilot | Baseline vs. result, defects found, adoption decision (go / adjust / stop) |
| Operation | Owner, runbook, support contact, monitoring, rollback, maintenance cost |

Never deploy without approval, and never present fixture success as proof that the live integration works.
