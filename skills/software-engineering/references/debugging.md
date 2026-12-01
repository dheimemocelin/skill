# Systematic debugging

Read when a bug's cause is not obvious after reading the failing code path once.

## Loop

1. **Reproduce deterministically.** Turn the report into a command or test that fails every time. If it fails only sometimes, record the conditions (data, order, time, concurrency) and pin them down before changing code.
2. **Minimize.** Shrink the input, data and code path until removing anything makes the failure disappear. The smallest reproduction usually names the cause.
3. **Locate.** Choose the cheapest technique that cuts the search space in half:
   - a known-good version exists → bisect commits (`git bisect run <repro>`);
   - a known-good input exists → bisect the input;
   - a long pipeline → check intermediate values at the midpoint, then recurse;
   - an environment difference → diff versions, configuration and data between the working and failing setups.
4. **Explain before fixing.** State the cause as "X happens because Y, shown by Z". If you cannot point to Z, keep investigating. A fix without an explanation usually moves the bug.
5. **Fix at the origin.** Correct the earliest wrong value or decision, not the place where it surfaced. Guard the symptom site too only when bad input can legitimately arrive there.
6. **Prove it.** The reproduction fails before the fix and passes after. Then run the related suite and look for the same pattern elsewhere (`grep` the faulty construct).

## Hypotheses

- Keep a short list: hypothesis → check that would refute it → result.
- Prefer checks that refute several hypotheses at once.
- Change one thing at a time; revert experiments that did not confirm anything.
- Logging added for diagnosis is removed or demoted before delivery.

## Common causes worth checking early

Off-by-one and boundary conditions; null or empty values; time zones and daylight saving; floating-point money; shared mutable state; retries that repeat side effects; stale caches; ordering assumptions in maps, queries or async work; configuration differing between environments; a dependency upgrade.

## When to stop and ask

When the evidence shows two valid business behaviors (the code is consistent, the requirement is ambiguous), present both with their impact instead of choosing silently.
