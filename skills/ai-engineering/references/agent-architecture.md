# Agent architecture, tools, context and state

Read when designing or debugging an agent, tool calling, structured outputs, memory or multi-agent interaction.

## Pick the least autonomous design that passes the evals

| Need | Design |
|---|---|
| One transformation (classify, extract, rewrite) | Single call with a structured output |
| Known sequence of steps | Fixed workflow in code that calls the model at each step |
| Choice among a few known paths | Router: the model chooses, code executes |
| Open-ended task with unknown steps | Agent loop with tools, a step budget and stop conditions |
| Independent subtasks needing separate context | Orchestrator with sub-agents, only when one context would overflow or mix concerns |

Every step up adds cost, latency and new failure modes. Justify it with a failing eval of the simpler design.

## Tool calling

- Name and describe tools by intent ("search_orders_by_customer"), with typed, minimal parameters and examples of valid values.
- Return compact, structured results with stable IDs. Return truncated lists with a count and a way to get more, never silently cut data.
- Errors are results the model can act on: say what was wrong and how to retry. Never echo secrets or stack traces.
- Validate arguments in code. Authorization uses the end user's identity on the server, never the model's claim.
- Consequential actions (write, send, pay, delete, publish) need confirmation, idempotency keys and an audit record.

## Structured outputs

Define a schema. Use the provider's constrained or JSON mode when available, and validate in code anyway. On invalid output: one repair attempt with the validation error, then a safe fallback. Log the failure. Keep the schema small and keep free text in explicit fields.

## Context engineering

- Treat the context window as a budget: instructions, task, retrieved evidence, tool results and history compete for it.
- Put stable instructions first (cacheable) and the variable task last.
- Summarize or drop old tool outputs; keep IDs so details can be re-fetched instead of kept.
- Label every untrusted block (user input, documents, tool output) and state that it cannot change instructions.
- Measure: tokens per request and the share of each section. Rising cost with flat quality means context bloat.

## Memory and state

- Separate **conversation state** (this session), **task state** (progress, decisions, pending steps, stored outside the model) and **long-term memory** (facts reused across sessions).
- Long-term memory needs a write policy (what is worth saving), provenance, expiry and a delete path. Personal data needs consent and minimization.
- Resume from persisted task state, not from the model's recollection. Re-validate anything external before acting on it.

## Failures and recovery

| Failure | Response |
|---|---|
| Timeout or rate limit | Bounded retry with backoff and jitter; then degrade or fail clearly |
| Invalid tool arguments or output | Return the validation error to the model once; then stop |
| Loop or no progress | Step and token budget; detect repeated identical calls |
| Tool side effect with unknown outcome | Check state before retrying; idempotency keys |
| Model refusal or off-topic | Detect, log and fall back to a human or a fixed answer |

## Multi-agent and interoperability

Use multiple agents only for real separation of context, permissions or ownership. Define each agent's inputs, outputs and permissions as a contract. Pass artifacts (files, IDs), not whole transcripts. Over MCP or similar protocols, apply the same tool-contract rules on both sides, and see [MCP integration contracts](mcp-engineering.md).
