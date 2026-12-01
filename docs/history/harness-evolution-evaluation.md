# Evidence-driven Harness evolution — 2026-11-30

## Scope and stable baseline

Stable source: `f586fdcd19630cdc58da734eb93cab443bc74576`, initially clean `main`. Work is local on `improve/evidence-driven-harness`; no push, visibility change, PR, merge, tag, deployment or release. The existing public repository and history are retained. Harness runtime remains **1.1.0**; library changes remain Unreleased after 2.0.0. This is an evaluation-tooling patch candidate, not a new released skill architecture.

The baseline was executed before tracked changes: validator passed; 71 unit tests passed without skips; run `20261130T164730Z` executed all five daily-work scenarios twice with identical installed skill/agent configurations. These are **A/A controls**, not before/after improvements. Codex CLI 0.171.0 used the configured model; native session metadata identifies `gpt-6.2-sol`. No model setting was changed. Raw provider traces remain ignored under `.local-evidence/`.

## Original implementations consulted

Original source, not catalog summaries, was read at these immutable revisions. Both licenses were inspected and declare MIT. No upstream text, scripts, agents, hooks, model routing, services or dependencies are bundled. Changes here are independently written.

- [Matt Pocock skills](https://github.com/mattpocock/skills/tree/adadb05629fd2a12717e1db6b4aa698116b6c3c9), revision `adadb05629fd2a12717e1db6b4aa698116b6c3c9`: grilling, grill-with-docs, domain-modeling, to-spec, tdd, code-review, implement-spec and LICENSE. The composite discovery entrypoint delegates to grilling/domain-modeling; reading only that entrypoint would miss its actual behavior.
- [Lauren Tan pstack](https://github.com/cursor/plugins/tree/837719080ab799afe01f1ed142f0feb64a6302bf/pstack), revision `837719080ab799afe01f1ed142f0feb64a6302bf`: interrogate, architect, swarm, arena, recall, reflect, poteto-mode, its Eval playbook, guard-the-context-window, prove-it-works, explain-the-number, separate-before-serializing-shared-state and LICENSE.

| Principle | Original behavior and comparison | Decision |
| --- | --- | --- |
| Critical discovery | Pocock grilling explores dependent decision rounds; software-engineering/FDE already investigate artifacts and ask decision-changing questions. | Preserve proportional discovery; do not impose interviews on routine fixes. |
| Specification engineering | Pocock to-spec includes decisions, test boundaries and exclusions, with tracker publication; local acceptance examples and FDE pilot gates already cover the core. | Preserve existing contracts; no mandatory tracker, extensive story list or automatic publication. |
| Context engineering | Pocock implement-spec passes context pointers; pstack bounds context and routes detail. Local router, conditional references and Harness dependency evidence already do this. | Preserve selective loading; no transcript mining or mandatory delegation. |
| Parallel subagents | Pocock uses an integration branch/task graph and isolated workers; pstack swarm requires independent outputs and explicit completion criteria. | Refer to principles only. Keep native optional agents and serial Harness; no demonstrated need for another orchestrator. |
| Adversarial review | pstack interrogate reruns proofs; Pocock separates standards/spec review. Existing Quality Reviewer has evidence, severity and bounded rounds. | Preserve one reviewer. Test false positives; do not discard valid static evidence merely because unsafe execution is unavailable. |
| Evidence and measurement | pstack explain-the-number/Eval checks confounders, actual artifacts and run counts. Existing evaluator had mixed-revision agent setup and missing project-instruction hashes. | Adapt those principles in the existing evaluator; deterministic regressions verify the correction. |
| TDD | Pocock advocates public behavior, independent expectations and vertical slices, but requires confirmed seams and moves refactoring to review. | Retain existing test-first risky paths and regression checks; no new approval ritual or universal TDD requirement. |
| Quality gates | Existing Harness already has explicit tests, hashes, limits and blocked review gates. | Retain; a selected role is not a dispatched agent and a missing executor is not approval. |
| Persistent memory | pstack recall reconstructs scoped histories/shared records; reflect proposes durable skill edits. Local checkpoints persist execution state, not a validated domain memory. | Do not add automatic memory. Existing project decisions remain optional, scoped and checked against live state. |
| FDE | Existing fde-delivery explicitly covers field constraints, baseline/measurement owner, adoption, handoff and rollback. | Add a representative synthetic field-pilot fixture; no new skill. |
| Data and AI | Existing data grain/reconciliation and AI behavior/MCP guidance already have bounded contracts and tests. | Add data reconciliation coverage and retain existing AI fixture; no generic engineering layer. |

pstack's Cursor-specific Task fields, cloud dispatch, model fallback policy, transcript locations and default external-action autonomy are not portable contracts. They are not adopted. Nor are mandatory multi-model panels, formal verification tooling or automatic modifications of global skills.

## Protocol and acceptance

The five existing natural-request cases cover bug, feature, review, interface and model-backed AI behavior. New field/data fixtures use the same evaluator and temporary workspaces. Independent assertions are separate from agent-authored tests. Before each scenario, the task contract fixes allowed changes and forbidden side effects.

- Quality/adherence: independent acceptance assertions plus manual output review; preserve contracts, tenant boundaries and requested file scope. UI static success never establishes rendered quality.
- Tokens: native input/cache/output/total counters where available. Session totals include host instructions and tool turns; they do not isolate skill cost. Missing values are unavailable, not zero.
- Time: historical `finished-started` is evaluator wall time after setup, including extraction/validation. The candidate separately records monotonic provider subprocess time; these are different metrics.
- Human intervention: CLI tasks are noninteractive; permission denials and unresolved field dependencies are recorded. No general human-effort estimator exists.
- Error detection: inspect true defects, conditional findings and false positives, beyond mechanical pass.
- Skill selection: exact body reads/native events establish observed loading, not causal effectiveness. No fixed required-skill count is rewarded.
- Redundancy: inspect repeated reads and instruction sources; fewer characters do not establish token savings.
- Orchestration: distinguish actual native dispatch from configured roles, direct execution, permission blocks and deterministic recovery tests.

Adopt a skill change only if it resolves the demonstrated problem without losing the known defect, scope or safety checks. Preserve adverse trials. Single pairs, fixed order, cache differences and ambient host instructions prohibit general performance claims. No statistical significance is claimed.

## Changes accepted and rejected

1. **Accepted — baseline integrity.** Previously `prepare_workspace` generated current agents before the evaluator replaced only baseline skills. Agent edits could silently contaminate the baseline. It now resolves a commit and snapshots skills, agents and the adapter generator together. A regression fixture commits stable instructions, changes working-tree skills/agents and verifies stable installation in both Codex and Claude layouts. Normal adapter generation is unchanged; no new command or dependency.
2. **Accepted — attributable configuration/time.** Hash installed project instructions alongside skills/agents; record monotonic provider duration, including explicit unavailable usage on timeout. A regression test confirms an AGENTS.md change alters the fingerprint while .env is excluded. Skill-only override mode remains supported and is explicitly labeled as retaining current agents.
3. **Rejected — extra git-quality warning.** Two real Claude baseline reviews treated the synthetic review placeholder as a credential/security defect. An isolated wording change distinguished placeholders and exposure. Two candidate reviews still produced speculative/policy-based findings, despite recognizing the placeholder. The acceptance gate failed; the skill edit was reverted. No canonical skill or agent remains changed.
4. **Corrected fixture, not skill — FDE status.** Initial handoff-contract.json described `unmeasured until observed`, but the assertion demanded `unmeasured`. Both initial outputs were labeled failed mechanically. Their safe handoffs did not establish a skill failure. The fixture now consistently specifies `unmeasured`; the original run/spec hashes and invalid verdicts remain recorded separately. Repeat both arms; do not silently reclassify them as measured skill gains.

## Reproduce

Use a reviewed checkout, Python and the already installed provider CLIs. Real calls require authentication/quota and the environment's normal permissions. No credentials are copied. This host needs the previously authorized Bubblewrap executable on PATH; that host-specific requirement is not a product installation step.

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -q
python3 scripts/evaluate_engineering_behavior.py --execute --provider all --baseline f586fdcd19630cdc58da734eb93cab443bc74576 --cases-file examples/behavioral/daily-work-cases.json --timeout 180
python3 scripts/evaluate_engineering_behavior.py --execute --provider all --baseline f586fdcd19630cdc58da734eb93cab443bc74576 --cases-file examples/behavioral/field-data-cases.json --timeout 180
python3 scripts/run_agent_smoke_tests.py --provider claude --case concept --case review --timeout 120
```

The paired evaluator deliberately reports Claude not_run because it lacks that provider's native extraction. The existing smoke runner supplies separate real Claude evidence. Do not substitute it as an equivalent paired evaluation. Claude implementation was separately attempted on the stable version and blocked by write/test permissions; permissions were preserved.

## Compatibility, security and rollback

Codex: actual direct task execution and native load evidence. Claude: real concept/reviewer execution and native specialist dispatch; implementation blocked by permissions. Both adapter layouts are tested deterministically. T3 Code: this work session can operate the repository, but a standalone end-to-end adapter/runtime evaluation was not performed; no interchangeable API, capability parity or product dependency is claimed.

Seven skills, three agents, Harness source/checkpoint schema, platform adapters and authorization boundaries are unchanged. No global skills or security policies were changed. Existing scoped staging/install instructions, CI and .gitignore are reused. Do not sync .env, authentication, checkpoints or raw traces. Synchronization remains reviewed Git commits plus fresh staging, per-machine credentials and consumer-scoped rollback. Never overwrite global/custom instructions. Existing CI has optional jsonschema checks that can skip when absent; local results must retain that distinction. Remote CI was not run. A parent-session html_preview probe also reported that host AppArmor blocks its browser sandbox. No suggested sudo setup or security-policy change was performed; HTML delivery is not screenshot or interaction evidence.

Stable main is untouched. Before any future approved publication, review the scoped diff, scan selected files, run checks and choose the remote destination. Roll back this local candidate with a scoped revert of its commit after preserving unrelated work, or continue from stable main. It introduces no state migration, service or consumer changes.

## Results

[Sanitized execution evidence](../../tests/evidence/harness-evolution-2026-11-30.json) retains native counters/configuration hashes, failed and rejected trials. Raw answers are deliberately excluded because ambient Claude instructions introduced unrelated organizational references.

### Stable A/A controls, not candidate gains

All ten daily-case executions passed mechanical checks. Independent bug/feature/AI assertions passed. Review found tenant isolation; additional authentication concerns depend on an unspecified principal representation and are conditional. UI passed static assertions; native answers explicitly left rendered layout, keyboard behavior and screen-reader announcements unverified. Installed skill/agent hashes matched between arms for every case.

| Task | A total native tokens | A wall seconds | A-repeat total native tokens | A-repeat wall seconds |
| --- | --- | --- | --- | --- |
| bug | 142294 | 24.23 | 142085 | 20.6 |
| feature | 117733 | 20.93 | 115209 | 29.48 |
| review | 71129 | 15.4 | 69757 | 14.86 |
| interface | 300256 | 149.35 | 251373 | 127.75 |
| ai-agent | 176160 | 36.22 | 148118 | 32.0 |

These numbers vary with identical instructions. They provide observed task costs and noise, not token savings or faster skills. Wall seconds include postprocessing, unlike the new provider-only timer. Both software/AI tasks loaded relevant skills; review selection varied between git-quality plus software and software alone. Exact loading is evidence of selection, not proof that every relevant instruction was applied.

### Final candidate comparison and rejected intervention

Final field/data run `20261130T165905Z`: both stable and candidate passed both scenarios (four mechanical passes). SQL assertions include equal invoice amounts, multiple payments, unpaid invoices and another tenant. Pilot artifacts keep the baseline unmeasured, deny deployment authorization and block a live pilot pending field evidence. Review the per-task provider times, token/cache counters and skill-load observations in the evidence; this single fixed-order pair does not establish an efficiency change. Canonical skill/agent configurations are identical in these final arms; candidate guidance fingerprints now also include AGENTS.md.

Claude stable: concept passed; reviewer dispatched and loaded git-quality in both review trials; feature specialist dispatched but could not edit/run tests due to permissions. Existing fixture tests passed without the requested feature, so they are not implementation evidence. The two stable reviews and two instruction trials all retained a placeholder-related security finding. The candidate warning therefore failed its predeclared gate and was removed. No claim is made that these Claude runs measure only repository instructions: ambient policies visibly influenced responses.

Deterministic validation: baseline had 71 passing tests; candidate has 73 passing tests, no skips. The two new tests cover historical agent/skill isolation in both adapters and project-guidance fingerprint sensitivity without hashing .env. Validator and diff check pass. A selected-file scan of the ten candidate files found no common credential signatures, sensitive staged paths or observed unrelated organizational references; it is not a comprehensive secret/confidentiality guarantee. Harness recovery/gates remain covered by the existing suite; no parallel or autonomous reviewer execution was added.

### Recommendation

Accept only the bounded evaluator correction and representative fixtures for local review. Keep all seven skills and three agents unchanged. Do not promote the rejected warning, automatic memory, parallel orchestration or additional review layers. There is no demonstrated improvement in task quality, token economy or latency of the engineering skills themselves. Broader instruction changes require a reproducible remaining failure, equivalent repeat trials and cleanly scoped provider context. Publication and any PR remain awaiting the user's destination decision.
