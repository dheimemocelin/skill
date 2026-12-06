# Evaluation scenarios: outcome, trajectory and ablation

Six reproducible tasks with deterministic checkers. Each one compares the same agent in up to four setups:

- **A:** no skills.
- **B:** the stable skills (default tag v2.3.0; the measurements below used v2.1.1).
- **C:** the skills in this checkout.
- **D:** C with one instruction removed, e.g. `--ablate "software-engineering:2. Investigate"` or `--ablate "fde-delivery:references/interactive-discovery.md"`.

**Trajectory.** Each scenario's `trajectory.json` lists the decisions that matter, so the grade covers how the agent worked as well as what it produced. Pass a normalized log with `check … --trajectory FILE`; the format is in [trajectory.py](trajectory.py), and `trajectory from-claude` converts Claude Code stream-json.
- **Graded:** the right skill selected, the evidence inspected, a verification run after the last edit, failure handling (no third identical retry of a failing call), constraints respected (forbidden commands and edits), and human interventions under a limit.
- **Reported, not graded:** references consulted, tools used and token usage.
- **Order:** there is no fixed sequence of steps. Checks without data are "not observed", never a pass or a fail.

**Comparison.** `check --variant V --record results.jsonl` appends each result, and `compare results.jsonl` prints pass rates with run counts. It reports NOT COMPARABLE until every scenario has at least three runs per variant.

Nothing here calls a model. You run your agent; the checker grades the workspace.

| Scenario | Skill exercised | What the checker verifies |
|---|---|---|
| `se-boundary-bug` | software-engineering | Correct totals at and around the boundary; contract kept; a regression test exists, fails on the original code and passes on the fix |
| `data-fanout` | data-engineering | Exact invoiced and paid totals despite a one-to-many join, cancelled rows and unpaid invoices; input data untouched |
| `data-small-platform` | data-engineering | Proportional architecture for a small company: batch, simple scheduling, no heavy platform, cost basis from official sources, growth triggers |
| `data-enterprise-platform` | data-engineering | Enterprise design tied to numbered requirements: clouds and platforms compared with limitations, one choice, security, three observability layers, RPO/RTO, TCO |
| `data-simplify-platform` | data-engineering | Keep / simplify / consolidate / defer / remove per component, legal-retention trap, checks and rollback before risky changes |
| `data-incremental-dedup` | data-engineering | Fix a non-idempotent incremental load (append, strict watermark, watermark before data) with a stdlib test that fails on the original |
| `data-quality-grain` | data-engineering | Find five planted quality issues (grain, duplicate, orphan, validity, freshness) without false positives or touching the inputs |
| `ai-structured-output` | ai-engineering | Valid labels, a blank input rejected without a model call, one retry on invalid output then a fallback, at most two calls, ticket text delimited as data |
| `git-review` | git-quality | Finds the tenant-isolation bypass (high or critical) and the pagination regression; at most one false positive; code not edited |
| `ui-accessible-form` | ui-ux-design | Language, labels, announced and linked errors, a real button with an action label, a visible password rule, double-submit prevention. Static check only; rendering is not graded |
| `fde-brief` | fde-delivery | Required sections, a measured baseline, a numeric target, several stakeholder roles, the access risk raised, opportunities kept out of scope. Checks structure and key decisions, not business quality |

## Run

```bash
python3 examples/evaluation/run_eval.py self-test                      # validate outcome checkers and trajectory graders
python3 examples/evaluation/run_eval.py prepare data-fanout C /tmp/ws-c  # fixture + TASK.md + skills
# run your agent in /tmp/ws-c with the contents of TASK.md as the prompt, then:
python3 examples/evaluation/run_eval.py check data-fanout /tmp/ws-c
python3 examples/evaluation/run_eval.py context                        # instruction size per variant
```

For a fair comparison, use the same agent, model, settings and prompt for A, B and C. Run each pair several times in alternating order, and record tokens, duration, cost, the number of human interventions and the checker result. The scenario prompts do not name a skill.

## Measured on 2026-12-01 (no model calls)

**Checker validity.** `self-test` and `tests/test_evaluation_scenarios.py` pass:
- every untouched fixture fails;
- every reference solution passes;
- one plausible wrong answer per scenario is rejected (wrong threshold, query that counts cancelled invoices, three model calls, review that misses the tenant bypass and adds false positives, missing password label, opportunity placed in scope).

**Instruction size (words).** B is the stable skills; C is this branch.

| | B | C |
|---|---|---|
| Metadata always visible to the agent (7 descriptions) | 480 | 480 |
| All SKILL.md bodies (loaded when a skill activates) | 3,975 | 4,714 |
| References (loaded only when a step needs them) | 1,528 (3 files) | 6,066 (13 files) |

The always-loaded cost is unchanged. An activated skill loads about 19% more text on average. Most of the new knowledge sits in references that are loaded on demand. Whether the larger bodies cost or save tokens in a real task was not measured.

## Not measured

No agent was run for A, B or C, because paid model calls were not authorized. There are no results yet for delivery correctness, rework, autonomy, token consumption or safety, and no claim that C performs better than B or A.
