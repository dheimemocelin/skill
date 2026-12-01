# PC-0002: git dependency used but not declared

- **Skill:** software-engineering
- **Version:** v2.3.0
- **Agent:** skill linter (scripts/validate_skills.py)
- **Model:** n/a
- **Environment:** Linux, Python 3.12
- **Date:** 2026-12-01
- **State:** released
- **Expected:** every command-line tool a skill tells the agent to run is declared in its contract.
- **Observed:** `references/debugging.md` recommends `git bisect run <repro>`, but the contract declared no dependencies.
- **Evidence:** first run of the contract linter: "software-engineering: undeclared command-line dependency 'git'".
- **Reproduction:** set Dependencies to `none` in workshop/specs/software-engineering.md and run `python3 scripts/validate_skills.py`.
- **Suggested fix:** declare git as optional, not required. `git bisect` is one of four alternative localization techniques and applies only when a known-good version exists, so the skill text stays unchanged.
- **Regression:** tests/test_skill_workshop.py::SkillLinterTest
- **Evaluation:** deterministic checks only: the validator passes with the declaration, SkillLinterTest proves an undeclared CLI is rejected, and a test asserts git stays optional for software-engineering. No behavioral (agent) evaluation was run; none is needed because no skill text changed.
- **Approved by:** repository owner (human approval in the PR #16 conversation, 2026-12-01)
- **Released in:** v2.4.0

## Notes

Verified against the skill text: git is an optional tool for one debugging strategy, not a requirement of software-engineering.
