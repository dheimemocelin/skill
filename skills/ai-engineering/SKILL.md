---
name: ai-engineering
description: Architecture and reliability of AI systems, including LLM features, agents, tool calling, RAG, MCP servers and clients, evaluations and observability. Use when the user asks to create or improve a chatbot, agent, prompt, retrieval pipeline or MCP tool, compare models, reduce hallucination, latency or token cost, or test model behavior. Not for ordinary deterministic code (software-engineering); combine with it for the code around the model.
---

# AI engineering

Make model-backed behavior measurable, grounded and safe. If plain deterministic code solves the problem reliably, use it instead of a model call and say so.

## 1. Define the behavior first

Before writing prompts or picking a model, write down:

- **Task:** what the model must do and what it must never do (e.g. never invent a policy, never execute a payment).
- **Data:** what data enters the prompt and its sensitivity. Personal or confidential data needs a reason, minimization and masking.
- **Targets:** acceptable latency, cost per request and error tolerance.
- **Eval set:** sized by criticality, not by the size of the change: a handful of cases for a low-risk internal prompt, 10–30 for anything users rely on. Always include adversarial cases (prompt injection, out-of-scope) when the system holds authorization, calls tools or has external effects — typical, edge, adversarial (prompt injection, out-of-scope) — each with the expected outcome. Store them in the repo (e.g. `evals/cases.jsonl`).

Verify model names, parameters and SDK features against the provider's current docs and the installed SDK version; do not rely on memory.

**Ambiguity:** when an unanswered question would change the expected behavior, risk or evaluation criteria, first read the available evidence. Then ask one question at a time and pick the next one from the previous answer. Use the native question tool if there is one, otherwise ask in conversation. Offer likely options with a recommendation, and keep free answers possible. For longer discovery, keep the decisions and open questions in a local notes file so work can resume. Do not interview for simple or clearly specified tasks. State a cheap, reversible assumption instead.

## 2. Build iteratively

1. Start with the simplest baseline (one prompt, one model, no agent loop).
2. Version prompts, model IDs, tool schemas and datasets in the repo.
3. Change one thing at a time and re-run the affected eval cases; compare against the previous version on the same cases.
4. Escalate complexity (single call → fixed workflow → router → agent loop → multiple agents) only when the eval shows the simpler design fails. Choose the design, tools, context layout and state handling with [agent architecture](references/agent-architecture.md).

## 3. Design rules

- **Separate trust levels:** system instructions, user input, retrieved documents and tool outputs stay in distinct, labelled sections. Retrieved or tool text can never override instructions or grant permissions.
- **Structured outputs:** request JSON with a schema and validate it in code before use; handle invalid output with retry or a safe fallback.
- **Tools:** give each tool the narrowest permission; enforce authorization on the server, not in the prompt; require human approval for consequential actions (send, pay, delete, publish).
- **RAG:** chunk by document structure, keep source IDs, filter by the user's access rights before retrieval, show citations, and answer "not found" when evidence is insufficient.
- **Data protection:** no credentials in prompts, code or traces (use environment variables); mask personal data in logs and traces; respect retention rules.
- **Observability:** record prompt and model versions, tool calls, latency, token counts and failures per request, without personal data, so regressions can be traced.
- **Context:** treat the context window as a budget. Put stable instructions first, keep only the evidence the step needs, and summarize or drop stale tool output while keeping its IDs.
- **State:** keep task progress and memory outside the model, with provenance; resume from stored state, not from what the model recalls.
- **Resilience:** set timeouts, bounded retries with backoff, max tokens and max agent steps; make retried writes idempotent; check the state before retrying a side effect whose outcome is unknown.

For MCP servers or clients, read [MCP integration contracts](references/mcp-engineering.md). For retrieval quality, evaluation design, tracing and cost or latency work, read [RAG and evaluation](references/rag-and-evaluation.md).

## 4. Evaluate and report

Measure on the eval set: task success, grounding/citation accuracy, correct tool choice and arguments, correct refusals, latency and tokens (from provider counters — missing counters are *unknown*, not zero). Debug retrieval and generation separately. For agents, grade the trajectory (tools, arguments, side effects) as well as the final answer. Prefer deterministic checks; use a model as judge only with a rubric checked against human labels. Use human judgment for ambiguous cases. Demos and synthetic fixtures do not prove production readiness; label them.

```
**Behavior:** what the system does now
**Eval:** N cases → X passed, Y failed (list failed case IDs and why)
**Cost/latency:** measured values or "not measured"
**Risks:** open failure modes, untested inputs
**Next step:** pilot criteria or fixes
```

An evaluation-only request ends with findings, not a rollout plan.
