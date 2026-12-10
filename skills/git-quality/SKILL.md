---
name: git-quality
description: Independent review, change quality, evidence, versioning and safe delivery with Git. Use when the user asks to review a diff, staged changes, a branch or a pull request, write a commit or commit message, create or switch branches, open or update a PR, check CI results, or prepare a release or changelog. Not for writing the code change itself (software-engineering).
---

# Git quality

Keep the repository safe, reviewable and traceable. Permission is narrow: a review does not authorize edits, a commit does not authorize push, and a push does not authorize merge or release.

## 0. Look before acting

Establish status, branch and recent history before acting, and verify the destination before pushing. Reuse current results; refresh facts affected by changes. Preserve unrelated uncommitted work.

Learn the repo's conventions from contribution guidelines, project instructions, recent commit messages and CI configuration. If none exist, use `type(scope): summary` (types: feat, fix, refactor, test, docs, chore), imperative, ≤ 72 characters.

**Ambiguity:** when an unanswered question would change the scope of the review, commit or release, first read the available evidence. Then ask one question at a time and pick the next one from the previous answer. Use the native question tool if there is one, otherwise ask in conversation. Offer likely options with a recommendation, and keep free answers possible. For longer discovery, keep the decisions and open questions in a local notes file so work can resume. Do not interview for simple or clearly specified tasks. State a cheap, reversible assumption instead.

## 1. Review a change

1. Establish exactly what is being reviewed: staged index (`git diff --cached`), a commit, a branch against its merge base (`git diff main...HEAD`), or working files. Read callers and tests **from that same version**.
2. Read the full diff, then the surrounding code of each changed function and its consumers. Compare against the code before the change: a regression is behavior the diff removes or alters implicitly (a lost check, a changed default, order or error type), not only a flaw in new lines.
3. Apply [code review checklist](references/code-review.md). For security, money, data deletion, migrations, concurrency or public contracts, also attack the change with [adversarial review](references/adversarial-review.md).
4. Report findings in this format, most severe first:

```
[high] src/orders/service.py:88 — tenant_id not checked before update
  Impact: any authenticated user can edit another company's order.
  Evidence: update_order() loads by id only; compare get_order() line 41.
  Fix: filter by (id, tenant_id) and return 404 when absent.
```

Severity: `critical` (security breach, data loss), `high` (wrong behavior in a main path), `medium` (edge case, missing test for risky logic), `low` (minor robustness). Style goes under `nit`. A finding is confirmed only when you can show the trigger, the code path and the wrong outcome; before reporting, look for a guard, constraint or test that refutes it. Unconfirmed concerns are questions. Separate confirmed defects from questions, and lead with the few findings that matter. "No material findings" is a valid result — do not invent issues.

## 2. Commit (only when authorized)

1. Stage selectively (`git add <paths>` or `git add -p`), never `git add -A` on a tree with unrelated changes.
2. Inspect `git diff --cached` before committing. **Never stage** `.env` files, credentials, keys, certificates, database dumps, exports with personal data, or large generated artifacts. If one is already tracked, stop and tell the user.
3. Confirm relevant tests and lint passed for the staged content. Rerun checks if the content, inputs or environment changed or the earlier evidence is incomplete.
4. One logical change per commit, message in the repo convention, body explaining *why* when not obvious.

## 3. Branches, push and PRs

- Use a task branch for non-trivial work when the repo workflow allows.
- For authorized PR creation or CI follow-up, load [PR delivery](references/pr-delivery.md).
- **Always require explicit approval for:** push to a shared branch, merge, rebase or history rewrite of shared commits, force-push, tag/release, deploy, deleting branches.
- On CI failure, read the log, separate code defects from infrastructure/flaky failures, fix only in-scope problems.

## 4. Release (only when asked)

Check the changelog and version convention, list included changes since the last tag (`git log <last-tag>..HEAD --oneline`), flag migrations and breaking changes with rollback notes. Prepare; do not publish without approval.

## Deliver

Reuse the same concise record for handoff and PR preparation. Add documentation only when users, maintainers or project rules need it. In follow-up review, check the changed scope and unresolved findings; expand when the diff or risk warrants it.

```
**Operation:** what was done (review / commit abc123 / PR #12 opened)
**Checks:** command → result, with failures, skips and truncation visible
**Pending human action:** e.g. approve merge, rotate exposed key
```

Missing tools or credentials mean *unverified*, never *passed*.
