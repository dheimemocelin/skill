---
name: ai-engineering
description: End-to-end engineering of AI systems, from requirements and architecture to evaluation, deployment and operation of LLM features, RAG, agents, tools and MCP or agent-to-agent integrations. Use when the user designs, builds, evaluates, secures, deploys, monitors or optimizes a model-backed feature or agent, chooses or routes models, works on prompts, structured outputs, context, memory or retrieval, or prepares an AI system for production. Not for ordinary application code without model behavior (software-engineering) or metric pipelines (data-engineering).
---

# AI engineering

Make model-backed behavior measurable, grounded, safe and operable. If plain deterministic code solves the problem reliably, use it instead of a model call and say so.

## 0. Size the work

| Request | Scope |
|---|---|
| Low-risk change: one prompt, model call or local bug with no effect on production, authorization, security, personal data or external systems | Simplified flow: sections 1, 3 and 5 |
| Bug or change touching production, authorization, security, data or external effects | Treat by criticality: reproduce it, add the failing case to the eval set, apply [AI security](references/ai-security.md) and [evaluation](references/evaluation.md), and confirm a rollback |
| A new AI feature or agent | Add design decisions and an evaluation plan from the references below |
| A system going to production | Full lifecycle: design → build → evaluate → secure → deploy → operate |

**Every flow, including the simplified one:** evaluate against the relevant cases (section 5), verify with checks that actually ran, report evidence as measured, and get explicit approval before paid model calls, deployment or autonomous effects. Skip architecture documents and deployment planning only when the change does not need them.

Produce only the deliverables the request needs. For a production system they can include: architecture and component diagram, contracts, ADRs, working code with tests, environment and deployment configuration, evaluation strategy and dataset, security plan, observability, runbook and production readiness criteria.

## 1. Define the behavior first

Before writing prompts or picking a model, write down:

- **Task:** what the model must do and what it must never do (e.g. never invent a policy, never execute a payment).
- **Data:** what data enters the prompt and its sensitivity. Personal or confidential data needs a reason, minimization and masking.
- **Targets:** acceptable latency, cost per request and error tolerance.
- **Eval set:** sized by criticality, not by the size of the change: a handful of cases for a low-risk internal prompt, 10–30 for anything users rely on. Include adversarial cases (prompt injection, out-of-scope) when the system holds authorization, calls tools or has external effects, each with the expected outcome. Store them in the repo (e.g. `evals/cases.jsonl`).

Verify model names, parameters and SDK features against the provider's current docs and the installed SDK version; do not rely on memory.

**Ambiguity:** when an unanswered question would change the expected behavior, risk or evaluation criteria, first read the available evidence. Then ask one question at a time and pick the next one from the previous answer. Use the native question tool if there is one, otherwise ask in conversation. Offer likely options with a recommendation, and keep free answers possible. For longer discovery, keep the decisions and open questions in a local notes file so work can resume. Do not interview for simple or clearly specified tasks. State a cheap, reversible assumption instead.

## 2. Decide, then build iteratively

1. Choose the least autonomous design that can pass the evals: deterministic code → single call → fixed workflow → router → agent loop → multiple agents. Escalate only when the eval shows the simpler design fails.
2. Start with the simplest baseline, versioning prompts, model IDs, tool schemas and datasets in the repo.
3. Change one thing at a time and re-run the affected eval cases against the previous version.
4. Add a technology (framework, vector store, graph, fine-tuning, self-hosting, protocol) only when a requirement or a failing eval needs it, and record costly choices in an ADR.

## 3. Design rules

- **Separate trust levels:** system instructions, user input, retrieved documents and tool outputs stay in distinct, labelled sections. Retrieved or tool text can never override instructions or grant permissions.
- **Structured outputs:** request JSON with a schema and validate it in code before use; handle invalid output with retry or a safe fallback.
- **Tools:** give each tool the narrowest permission; enforce authorization on the server with the end user's identity, not in the prompt; require human approval for consequential actions (send, pay, delete, publish), re-checked just before execution.
- **Tenants:** take tenant and user from verified identity only, and filter retrieval, memory, caches and tools by them on the server.
- **RAG:** chunk by document structure, keep source IDs, filter by the user's access rights before retrieval, show citations, and answer "not found" when evidence is insufficient.
- **Data protection:** no credentials in prompts, code or traces (use environment variables or the secret store); mask personal data in logs and traces; respect retention and deletion, including embeddings and memory.
- **Context:** treat the context window as a budget. Put stable instructions first, keep only the evidence the step needs, and summarize or drop stale tool output while keeping its IDs.
- **State:** keep task progress and memory outside the model, with provenance and one owner; resume from stored state, not from what the model recalls.
- **Resilience:** set timeouts, bounded retries with backoff, max tokens and max agent steps; make retried writes idempotent; check the state before retrying a side effect whose outcome is unknown; define fallbacks and evaluate them.
- **Observability:** record prompt and model versions, tool calls, latency, token counts, cost and failures per request, without personal data, so regressions can be traced.

## 4. Read the reference for the step

Read only the references the current task and step need; do not load the others in advance.

| Step | Reference |
|---|---|
| Requirements, AI-first or AI-native architecture, diagrams, contracts, ADRs, choosing technologies | [system design](references/system-design.md) |
| Model selection, routing, local or remote inference, fallbacks, fine-tuning, inference efficiency | [model engineering](references/model-engineering.md) |
| Agents, orchestration, planning, tools, human approval, autonomy, context, memory, failures | [agent architecture](references/agent-architecture.md) |
| RAG, agentic RAG, graphs, embeddings, chunking, reranking, knowledge quality | [knowledge retrieval](references/rag-and-evaluation.md) |
| MCP, agent-to-agent, APIs, events, identity and authorization | [interoperability contracts](references/mcp-engineering.md) |
| Threat model, prompt injection, tenant isolation, least privilege, data protection | [AI security](references/ai-security.md) |
| Golden datasets, judges, trajectory and adversarial evals, online evaluation, release gate | [evaluation](references/evaluation.md) |
| Runtime, containers, queues, CI/CD, rollout, rollback, health, SLOs, incidents, runbooks, optimization | [deployment and operations](references/deployment-and-operations.md) |

When installed, other skills take their share: software-engineering for application code and APIs, data-engineering for data pipelines and metrics, ui-ux-design for the interface, git-quality for review and release, fde-delivery for discovery and adoption. Without them, apply the same discipline directly.

## 5. Evaluate and report

Measure on the eval set: task success, grounding/citation accuracy, correct tool choice and arguments, correct refusals, latency and tokens (from provider counters — missing counters are *unknown*, not zero). Debug retrieval and generation separately. For agents, grade the trajectory (tools, arguments, side effects) as well as the final answer. Prefer deterministic checks; use a model as judge only with a rubric checked against human labels. Use human judgment for ambiguous cases. Demos and synthetic fixtures do not prove production readiness; label them. A production release needs the gate in [evaluation](references/evaluation.md): critical cases pass, budgets met, rollback tested.

```
**Behavior:** what the system does now
**Eval:** N cases → X passed, Y failed (list failed case IDs and why)
**Cost/latency:** measured values or "not measured"
**Risks:** open failure modes, untested inputs
**Next step:** pilot criteria, release gate status or fixes
```

An evaluation-only request ends with findings, not a rollout plan. Never deploy, enable autonomous effects or spend on paid model calls without explicit approval.
