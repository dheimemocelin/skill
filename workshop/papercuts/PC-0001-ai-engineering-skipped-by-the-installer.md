# PC-0001: ai-engineering skipped by the installer

- **Skill:** ai-engineering
- **Version:** v2.1.1
- **Agent:** skills CLI 1.9.1 (installer), checked with Claude Code and Codex layouts
- **Model:** n/a
- **Environment:** Linux, Node 22
- **Date:** 2026-12-01
- **State:** released
- **Expected:** `npx skills add dheimemocelin/skill` installs all seven skills.
- **Observed:** six skills installed; ai-engineering was silently skipped.
- **Evidence:** the description contained an unquoted `systems: LLM`, which is invalid YAML; the CLI drops skills whose frontmatter does not parse. The repository validator used a lenient parser and passed.
- **Reproduction:** install from tag v2.1.1 into an empty project and list `.claude/skills` (6 entries).
- **Suggested fix:** rephrase the description without a mapping indicator; make the test suite reject plain values containing `: `, a trailing `:` or ` #`.
- **Regression:** tests/test_skill_references.py::SkillFrontmatterYamlTest
- **Evaluation:** regression test fails on the v2.1.1 frontmatter and passes after the fix; install from v2.2.0 gives 7 skills in both agents.
- **Approved by:** maintainer, PR #14 review
- **Released in:** v2.2.0

## Notes

The v2.1.1 release notes were amended with this known issue.
