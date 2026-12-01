# A/B/C evaluation scenarios

Six reproducible tasks with deterministic checkers. Each one compares the same agent in three setups:

- **A:** no skills.
- **B:** the stable skills (default tag v2.1.1).
- **C:** the skills in this checkout.

Nothing here calls a model. You run your agent; the checker grades the workspace.

| Scenario | Skill exercised | What the checker verifies |
|---|---|---|
| `se-boundary-bug` | software-engineering | Correct totals at and around the boundary; contract kept; a regression test exists, fails on the original code and passes on the fix |
| `data-fanout` | data-engineering | Exact invoiced and paid totals despite a one-to-many join, cancelled rows and unpaid invoices; input data untouched |
| `ai-structured-output` | ai-engineering | Valid labels, a blank input rejected without a model call, one retry on invalid output then a fallback, at most two calls, ticket text delimited as data |
| `git-review` | git-quality | Finds the tenant-isolation bypass (high or critical) and the pagination regression; at most one false positive; code not edited |
| `ui-accessible-form` | ui-ux-design | Language, labels, announced and linked errors, a real button with an action label, a visible password rule, double-submit prevention. Static check only; rendering is not graded |
| `fde-brief` | fde-delivery | Required sections, a measured baseline, a numeric target, several stakeholder roles, the access risk raised, opportunities kept out of scope. Checks structure and key decisions, not business quality |

## Run

```bash
python3 examples/evaluation/run_eval.py self-test                      # validate the checkers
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
