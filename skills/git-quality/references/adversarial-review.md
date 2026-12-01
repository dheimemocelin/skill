# Adversarial review and finding quality

Read for high-risk changes (security, money, data deletion, migrations, concurrency, public contracts), for release reviews, or when asked for a thorough or independent review.

## Attack the change

For each changed behavior, try to break it:
- **Inputs:** empty, huge, malformed, duplicated, concurrent, replayed, out of order, with hostile content (injection in SQL, shell, HTML, paths or prompts).
- **Identity:** another user, another tenant, an expired session, a missing role.
- **State:** a partial failure midway, a retry after a timeout, a deploy with old and new versions running together, a rollback.
- **Contracts:** every consumer of a changed signature, response, schema, event or configuration key. Old clients, stored data and messages already in queues still work.
- **Regressions:** behavior the diff removes or changes implicitly, such as defaults, ordering, error types, performance and logging used by alerts.

Read the code before the change too: a regression is a difference between the two, not just a flaw in the new code.

## Confirm before reporting

A finding is **confirmed** only when you can show the trigger, the path through the code and the wrong outcome, ideally with a failing test or command. Otherwise it is a **question** ("Is X possible? If so, Y happens"). Before reporting, try to refute your own finding: look for a guard upstream, a constraint in the schema or a test covering it. Drop findings that the refutation removes.

## Prioritize

| Severity | Meaning |
|---|---|
| critical | Exploitable security flaw, data loss or corruption, money error in production paths |
| high | Wrong behavior on a main path, broken contract for existing consumers |
| medium | Edge-case defect, missing test for risky logic, operational risk |
| low | Minor robustness |
| nit | Style; report only if the project cares |

Report the few findings that matter first. A long list of low-value comments hides the important one and costs reviewer trust.

## Integrity of commits and releases

- Each commit builds and passes tests, does one logical thing, and its message matches its diff.
- No secrets, personal data or generated artifacts in the diff or history. If one was committed, removing it in a later commit is not enough: rotate the secret.
- Tags point at the reviewed commit. Release notes list breaking changes, migrations and rollback. Signed commits or tags when the project requires them.
