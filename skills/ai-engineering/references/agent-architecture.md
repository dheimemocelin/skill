# Agent architecture, tools, context and state

Read when designing or debugging an agent, tool calling, structured outputs, planning, human approval, memory or multi-agent interaction.

## Pick the least autonomous design that passes the evals

| Need | Design |
|---|---|
| One transformation (classify, extract, rewrite) | Single call with a structured output |
| Known sequence of steps | Fixed workflow in code that calls the model at each step (chain, parallel steps, evaluator loop) |
| Choice among a few known paths | Router: the model chooses, code executes |
| Open-ended task with unknown steps | Agent loop with tools, a step budget and stop conditions |
| Independent subtasks needing separate context | Orchestrator with sub-agents, only when one context would overflow or mix concerns |

Every step up adds cost, latency and new failure modes. Justify it with a failing eval of the simpler design, and keep the simpler design as the baseline in later comparisons.

## Orchestration

- **Code orchestrates** when the order is known: easier to test, cheaper, deterministic. **The model orchestrates** when the next step depends on results. Mix them: code for the skeleton, the model inside bounded steps.
- **Manager with specialists as tools:** one agent keeps ownership of the answer and calls others like functions. Use it when one voice must answer and specialists only contribute.
- **Handoff:** control moves to another agent with its own instructions and tools. Use it when the conversation genuinely changes owner (for example triage to billing). Guardrails attached to the first or last agent do not cover the middle; put checks on tools and on each handoff.
- Pass sub-agent results through as artifacts or IDs instead of paraphrasing them; every rewrite loses information.

## Planning and execution

For multi-step tasks, have the model produce a plan as structured output (steps, tool, expected result), execute step by step in code, and re-plan when a result differs from the expectation. Bound the plan length and the number of re-plans. Record the plan and each step result in task state. Let the agent check its own progress against the goal and budget, and stop with a clear status ("done", "blocked: needs X", "budget exhausted") instead of looping.

## Tool calling

- Name tools by intent with a namespace ("orders_search_by_customer"). The description says what it does, when to use it, inputs and outputs. Merge overlapping tools; fewer, clearer tools are chosen more reliably.
- Typed, minimal parameters with examples of valid values. Validate arguments in code.
- Return compact, structured results with stable IDs. Truncate with a count and a way to get more, never silently.
- Errors are results the model can act on: say what was wrong and how to fix the call. Never echo secrets or stack traces.
- Authorization uses the end user's identity on the server, never the model's claim.
- Classify each tool: read, write, external effect, destructive. Effects need idempotency keys and an audit record.

## Human in the loop

Decide per tool and per argument range what needs approval (for example payments above a limit, messages to external recipients, deletions).

1. Collect the proposed tool calls.
2. Validate them (schema, permissions, budgets) and split them into auto-approved and needs-approval. Nothing with a side effect runs before this is settled.
3. Pause the run, persisting its state, and show the approver the exact action and arguments.
4. On approval, re-check permissions and guardrails just before executing, because state may have changed. Execute each call ID at most once.
5. Record who approved what, when, bound to the exact action. Expire pending approvals; an approval must not be reused for a modified action.

Rejected or expired actions return a clear result to the agent, which then continues or stops.

## Autonomy levels

Raise autonomy only with evidence from evals and production history: (1) suggest only, (2) act with approval for every effect, (3) act alone on low-risk reversible effects, approval for the rest, (4) act alone within budgets, with audit and fast rollback. Each level states its budgets (steps, cost, records changed) and stop conditions.

## Structured outputs

Define a schema. Use the provider's constrained or JSON mode when available, and validate in code anyway. On invalid output: one repair attempt with the validation error, then a safe fallback. Log the failure. Keep the schema small and keep free text in explicit fields.

## Context engineering

- Treat the context window as a budget: instructions, tools, retrieved evidence, tool results and history compete for it. Measure tokens per section and per task.
- Order from most stable to least: system instructions, tool definitions, fixed examples, history, then the current task. Stable prefixes can be cached.
- Put critical information at the start or end; material in the middle of long contexts is used less reliably.
- Recognize failure modes: **distraction** (irrelevant content, even one document, lowers quality), **confusion** (too many similar tools or instructions), **clash** (contradictory sources), **poisoning** (a wrong fact or injected instruction gets reused). Fix by selecting less, separating sources, resolving conflicts and validating before reuse.
- Fixes, cheapest first: cache the stable prefix; replace old verbose tool outputs with a short reference that can be re-fetched (never the latest result, an active reasoning chain or an error being debugged); summarize older turns into fixed sections (goal, decisions, files or records changed, current state, next steps), updating only the new span; move independent subtasks to a separate context.
- Label every untrusted block and state that it cannot change instructions.

## Memory and state

- Separate **conversation state** (this session), **task state** (plan, progress, decisions, pending approvals, stored outside the model) and **long-term memory** (facts reused across sessions).
- Give conversation state exactly one owner: the application replays it, a session store holds it, or the provider continues it server-side. Mixing them duplicates context.
- Version persisted run state. Workers must reject versions they do not understand, and a rollback must still read state written by the newer version.
- Long-term memory needs a write policy (what is worth saving), provenance, tenant ownership, validity dates, expiry and a delete path. Start with simple stored records; add a vector index when similarity search is needed, and a graph only when relationships or "true at time T" questions matter. Never make the response wait on a memory write.
- Personal data in memory needs a legal basis, minimization and deletion, including derived embeddings.
- Resume from persisted task state, not from the model's recollection. Re-validate anything external before acting on it.

## Failures and recovery

| Failure | Response |
|---|---|
| Timeout or rate limit | Bounded retry with backoff and jitter; then fallback, degrade or fail clearly |
| Invalid tool arguments or output | Return the validation error to the model once; then stop |
| Loop or no progress | Step, token and cost budgets; detect repeated identical calls |
| Tool side effect with unknown outcome | Check state before retrying; idempotency keys |
| Model refusal or off-topic | Detect, log and fall back to a human or a fixed answer |
| Sandbox or worker crash | Resume from persisted state; cleanup must be safe to repeat |

## Multi-agent and interoperability

Use multiple agents only for real separation of context, permissions or ownership, or for large parallel workloads, and compare against a single-agent baseline on the same evals, counting the extra tokens. Define each agent's inputs, outputs and permissions as a contract, and make agent interactions visible in traces. Across process or team boundaries, see [interoperability contracts](mcp-engineering.md).
