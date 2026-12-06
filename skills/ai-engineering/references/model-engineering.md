# Model engineering

Read when choosing, routing, hosting or adapting models, or when quality, cost or latency of model calls must change.

## Select by evidence

1. Write the eval set first (see [evaluation](evaluation.md)).
2. Shortlist candidates from the provider's current documentation: capabilities (tools, structured output, context length, modalities), limits, pricing, data handling and regions. Never pick from memory; names and limits change.
3. Run the same cases on each candidate and record quality per critical case, p50/p95 latency and cost per task.
4. Pick the cheapest model that passes the critical cases. Record the choice and the results in an ADR.
5. Pin the exact model version in configuration, not in code, and re-run the evals before any upgrade.

## Routing

Route only when traffic has clearly different difficulty or cost profiles and the evals show the cheaper path is good enough for its share. Route with deterministic signals first (task type, input size, customer tier); use a classifier model only if those fail. Log the route taken and evaluate each route separately. A cascade (cheap model first, escalate to a stronger one on low confidence or failed validation) needs a measured confidence signal; without one it only adds latency. A router that misroutes hard cases costs more than it saves.

## Local or remote inference

| Choose | When |
|---|---|
| Hosted API | Default: fastest to start, managed scaling, frontier quality |
| Private or regional endpoint | Data residency, contractual or network isolation needs |
| Self-hosted open-weights model | Data cannot leave the environment, very high steady volume, offline or edge use, or a fine-tuned small model meets quality |

Self-hosting adds GPU capacity planning, serving, batching, quantization, upgrades and on-call. Compare the total cost (hardware, operations, people) with API cost at the expected volume before choosing it. Keep one interface in code so a local and a remote model can be swapped and compared on the same evals.

## Structured outputs

Use the provider's constrained decoding or tool/JSON schema when available, keep schemas small and flat, and validate in code. Put free text in explicit fields. Version schemas with the prompt. When a wrong answer is worse than no answer, set a confidence or validation threshold below which the system abstains or escalates. Track the rate of invalid outputs; a rising rate after a model change is a regression.

## Fallbacks and limits

- Set per-call timeout, max output tokens and a retry budget; retry only on retryable errors, with backoff and jitter.
- Define a fallback chain per use case: same model in another region, a different model that passed the evals, a cached or fixed answer, or a clear failure with human handoff. Evaluate fallback models too; an unevaluated fallback is an untested release.
- Respect provider rate limits with client-side throttling and queueing; surface quota exhaustion as an alert, not as silent degradation.
- Circuit-break a failing provider and recover with a probe.

## Prompt and configuration management

Version prompts, model IDs, parameters and schemas together, review them like code, and tie each production request to the version used. Change one variable at a time when comparing.

## Adapting a model

Try in order, moving on only when the evals show the current step is not enough:

1. Better instructions and examples in the prompt.
2. Better context: retrieval, tools or structured inputs (most "the model doesn't know" problems).
3. A stronger or different model.
4. **Fine-tuning**, when the gap is consistent behavior, format, style or a narrow task at lower cost or latency, and you have hundreds to thousands of high-quality, representative, licensed examples. It does not reliably add fresh facts; use retrieval for those.
5. Distillation into a smaller model when a large model already meets quality and volume makes cost dominant.

For fine-tuning, prefer parameter-efficient methods (adapters such as LoRA, or quantized variants when memory is tight) unless the evals show full fine-tuning is needed; adapters are small and several can share one base model. Keep a held-out test set never used in training, version the dataset and its lineage, track experiments (data, base model, hyperparameters, results), compare against the prompted baseline, check regressions on general and safety cases, and plan how the tuned model will be re-trained when the base model is retired. Never train on personal or confidential data without a legal basis and minimization.

## Inference efficiency

Measure first. Levers: shorter prompts, caching of stable prefixes where the provider supports it, response caching for repeated identical requests (with tenant-scoped keys and expiry), batching for offline work, streaming for perceived latency, smaller models for easy steps, fewer calls (merge steps, avoid re-asking), and quantization or optimized serving for self-hosted models (choose the format by the target hardware, and re-run the evals after quantizing). For self-hosted serving, watch time to first token, requests in flight and memory use, and roll out with limited traffic first. Each change must keep the critical-case evals passing.
