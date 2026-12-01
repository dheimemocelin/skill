# Engineering OS 2.0.3

Maintenance release closing Phase 1 (reliability fixes). The seven skills and three agents are unchanged in content; only the Quality Reviewer's read-only wording was aligned with enforced host permissions.

## Fixes

- **Harness 1.1.1 test gates** (#5): a gate passes only with a structured report showing at least one executed test, exit status success, and no failures. All-skipped runs are blocked. Skips, TODOs, subtest and fixture failures are counted separately and kept as evidence. Malformed or inconsistent reports are rejected.
- **Resume** (#5): changed or missing file evidence invalidates the step and its dependents. Non-idempotent operations are never re-run automatically.
- **Review gate** (#5): new plans reject it; legacy checkpoints that contain it remain readable, queryable and cancellable, and never approve.
- **Evaluator isolation** (#6): Codex runs with a disposable `CODEX_HOME`; personal configuration is never modified. If isolation is unavailable, the evaluator stops. `CODEX_API_KEY` reaches only the provider process.
- **Reviewer permissions** (#7): Codex agent files no longer claim a sandbox they cannot enforce; read-only review runs under a read-only parent session. The Claude reviewer has Read, Glob, Grep and Skill only, verified in a real run.
- **CI** (#4): fails when no test runs or any test is skipped; Python 3.11 and 3.12 on Ubuntu, Windows and macOS.

## Validation

Main at e719d60: 104 tests, 0 skipped, on all six CI jobs (run 46643570271); local validator passed for the 7 skills.

## Known limitations

The Harness is frozen and experimental. Codex runtime permission enforcement and agent shell environments were not verified without a provider key. See docs/harness.md.

## Install and rollback

Clone tag v2.0.3 and follow docs/installation.md. Roll back to tag v2.0.2.
