# Approved skill improvements

One row per change that went through the improvement flow and was released. Newest first.

| Release | Papercut / change | Skill | Evidence | Regression | Approved in |
|---|---|---|---|---|---|
| v2.4.0 | PC-0002 git dependency used but not declared (contract only, declared optional) | software-engineering | First contract-linter run | tests/test_skill_workshop.py::SkillLinterTest | PR #16 |
| v2.4.0 | Skill Workshop: contracts, linter, papercuts, trajectory evals, ablation (feature) | all (maintenance only) | Need for evidence-based skill changes | tests/test_skill_workshop.py | PR #16 |
| v2.3.0 | Interactive discovery (feature request) | fde-delivery, all | Discovery gaps in stakeholder work | tests/test_skill_references.py::InteractiveDiscoveryTest | PR #15 |
| v2.2.0 | PC-0001 ai-engineering skipped by the installer | ai-engineering | Install from v2.1.1 gave 6 of 7 skills | tests/test_skill_references.py::SkillFrontmatterYamlTest | PR #14 |
