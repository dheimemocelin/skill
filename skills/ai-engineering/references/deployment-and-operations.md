# Deployment and operations (AgentOps)

Read when deploying an AI system, preparing production readiness, or operating, monitoring and optimizing it. Reuse the project's existing platform, CI/CD, container and cloud conventions; this reference says what an AI workload adds, not which vendor to use.

## Runtime shape

| Workload | Shape |
|---|---|
| Interactive, short (under a few seconds) | Synchronous API behind the existing gateway, with streaming if useful |
| Long-running or tool-heavy agent runs | Accept the request, enqueue it, process in workers, report progress and the result by polling, webhook or events |
| Batch (classification, enrichment, evals) | Queue or scheduled job with batching, checkpoints and resumability |
| Scheduled or event-driven agents | Triggered by events; idempotent handlers keyed by event ID |

Keep agent runs resumable: persist task state and step results outside the process, so a restarted worker continues instead of repeating side effects. Use one isolated sandbox or session per run when an agent executes code or browses.

Give every agent service the same small interface (for example one invoke endpoint and one health endpoint) so it can run locally, in containers or on a managed runtime, chosen at deploy time. Route model calls through one access layer (a gateway or a module) that owns keys, model selection, quotas, retries and logging, instead of calling providers from every component.

## Packaging and environments

- Package as the project already does (often containers). Pin dependency, model and prompt versions; build once, promote the same artifact through environments.
- Configuration (model IDs, limits, feature flags, endpoints) lives in environment-specific config, not code. Secrets come from the secret store, injected at run time, never baked into images, prompts or logs.
- Local development uses fakes or recorded responses for models and tools, so tests run without paid calls or credentials.
- Separate development, staging and production data, indexes and credentials.

## State, cache and storage

Choose stores by need: task and session state (database or key-value with expiry), long-term memory (with provenance and deletion), vector or search index (versioned by embedding model), object storage for files and artifacts, a queue for work. Cache only deterministic or explicitly reusable results, keyed by tenant, permissions, model and prompt version, with expiry. Re-embedding is a migration: build the new index alongside, evaluate, then switch.

## CI/CD

Pipeline per change: lint and unit tests, contract tests for tools and schemas, the critical eval subset with fakes or a budget-capped model, security checks, image build. Before release: the full eval and the release gate in [evaluation](evaluation.md). Prompt, model and index changes go through the same pipeline as code.

## Health, readiness and scaling

- **Liveness:** the process works. **Readiness:** dependencies needed to serve (config, stores, queue, model endpoint reachable or a fallback available) are ready; do not call a paid model on every probe.
- Scale workers on queue depth and age, APIs on concurrency and latency. Respect provider rate limits; scaling past them only adds errors.
- Set timeouts at every hop, shorter than the caller's.

## Rollout and rollback

Release behind a flag or to a canary share, compare quality, errors, latency and cost with the previous version, then widen in steps. Keep the previous model, prompt and index versions deployable; rollback is a configuration switch, tested before launch. Data and memory written by the new version must remain readable after a rollback.

## Observability

Per request or run, with a trace ID across services: model and prompt versions, route, retrieved source IDs, each step and tool call (redacted arguments and results), tokens, latency per step, cost, errors, retries, guardrail decisions, human approvals and final outcome. Use the project's tracing standard (OpenTelemetry where adopted). Mask personal data; sample full payloads only where policy allows.

Meter usage per tenant (requests, tokens, duration, cost) at the entry point, and enforce per-tenant limits on requests and tokens per minute, enabled by default.

Dashboards: request volume, success and escalation rates, invalid-output rate, tool error rate, p50/p95 latency, tokens and cost per task and per tenant, queue depth, fallback usage, quality signals from online evaluation.

## SLOs and alerts

Define a few SLOs users feel: availability of the endpoint, p95 latency, task success rate, and a cost budget per period. Alert on SLO burn, error and fallback spikes, cost anomalies, runaway runs (step or token budgets hit), quota exhaustion and quality drops in sampled evaluation. Every alert links to a runbook step.

## Production readiness review

Before first launch and major changes, review with evidence and severity: quality (release gate passed), performance (latency and cost within budget), reliability (timeouts, retries, fallbacks, resumable runs), security (threat model controls tested), data protection, and operations (dashboards, alerts, runbook, on-call owner, tested rollback, pinned versions, deploy concurrency control). The outcome is ready, ready with listed risks accepted by the owner, or blocked.

## Incidents and runbooks

A runbook covers: how to detect, how to switch to the fallback or degraded mode (disable tools, read-only mode, smaller scope, human handoff), how to roll back model, prompt or index, how to stop runaway runs and revoke credentials, who to contact, and how to verify recovery. Keep a kill switch per agent or tool that stops new runs and effects immediately. After an incident: add the failing case to the eval set and record the fix.

## Controlled degradation

Design modes in advance: answer without the optional tool, serve cached or fixed answers, switch to a fallback model, queue instead of answer, or hand off to a person. Users are told when the system is degraded. Never degrade silently into unsafe behavior (skipping validation, authorization or approvals).

## Optimization

Measure tokens, calls, latency and cost per step first. Then, keeping the critical evals green: trim context, cache stable prefixes and repeated results, route easy steps to smaller models, remove unnecessary calls and agent steps, parallelize independent calls, batch offline work. Track the effect of each change; revert changes that do not pay for themselves.
