# Skill Workshop

How Engineering OS skills are maintained: on evidence from real use, with a person approving every change. Everything here is local files and standard-library Python. Nothing is installed with the skills, nothing is sent anywhere, and no tool edits or publishes a skill on its own.

| Piece | Where | What it does |
|---|---|---|
| Contracts | [specs/](specs) | One maintenance contract per skill: goal, responsibility, inputs, deliverables, must / must not, failure handling, success and evaluation criteria, dependencies. `anchor:` and `forbid:` marks make parts of it machine-checkable. Not installed, so it adds no context at run time. |
| Linter | `scripts/validate_skills.py` | **Errors** (deterministic, fail CI): invalid metadata, broken references, incomplete contracts, contract drift (an anchored behavior disappeared from the skill), text matching a `forbid:` rule, the same action marked both "always" and "never", missing failure handling in the contract, and undeclared files or command-line tools. **Hints** (semantic, never fail): long SKILL.md, no failure guidance, unbounded "try again". |
| Papercuts | [papercuts/](papercuts) + `scripts/skill_workshop.py` | Structured reports of a skill misleading or failing an agent: skill, version, environment, expected vs observed, sanitized evidence, reproduction, suggested fix, regression link. The tool rejects likely secrets and personal data. |
| Rubrics | [rubrics.md](rubrics.md) | Human scoring for what code cannot judge, and the conditions for using a model as judge. |
| Evaluations | [examples/evaluation](../examples/evaluation) | Outcome checkers plus trajectory grading, and ablation variants. |
| History | [history.md](history.md) | Improvements that were approved and released. |

## Improvement flow

```
observed → reproduced → fixed → evaluated → approved → released
```

`skill_workshop.py check` enforces the gates. A papercut cannot be:
- **reproduced** without a reproduction;
- **fixed** without a regression link that resolves to an existing test or evaluation scenario;
- **evaluated** without evaluation results;
- **approved** without a named person or role (an agent is rejected);
- **released** without a CHANGELOG release and an entry in `history.md`.

Skill changes still go through a normal pull request, CI and human review.

## Examples

**1. An agent hit a problem in real use.** For example, git-quality told it to run `git log` in a repository with no commits:

```bash
python3 scripts/skill_workshop.py new --skill git-quality --agent "Codex" --model "<model>" \
  --title "git log fails on an empty repository"
# fill Expected, Observed and Evidence (short sanitized excerpt), then:
python3 scripts/skill_workshop.py check
```

**2. Reproduce and fix.** Add a failing test or evaluation scenario first. Set `State: fixed` and point `Regression:` at it, for example `tests/test_skill_references.py::SomeTest` or `scenario:git-review`. Then change the skill in a pull request. `check` refuses a regression link that does not exist.

**3. Evaluate with comparable runs.** Use the same agent, model and prompt for every variant:

```bash
python3 examples/evaluation/run_eval.py prepare git-review B /tmp/ws-b       # stable release
python3 examples/evaluation/run_eval.py prepare git-review C /tmp/ws-c       # candidate
python3 examples/evaluation/run_eval.py prepare git-review D /tmp/ws-d --ablate "git-quality:0. Look before acting"
# run the agent in each workspace, saving its log; for Claude Code: claude -p "$(cat TASK.md)" --output-format stream-json --verbose > log.jsonl
python3 examples/evaluation/run_eval.py trajectory from-claude /tmp/ws-c/log.jsonl /tmp/c.traj.jsonl
python3 examples/evaluation/run_eval.py check git-review /tmp/ws-c --trajectory /tmp/c.traj.jsonl --variant C --record results.jsonl
python3 examples/evaluation/run_eval.py compare results.jsonl   # says NOT COMPARABLE until each cell has 3+ runs
```

**4. Approve and release.** A maintainer reviews the pull request and sets `Approved by:`. On release, set `Released in:` and add a row to `history.md`. [PC-0001](papercuts/PC-0001-ai-engineering-skipped-by-the-installer.md) is a real, fully released example. [PC-0002](papercuts/PC-0002-git-dependency-used-but-not-declared.md), which the linter found, is waiting for approval.

**5. Users of the installed skills.** Users do not need this repository to report a problem. The optional section in [templates/AGENTS.md](../templates/AGENTS.md) lets their agent write the same fields to `.engineering-os/papercuts/` in their own project. They can then share the file in an issue if they choose.

## Principles

- **Code mode only for deterministic work.** Scripts exist for parsing, validation, grading and file layout. Judgment stays with the agent and the rubrics. Checklists in skills remain guidance, not gates.
- **No claim without comparable runs.** Ablation and A/B/C/D results are reported with run counts. `compare` refuses to call a difference evidence below three runs per scenario and variant.
- **Remove before adding.** When an ablation shows an instruction makes no difference, prefer deleting it over adding more text.
- **Local and optional.** No telemetry, no server, no database.

The approach is adapted, not copied, from [How Uber Evals 1 Million Agent Skill Invocations a Month](https://www.uber.com/be/en/blog/optimizing-ubers-agent-skills/) (Uber Engineering, 2026): spec-first skills, a linter, papercut reports, trajectory evaluations and ablation, scaled down to files in one repository.
