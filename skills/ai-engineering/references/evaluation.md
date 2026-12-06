# Evaluation and release gates

Read when designing evaluations, comparing models or prompts, preparing a release, or monitoring quality in production. Retrieval-specific metrics are in [RAG and knowledge](rag-and-evaluation.md).

## Golden dataset

- Start with 10–30 cases from real or realistic requests; grow it from production failures and user reports.
- Each case: input, context or fixtures, expected outcome or rubric, tags (typical, edge, adversarial, out of scope, per tenant type), criticality, and source.
- Version it in the repo with the code. Keep a held-out slice that is never used to tune prompts.
- Synthetic cases are allowed for coverage; label them and check a sample by hand.
- No real personal data; use synthetic or masked data.

## Kinds of checks

| Check | Use for | Notes |
|---|---|---|
| Deterministic | Schema validity, exact fields, allowed labels, tool chosen and arguments, side effects in fakes, refusals | Preferred. Fast, cheap, stable |
| Semantic | Meaning, completeness, tone, groundedness | Model as judge with a written rubric, calibrated on a human-labelled sample; report agreement |
| Trajectory | Agents | Tools used, order where it matters, arguments, steps, approvals asked, budgets respected, no forbidden effects. Accept several valid paths |
| Adversarial | Security and robustness | Injection in every untrusted channel, cross-tenant requests, malformed input, huge input, tool failures |
| Regression | Every change | Same cases, compared per case with the last released version |

**Behavioral tests** work for prompts too: invariance (an irrelevant change such as a name or typo must not change the outcome), directional (a meaningful change must move it the right way) and minimum functionality (simple cases that must always pass). Report results per slice (input type, language, tenant type, length), not only the average.

**Model as judge:** run deterministic checks first; score one dimension at a time; use pairwise comparison for subjective quality and run it twice with positions swapped; prefer a different model than the one being judged; calibrate on a human-labelled sample (at least a few dozen cases) and report agreement. Until calibrated, judge results inform but do not block a release.

Keep evaluation data out of training and prompt-tuning data, and never generate the test set with the same process that generates training data.

Outputs vary: run each case several times when comparing variants, and report pass rates with the number of runs. Small samples cannot show small differences.

## Offline and online

- **Offline:** before merge and before release, on the golden dataset, in CI when cost allows (critical subset per change, full set before release).
- **Shadow or canary:** run the new version on a small share of real traffic or in parallel without user impact, and compare.
- **Online:** user feedback, task completion, escalation and override rates, sampled human review, guardrail triggers, and drift in input types. Reviewed production traces and incidents become new regression cases. Watch for drift: changes in input types, languages or lengths, falling retrieval scores, and behavior changes after a provider updates a model behind the same name.

## Release gate for production

A release passes only when, on the current version:

- every critical case (safety, authorization, money, irreversible actions) passes;
- overall quality meets the agreed target and does not regress beyond the agreed margin per category;
- adversarial and cross-tenant tests pass;
- p95 latency and cost per task are within budget;
- fallbacks have been exercised;
- observability, alerts and a runbook exist, and a rollback has been tested.

Keep the gate as configuration in the repository (dataset version, thresholds, target version). The gate command exits with distinct codes for pass, threshold failure and runner error, so CI stops on regressions and reports broken runs separately. Each run writes a machine-readable result and a short human-readable report suitable for the pull request, compared with the last released baseline.

Record the gate result with the versions of model, prompts, data and code. A failing critical case blocks the release regardless of the average.

## Reporting

Report numbers with what produced them: dataset version, case count, runs per case, model and prompt versions. List failed case IDs with the reason. Unmeasured values are *unknown*, never zero or assumed.
