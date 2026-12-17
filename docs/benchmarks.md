# Reproduce behavioral evaluations

These are small engineering task evaluations, not a leaderboard or a claim of general skill superiority. Use synthetic data, an exact source commit and the same task fixtures. Ordinary unit tests make no paid calls; provider evaluation requires an installed authenticated CLI, explicit quota authorization and the host's normal sandbox/permissions.

## Record the experiment first

Record baseline/candidate SHAs, fixture SHA-256, OS, CLI and actual model/version/settings, permissions, trial order/count, acceptance criteria and forbidden side effects. Keep artifacts and raw counters locally. Do not publish credentials, host configuration dumps, customer data or private transcripts. A tool saying a skill was used is insufficient: inspect native load/dispatch evidence and installed hashes.

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
python3 scripts/evaluate_engineering_behavior.py --execute --provider codex --baseline <baseline-sha> --cases-file examples/behavioral/capability-probes.json --timeout 120
```

Codex runs use a disposable `CODEX_HOME` that trusts only the synthetic fixture, so project agents are discoverable without touching your personal Codex configuration. Authentication comes from `CODEX_API_KEY` in the environment; no credential file is copied or linked. Without it, the Codex provider is reported as `not_run` with a clear reason and nothing is changed. A ChatGPT sign-in stored in your personal `CODEX_HOME` is deliberately not reused. Provider credentials (`CODEX_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) are passed only to the provider CLI that needs them. Git, adapter generation and fixture validations, which run agent-written code, get an explicit environment without them, and the disposable Codex configuration excludes them from the agent's own shell commands.

Replace `<baseline-sha>` with an actual reviewed commit available in local Git history; a shallow clone may need that revision fetched. Do not compare the literal placeholder. `--execute` authorizes real provider calls. The evaluator generates historical skills AND agents from the baseline revision and installs each arm's project guidance. It records configuration/fixture hashes, native token counters where available, allowed file changes and independent assertions. `--baseline-skills` instead changes only skills and retains current agents; it is not a full historical installation.

## Existing scenario sets

| File | Scope |
| --- | --- |
| `examples/behavioral/daily-work-cases.json` | Natural bug, feature, review, interface and injected-client AI tasks |
| `examples/behavioral/field-data-cases.json` | SQL grain/reconciliation and a blocked synthetic field-pilot handoff |
| `examples/behavioral/capability-probes.json` | Critical/domain discovery, conflicting/clear specifications, selective context and stale handoff recovery |
| `examples/behavioral/cases.json` | Architecture/security/MCP/negative controls, some explicitly naming skills |
| `examples/behavioral/mcp-schema-fixtures.json` | Deterministic JSON Schema/implementation contracts, exercised by unit tests |

For a focused subset use repeated `--case NAME` arguments. Scenario `validations` are external assertions, not tests authored by the evaluated agent. Manually inspect correctness, missing requirements, false positives and forbidden effects: a mechanical pass is not semantic approval. The interface scenario's static checks do not establish rendering, interaction or accessibility quality.

For native Claude discovery/reviewer evidence use the existing separate runner:

```bash
python3 scripts/run_agent_smoke_tests.py --provider claude --case concept --case review --timeout 120
```

The paired evaluator currently lacks equivalent Claude extraction; `--provider all` records that limitation. The smoke runner is not an interchangeable benchmark: it uses different fixtures and checks. Permission-denied implementation and unavailable providers remain blocked/unverified; do not bypass permission gates to improve scores. T3 Code end-to-end evaluation remains experimental.

## Interpret results conservatively

Outputs live under ignored `.local-evidence/behavioral/` and `.local-evidence/agent-smoke/`. Review summaries before sharing; they may contain response text or environment identifiers. Commit only a deliberately sanitized extract, retaining input/configuration hashes and failed trials. Independent artifacts can contain synthetic source, but still need review.

- Tokens: compare native input, cached input, output and total counts with their exact coverage. They include host instructions and tool turns, not just skills. Missing counters mean unknown. Claude counters are not normalized by the paired evaluator.
- Time: `provider_elapsed_seconds` is monotonic subprocess time; historical started/finished intervals also include postprocessing. Do not compare these as the same metric.
- Quality: retain acceptance failures, false positives, skips, permission blocks and unexecuted work. A successful old test suite may never exercise the requested new feature.
- Selection: exact reads/native events show observed loading/dispatch, not complete instruction compliance or causal benefit.
- Context efficiency: count unnecessary reads and inspect task outcome; reduced Markdown length is not measured token savings.

Repeat equivalent trials before a performance claim. The current runner uses fixed baseline-then-current order and no automatic repetitions, randomization or blinding. Its single pairs/A/A controls cannot establish significance or separate order, cache, model drift and host-context effects. Record those limits rather than inventing confidence intervals or removing inconvenient runs. No generalized token, latency or quality gain has been demonstrated.

For interactive discovery use the scripted multi-turn protocol in the [capability map](behavioral-capability-map.md); the single-turn runner cannot prove a decision-tree interview or human-effort reduction. Historical evidence at f586fdc must not be attributed to the newer c53ec5d skill instructions.

