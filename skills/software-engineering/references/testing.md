# Testing, TDD and safe refactoring

Read when adding tests to untested code, choosing a test strategy, or refactoring.

## Choose the level

| Behavior under test | Prefer |
|---|---|
| Pure logic, calculations, parsing, validation | Unit tests with tables of cases |
| Contract between modules or services (API, events, schema) | Contract or integration tests at the boundary |
| Database queries and migrations | Tests against a real database engine of the same kind, with small fixtures |
| User-visible workflows | A few end-to-end tests for the main paths only |

Test behavior through public interfaces. Tests coupled to private structure break during refactors without finding bugs.

## When TDD pays off

Write the test first when the expected behavior can be stated before the code, as with bug fixes, parsers, calculations, validation rules and API contracts. Cycle: failing test → simplest passing code → refactor with tests green. For exploratory work (unknown API, UI layout, spikes), explore first, then pin down the result with tests before delivery.

## Good tests

- One reason to fail per test, with a name that states the behavior ("rejects expired token").
- Cover the boundaries: empty, one, many, maximum, invalid, duplicated, and time-zone edges.
- Deterministic: inject the clock, randomness, network and IDs. No sleeping, real network calls or reliance on test order.
- A regression test must fail on the old code. Verify that once, by reverting the fix or reasoning from the reproduction.
- Fixtures are synthetic and minimal.

## Testability

Code is hard to test when it creates its own dependencies, mixes I/O with logic, or relies on global state. Fix that with the smallest seam: pass the dependency in, return values instead of printing, and split pure computation from effects. Do not introduce a framework for this.

## Safe refactoring

1. Pin the current behavior with characterization tests (record what the code does now, including odd results).
2. Make one mechanical step at a time (rename, extract, inline, move) and keep the tests green after each one.
3. Keep behavior changes and refactoring in separate commits.
4. For public interfaces, add the new form first, migrate callers, and then remove the old form (expand → migrate → contract).
5. Large or risky moves go behind a flag or are delivered as parallel implementations compared on real inputs.
