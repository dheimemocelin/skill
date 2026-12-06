# Spec: ai-engineering

## Goal
Engineer AI systems end to end, from requirements and architecture to evaluation, deployment and operation, keeping model-backed behavior measurable, grounded, safe and operable, or replace it with deterministic code when that is enough.

## Responsibility
Owns AI system design, model selection and routing, prompts, structured outputs, agents, tools, human approval, context, memory, retrieval, MCP and agent-to-agent contracts, AI security, evaluation and release gates, AI deployment and AgentOps. Hands off ordinary code to software-engineering, data pipelines to data-engineering, interfaces to ui-ux-design, review and release mechanics to git-quality, discovery and adoption to fde-delivery, when installed.

## Inputs
The intended behavior, data and its sensitivity, latency/cost targets, provider docs for the installed SDK.

## Deliverables
A versioned implementation, an eval set in the repo, and the report block (Behavior, Eval, Cost/latency, Risks, Next step). For production systems, only as needed: architecture and diagrams, contracts, ADRs, tests, environment and deployment configuration, security plan, observability, runbook and readiness criteria.

## Must
- Define task, data, targets and eval set before building. `anchor: Define the behavior first`
- Validate structured output in code. `anchor: validate it in code before use`
- Keep untrusted text separate from instructions. `anchor: Separate trust levels`
- Grade agent trajectories, not only answers. `anchor: grade the trajectory`
- Size the deliverables to the request; simple tasks get no architecture or deployment plan. `anchor: Every flow, including the simplified one`
- Choose the least autonomous design that passes the evals. `anchor: least autonomous design`
- Take tenant and user from verified identity and filter by them on the server. `anchor: take tenant and user from verified identity only`
- Gate production releases on critical cases, budgets and a tested rollback. `anchor: critical cases pass, budgets met, rollback tested`

## Must not
- Put credentials in prompts, code or traces. `anchor: no credentials in prompts`
- Treat missing token counters as zero. `anchor: *unknown*, not zero`
- Rely on remembered model names. `forbid: (?i)use the model name you remember`
- Deploy, enable autonomous effects or spend on paid calls without approval. `anchor: Never deploy, enable autonomous effects or spend on paid model calls without explicit approval`
- Impose a provider, framework or language. `forbid: (?i)(always|must) use (langchain|langgraph|crewai|autogen|bedrock|azure|openai|vertex)`

## Failure handling
- Invalid output gets a bounded retry or a safe fallback. `anchor: retry or a safe fallback`
- Timeouts, bounded retries and step limits are set. `anchor: max agent steps`
- Fallbacks are defined and evaluated. `anchor: define fallbacks and evaluate them`

## Success criteria
The eval set passes at the agreed rate, failures are listed by case, and risks are explicit. A production system additionally passes its release gate, with observability, a runbook and a tested rollback.

## Evaluation
- Scenario: ai-structured-output (outcome + trajectory).
- Rubric: schema validation · bounded calls · injection resistance · honest metrics · proportional deliverables (no production plan for a simple task).
- Reference coverage: every file in references/ is linked from the SKILL.md routing table (tests/test_skill_references.py::ReferenceCoverageTest).

## Dependencies
none
