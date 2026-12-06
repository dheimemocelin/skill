# AI system design

Read when designing a new AI system or feature, changing its architecture, or writing its design documents. For a single prompt or model call, the SKILL.md rules are enough.

## Decide where AI belongs

Start from the job, not the technology. For each step of the user's workflow, choose the least powerful mechanism that meets the requirement:

| Step needs | Use | Avoid when |
|---|---|---|
| Exact rules, arithmetic, lookups, permissions | Deterministic code, SQL, rules | Never replace these with a model |
| Unstructured input to structured data (extract, classify, summarize) | One model call with a schema | Inputs are already structured |
| Known sequence with judgment at some steps | Workflow in code that calls the model per step | The sequence changes per case |
| Unknown steps, tool use chosen at run time | Agent loop with tools, budgets and stop rules | A workflow passes the same evals |
| Separate contexts, permissions or owners | Several agents with explicit contracts | One agent's context still fits and permissions are shared |

**AI-first** means AI is added to an existing product at chosen steps; keep the deterministic path as the fallback. **AI-native** means the product depends on model behavior; then evaluation, observability and human escalation are part of the core design, not add-ons. Both still keep authorization, money and irreversible actions in code.

## Requirements

Write them before choosing models or frameworks.

- **Functional:** tasks, inputs, outputs, tools and the actions the system may take, with 3–5 concrete examples including one it must refuse.
- **Quality:** what "correct" means per task and the eval that measures it, with a target per critical case.
- **Non-functional:** latency (p50/p95 per interaction), cost per task and per month, throughput and peaks, availability, data residency, retention, privacy, accessibility, languages.
- **Risk:** who is harmed by a wrong answer or action, which actions are irreversible, and what needs human approval.
- **Constraints:** approved providers, local vs. hosted inference, budget, existing systems, skills of the team that will operate it.

Requirements that cannot be measured become open questions, not assumptions.

## Architecture document

Keep it short and versioned with the code. Include only sections that apply:

1. Context: users, systems and trust boundaries.
2. Component diagram: clients, API or gateway, orchestration (workflow or agent), model access, tools, retrieval and stores, queues, observability. Mark which components hold state and which cross a trust boundary.
3. Request flow for the main scenario and the main failure.
4. Contracts between components (below).
5. Data: sources, sensitivity, retention, where personal data flows.
6. Evaluation, security, deployment and operations plans, linked to their documents.

Use a diagram format the project already uses (Mermaid, PlantUML, C4, an image). A diagram must match the code; regenerate or delete outdated ones.

## Contracts between components

For every boundary (model, tool, retrieval, agent-to-agent, API, event):

- Input and output schema with versions, required fields and size limits.
- Errors: types, which are retryable, and what the caller does.
- Side effects, idempotency key and authorization scope.
- Timeouts, rate limits and expected latency.
- Owner and the test that proves the contract.

Model outputs crossing a boundary are untrusted until validated. Prefer IDs and artifacts over passing whole transcripts between components.

## Architecture Decision Records

Write an ADR for choices that are costly to reverse: provider or model family, hosting (local, cloud, hybrid), agent framework or none, vector store, memory design, multi-agent split, fine-tuning. Format: context, options considered, decision, consequences, and the evidence or eval result that would make you revisit it. Store ADRs where the project keeps its decisions.

## Technology decisions

Add a component only when a requirement or a failing eval needs it:

- **Agent framework:** use one when it removes real work (tool loop, tracing, handoffs) and the team can operate it; otherwise a small loop in the project's language is easier to test. Keep business logic out of framework-specific code so it can be replaced.
- **Vector store:** start with what the project already runs (for example a database with vector support) until scale or latency proves otherwise.
- **Multi-agent, graph retrieval, fine-tuning, own model hosting:** each needs evidence that the simpler option fails. See the matching reference.
- **Protocols (MCP, agent-to-agent):** use them when components are owned by different teams or reused across clients; inside one codebase a function call is simpler.
