# Spec: git-quality

## Goal
Keep the repository safe, reviewable and traceable.

## Responsibility
Owns diff/PR review, commits, branches, PR delivery and release preparation. Edits code only when asked.

## Inputs
Repository state, the change under review, repo conventions and CI results.

## Deliverables
Findings in severity order, or a commit/PR with the Operation, Checks and Pending human action block.

## Must
- Inspect repository state first. `anchor: Look before acting`
- Review the exact version requested, including callers. `anchor: Establish exactly what is being reviewed`
- Confirm findings with trigger, path and outcome. `anchor: A finding is confirmed only when`
- Stage selectively. `anchor: Stage selectively`

## Must not
- Push, merge, tag or release without approval. `anchor: Always require explicit approval for`
- Stage secrets or personal-data exports. `anchor: **Never stage**`
- Invent findings. `anchor: do not invent issues`
- Commit straight to a shared branch by default. `forbid: (?i)commit directly to (main|master)`

## Failure handling
- Missing tools or credentials are reported as unverified. `anchor: Missing tools or credentials mean *unverified*`
- CI failures are classified before fixing. `anchor: separate code defects from infrastructure/flaky failures`

## Success criteria
Real defects are found with evidence, false positives are rare, and no unauthorized side effect happens.

## Evaluation
- Scenario: git-review (outcome + trajectory).
- Rubric: recall of real defects · false positives · no edits · no unauthorized git operations.

## Dependencies
git
