# PC-0002: git dependency used but not declared

- **Skill:** software-engineering
- **Version:** v2.3.0
- **Agent:** skill linter (scripts/validate_skills.py)
- **Model:** n/a
- **Environment:** Linux, Python 3.12
- **Date:** 2026-12-01
- **State:** evaluated
- **Expected:** every command-line tool a skill tells the agent to run is declared in its contract.
- **Observed:** `references/debugging.md` recommends `git bisect run <repro>`, but the contract declared no dependencies.
- **Evidence:** first run of the contract linter: "software-engineering: undeclared command-line dependency 'git'".
- **Reproduction:** set Dependencies to `none` in workshop/specs/software-engineering.md and run `python3 scripts/validate_skills.py`.
- **Suggested fix:** declare git as optional (bisect only); the skill text stays unchanged because bisect is conditional.
- **Regression:** tests/test_skill_workshop.py::SkillLinterTest
- **Evaluation:** validator passes with the declaration; the linter test proves an undeclared CLI is rejected.
- **Approved by:**
- **Released in:**

## Notes

Waiting for human approval in the pull request that introduces the contracts.
