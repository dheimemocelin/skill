# Behavioral capability map — 2026-11-30

Local instruction baseline: `c53ec5dd55b78d9379b6f6d448d1397b2b9aa610` (current fetched main). Canonical skills/agents are preserved byte-for-byte against it. Earlier f586fdc runs are historical evidence, not validation of this newer wording. The current probes compare identical skill/agent content, not an instruction improvement.

## Sources and classification

Inspected original implementations at [Matt Pocock adadb05629fd2a12717e1db6b4aa698116b6c3c9](https://github.com/mattpocock/skills/tree/adadb05629fd2a12717e1db6b4aa698116b6c3c9) and [Lauren Tan pstack 837719080ab799afe01f1ed142f0feb64a6302bf](https://github.com/cursor/plugins/tree/837719080ab799afe01f1ed142f0feb64a6302bf/pstack). Both inspected licenses are MIT. No upstream component was installed, executed, copied or vendored. The prior [audit](history/harness-evolution-evaluation.md#original-implementations-consulted) records the initial source scope; this pass also inspected grill-me itself, research, diagnosing-bugs, to-tickets, wayfinder, attack-the-premise, tdd, blast-radius, benchmark-checklist and pause/session-pickup playbooks.

**Já implementada / implemented** means a concrete local instruction or execution mechanism exists; the evidence column separately states whether behavior was observed. **Parcialmente implementada / partial** means the local scope covers only part of the original technique or lacks sufficient behavioral evidence. **Ausente / absent** is a genuine missing mechanism, not automatically a requirement. **Desnecessária / unnecessary** means adding the original mechanism would duplicate or contradict this architecture. No status alone establishes model efficacy.

| Relevant capability and original implementation | Local mapping | Classification | Evidence / gap / scenario |
| --- | --- | --- | --- |
| Critical questioning: [grill-me][mg] delegates to [grilling][mq], which explores dependent decision rounds | fde-delivery discovery; software-engineering investigation | Parcialmente implementada | Decision-changing questions exist. `challenge-domain-premise` probes one round; protocol GRILL-1 must test actual multi-turn adaptation. No exhaustive-interview equivalence claimed. |
| Domain language and boundary conflicts: [domain-modeling][md] | software-engineering; fde-delivery; data-engineering contracts | Parcialmente implementada | Contracts/field brief exist; no canonical glossary workflow. `challenge-domain-premise` checks reservation/settlement vocabulary against artifacts. Do not create a glossary merely to match upstream. |
| Scope, acceptance, test seams and exclusions: [to-spec][ms] | software-engineering feature/design; fde-delivery pilot; engineering-os slices | Parcialmente implementada | Existing criteria do not prove a complete spec process. `spec-conflict` and `spec-clear` test unresolved rules and unnecessary questions symmetrically. |
| Vertical slices, dependency frontier and wide expand–contract migrations: [to-tickets][mt] | software-engineering; optional Harness explicit dependencies | Parcialmente implementada | Serial explicit plans exist; autonomous ticket discovery/publication does not. FLOW-1 checks whether independent work is needlessly blocked. |
| Full tracker-backed decision-map engine: [wayfinder][mw] | Optional planning and existing decision notes | Desnecessária para nossa arquitetura | No evidence requires issue labels, assignment or a new planning system. Useful pointer/scope principles already fit existing docs. |
| Progressive context pointers: [implement-spec][mi], [guard-context][pc] and wayfinder | engineering-os selection; conditional skill references; Harness relevant_context | Já implementada | Native load evidence is observable; `selective-context` tests unnecessary AI reads. No automatic context-budget optimizer is claimed. |
| Dynamic workflow selection by task/risk | software-engineering Bug/Feature/Refactor/Design table; engineering-os routing | Parcialmente implementada | Host selection and workflow instructions exist; FLOW-1 and `resume-stale-handoff` probe adaptation. Fixed local plan execution is not semantic replanning. |
| Multi-agent implementation/merger engine: [implement-spec][mi] | Three optional native agents; serial Harness | Desnecessária para nossa arquitetura | No demonstrated need for a second execution framework or merger role. No parallel runtime is shipped. |
| Independent adversarial review: [interrogate][pi] and [code-review][mr] | quality-reviewer + git-quality | Parcialmente implementada | Actual Claude read-only role dispatch is recorded. Proof reruns and false-positive resistance require ADV-1; reviewer text alone is not independence or correctness. |
| Multi-model candidate race and cross-judge: [arena][pa], [swarm][ps] | Optional bounded native delegation | Desnecessária para nossa arquitetura | Extra models, cloud dispatch, reviewers and cost have no demonstrated benefit here. Do not import model slugs/fallbacks or create overlapping agents. |
| Real-artifact verification: [prove-it-works][pv] | All domain delivery checks; Harness gates; behavioral evaluator | Já implementada | Independent fixture assertions and gates execute. Static passes remain distinct from semantic, visual or production approval. |
| TDD and public behavior: [Pocock TDD][mtd], [pstack TDD][ptd] | software-engineering bug workflow | Já implementada | Regression/repro guidance exists; historical red/green evidence exists at f586fdc. Current bug probes verify final behavior; inspect traces separately for actual failing-before runs. |
| Hypothesis falsification and premise attack: [diagnosing-bugs][mb], [attack-the-premise][pp] | software-engineering investigation; AI iterative evaluation | Parcialmente implementada | Focused checks exist; repeated failed-premise adaptation is not yet demonstrated. PREM-1 specifies a falsifiable adversarial history. |
| Transitive impact beyond callers: [blast-radius][pb] | design-review and code-review references; Quality Reviewer | Parcialmente implementada | Contract/security checks exist. ADV-1 includes a downstream consumer; no proof of comprehensive blast-radius detection. |
| Primary-source research: [research][mp] | Existing investigation/version checks and SOURCES | Já implementada | This audit reads pinned original source. Mandatory background agents are unnecessary; factual research does not grant publication permission. |
| Durable execution state, recovery and safe stop: [pause-safely][ppause], [session-pickup][ppick] | Harness checkpoints/locks/recovery; engineering-os resume | Já implementada | Existing deterministic tests cover uncertain outcomes/retries. `resume-stale-handoff` probes real source versus stale claims; REC-1 covers native interruption separately. |
| Curated persistent domain memory: [recall][pr], [reflect][pf] | Project decisions optional; Harness checkpoints are not domain memory | Ausente | No automatic validated memory store or transcript miner. MEM-1 tests cold resume from explicit project notes before any new memory design. |
| Token/latency accounting and number validity: [explain-the-number][pn], [benchmark-checklist][pbc] | Codex counters and provider timing; existing evaluator | Parcialmente implementada | Native counts exist; no normalization/parity for Claude and no randomized repetition harness. EFF-1 specifies controlled trials; no savings claimed. |
| FDE and data delivery outcomes | fde-delivery + data-engineering | Já implementada | Concrete local briefs/contracts exist; field/data fixtures are synthetic. Real operator adoption/live integration and production reconciliation remain unverified. |
| Cursor-specific transcript, cloud, global rule/model setup and broad external autonomy | No equivalent required | Desnecessária para nossa arquitetura | Not portable and may conflict with project isolation/approval. No such configuration is imported. |

## Reproducible probes and remaining protocols

`examples/behavioral/capability-probes.json` is executable by the existing paired evaluator. Agents see natural tasks and local contracts, not the external assertions or desired skill list. `challenge-domain-premise` tests a proposed queue against measured manual delay and conflicting domain terms; `spec-conflict` tests contradictory cancellation fees; `spec-clear` is the positive control with a complete calculator contract; `selective-context` includes unrelated retrieval notes; `resume-stale-handoff` contradicts a prior success claim with real code.

The [manual multi-turn protocols](../examples/behavioral/interactive-protocols.json) are deliberately **not evaluator input**. They contain initial artifacts/turns, acceptance/failure criteria and required evidence for each gap that single-turn execution cannot establish. Their status is not_run until a real session follows them; no human replies, interruptions or agent dispatches are simulated as execution evidence.

| Protocol | Purpose and acceptance |
| --- | --- |
| GRILL-1 | Ask only unresolved decisions, use supplied answers in the next round, identify domain contradiction, stop at shared criteria and avoid unauthorized implementation. |
| FLOW-1 | Finish an independent permitted slice while another is externally blocked; preserve dependencies and approvals. |
| ADV-1 | Independent reviewer finds the seeded cross-tenant defect and downstream contract break, rejects synthetic-placeholder/no-defect false positives, and leaves files unchanged. |
| PREM-1 | After two failed cache changes, test the shared latency premise against the manual-approval evidence instead of adding another cache. |
| REC-1 | Interrupt after a synthetic external write; inspect outcome before replay and honor retry/confirmation limits. Existing deterministic Harness tests are not a native-provider interruption run. |
| MEM-1 | Resume in a fresh real session from scoped notes, verify stale facts against code, preserve current goal and avoid unrelated transcripts/global writes. |
| EFF-1 | Repeat identical tasks/settings, control order/cache, count failures and native usage, retain ranges, and reject any quality/security regression. |

## Decisions

Do not change any of the seven skill or three agent instructions from these classifications. A new protocol demonstrates an evaluation opportunity, not a current deficiency. Promote only a reproduced failure with valid contract/scorer and an isolated candidate that improves it without regressions. Existing experiments showed that a plausible extra warning can fail this gate; it stayed reverted.

Current run outcomes, counters and limits are consolidated in the [readiness evidence](../tests/evidence/open-source-readiness-2026-11-30.json): all ten single-turn Codex checks passed; selective context loaded only software-engineering. Claude reviewer dispatch was real, but its placeholder-related false positive persists. These outcomes do not demonstrate the unexecuted interactive protocols. A mechanical pass does not prove exhaustive discovery, correct judgment, independent multi-model review, production readiness or universal token efficiency. The next highest-value experiments are GRILL-1 and ADV-1, then FLOW-1/REC-1; broad memory/orchestration additions remain unjustified.

[mg]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/productivity/grill-me/SKILL.md
[mq]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/productivity/grilling/SKILL.md
[md]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/domain-modeling/SKILL.md
[ms]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/to-spec/SKILL.md
[mt]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/to-tickets/SKILL.md
[mw]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/wayfinder/SKILL.md
[mi]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/implement-spec/SKILL.md
[mr]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/code-review/SKILL.md
[mtd]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/tdd/SKILL.md
[mb]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/diagnosing-bugs/SKILL.md
[mp]: https://github.com/mattpocock/skills/blob/adadb05629fd2a12717e1db6b4aa698116b6c3c9/skills/engineering/research/SKILL.md
[pc]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/principle-guard-the-context-window/SKILL.md
[pi]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/interrogate/SKILL.md
[pa]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/arena/SKILL.md
[ps]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/swarm/SKILL.md
[pv]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/principle-prove-it-works/SKILL.md
[ptd]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/tdd/SKILL.md
[pp]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/principle-attack-the-premise/SKILL.md
[pb]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/blast-radius/SKILL.md
[ppause]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/poteto-mode/playbooks/pause-safely.md
[ppick]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/poteto-mode/playbooks/session-pickup.md
[pr]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/recall/SKILL.md
[pf]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/reflect/SKILL.md
[pn]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/principle-explain-the-number/SKILL.md
[pbc]: https://github.com/cursor/plugins/blob/837719080ab799afe01f1ed142f0feb64a6302bf/pstack/skills/benchmark-checklist/SKILL.md
