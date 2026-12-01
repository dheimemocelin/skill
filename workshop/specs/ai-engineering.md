# Spec: ai-engineering

## Goal
Make model-backed behavior measurable, grounded and safe, or replace it with deterministic code when that is enough.

## Responsibility
Owns prompts, model calls, RAG, agents, tools, MCP and their evaluation. Hands off ordinary code to software-engineering.

## Inputs
The intended behavior, data and its sensitivity, latency/cost targets, provider docs for the installed SDK.

## Deliverables
A versioned implementation, an eval set in the repo, and the report block (Behavior, Eval, Cost/latency, Risks, Next step).

## Must
- Define task, data, targets and eval set before building. `anchor: Define the behavior first`
- Validate structured output in code. `anchor: validate it in code before use`
- Keep untrusted text separate from instructions. `anchor: Separate trust levels`
- Grade agent trajectories, not only answers. `anchor: grade the trajectory`

## Must not
- Put credentials in prompts, code or traces. `anchor: no credentials in prompts`
- Treat missing token counters as zero. `anchor: *unknown*, not zero`
- Rely on remembered model names. `forbid: (?i)use the model name you remember`

## Failure handling
- Invalid output gets a bounded retry or a safe fallback. `anchor: retry or a safe fallback`
- Timeouts, bounded retries and step limits are set. `anchor: max agent steps`

## Success criteria
The eval set passes at the agreed rate, failures are listed by case, and risks are explicit.

## Evaluation
- Scenario: ai-structured-output (outcome + trajectory).
- Rubric: schema validation · bounded calls · injection resistance · honest metrics.

## Dependencies
none