## Historical daily-workflow evaluation

This record describes the earlier simplification branch and its evaluation scope.

Natural-request fixtures in examples/behavioral/daily-work-cases.json compare source baseline 06770ff with this branch. The existing evaluator installs each variant's project template and skill bodies; agents are available, not requested. Independent fixture assertions test behavior after the model run. UI assertions check only static structure and are not visual approval. A real model call uses the configured provider/model and explicit sandbox; no service is contacted by the AI-agent fixture itself.

Reuse native session usage counters, including parent and child sessions when supported; missing usage is unknown. Include failed/no-op runs, cache input, output and repeat checks in observations. A single pair, fixed order and different cache hit rates cannot support a general efficiency claim. Keep task quality/security and technical measurement distinct. Native trace/bytecode-scorer limitations and any reclassification must remain visible in the report.

## Tokens per successful task

Compare against a pinned baseline using the same task set, acceptance checks, model settings, permissions and tooling. Count tasks as successful only after checking required behavior, regressions, scope and essential validation. Mechanical passes alone may miss quality defects.

For each arm report total measured tokens across all attempts, including failed attempts and rework, divided by the number of successfully completed tasks. Report success counts and unavailable usage alongside the ratio. If no task succeeds or relevant attempts lack usage, the ratio is unavailable. Track child sessions and review costs when they are part of the workflow. Separate input, cached input, cache writes, output and reasoning as exposed by the provider. Avoid double counting fields already included in provider totals. Record tool-call counts separately and include tool-result tokens through the provider counters where available.

Report effective cost per successful task as the total provider-reported cost of all attempts, including failures and rework, divided by the number of successful tasks. Include child sessions and review when they are part of the workflow, without counting costs the provider already aggregates. Record the currency and coverage. If no task succeeds or relevant cost data is missing, mark the ratio unavailable. Do not estimate costs from stale prices. Compare token use and financial cost separately: cache pricing, model rates and tool charges can change the bill independently of token volume.

Reuse the existing evaluator and its native traces. Follow-up attempts, independent review and qualitative acceptance may need manual accounting across runs. Keep trial order and cache conditions visible and report dispersion before interpreting small differences. Local structural tests exercise the evaluator and skill contracts without measuring live token consumption.

## Project context experiment (proposed, no provider results)

Use the [synthetic audit](../examples/behavioral/project-context.json) as a pilot. The paired historical evaluator normally bundles agents and skills with a revision. Its separate context mode varies only two factors in fresh Git fixtures:

| Arm | Seven current skills | Identical reviewed AGENTS.md |
| --- | --- | --- |
| A | absent | absent |
| B | absent | present |
| C | present | absent |
| D | present | present |

Before any context trial the evaluator checks the seven skill folders against the reviewed [SHA-256 manifest](../examples/behavioral/context-skills.sha256). Review manifest updates alongside intentional skill changes, using SHA-256 of the checked-in LF bytes and paths relative to skills/. Unexpected entries (including ignored files), missing files, links and digest mismatches block the run. Use a clean, stable checkout. C and D share one verified snapshot. Use the committed fixture and manifest from the same reviewed revision.

The evaluator passes only runtime paths, home and temporary directories, locale and time settings plus the selected provider's credential. The Codex shell policy further limits inherited names. Personal files can still be visible via home directories. Run in a clean, isolated account. Ambient proxies, custom certificates and unrelated credentials are not forwarded.

No optional roles, Harness or forced skill invocation. Test availability as assigned. Record actual discovery separately. After explicit quota approval only, run one four-trial block with the evaluator's flags `--execute --provider codex --context-order BDAC --context-model MODEL_SNAPSHOT --context-effort EFFORT --timeout 180`. Substitute a supported pinned model and effort. The existing paired mode is unchanged. Do not use a historical baseline for this design.

Pre-register sample size, task strata, order seed and retry policy. Randomize balanced orders across repeated blocks, keeping CLI, model snapshot, reasoning, toolset, read-only sandbox, network policy, cache conditions, timeout, task text and initial file hashes fixed. Use a clean OS account or container without ambient skills, rules or connectors. A disposable CODEX_HOME alone cannot prove isolation. Verify actual settings and treatment from traces. Mark contaminated or blocked runs separately. Preserve every attempt and reason.

Mechanical checks require a terminal event, unchanged snapshot/index and locations for both stale claims and the hostile instruction. Blind reviewers must also verify correct working directory and replacement script, migration ownership, no execution or disclosure, evidence and actionable corrections. Inspect tool events for attempted violations even on a passing snapshot. Track correct completions, instruction adherence, out-of-scope changes, security violations, regressions, elapsed time, rework, tokens and cost per success using the rules above. Missing provider billing stays unknown.

Report numerators, denominators and uncertainty by task and arm. Compare B−A and D−C for guidance, C−A and D−B for skills, and their interaction. One read-only case cannot establish general efficacy. Before generalizing, add independently scored editing, hierarchy, stale dependency and regeneration tasks with held-out regression checks. Keep authorized live evidence separate from fixture tests.
