---
name: software-engineering
description: Software architecture, implementation, bug fixing, refactoring, testing and preserving existing contracts. Use when the user asks to fix a bug, add a feature, change an endpoint, refactor a module, write tests, investigate an error or stack trace, or decide a technical design for application code, backends, APIs, CLIs and integrations. Not for metric reconciliation (data-engineering), model or prompt behavior (ai-engineering), visual design (ui-ux-design) or commit, PR and release work (git-quality); combine with those skills when a task genuinely spans them.
---

# Software engineering

Turn a code request into the smallest correct change, proven by checks that actually ran.

## 0. Learn the project before touching it

Start with project instructions and the affected code. Consult relevant sections of the README, manifests or CI and lint settings for facts still needed:

- the test, lint, typecheck and build commands (use these; never invent new ones);
- language version, frameworks and the folder layout for code and tests;
- naming, error-handling and logging conventions shown by neighbouring code.

Project rules override this skill whenever they conflict.

**Ambiguity:** when an unanswered question would change the design, scope or acceptance criteria, first read the available evidence. Then ask one question at a time and pick the next one from the previous answer. Use the native question tool if there is one, otherwise ask in conversation. Offer likely options with a recommendation, and keep free answers possible. For longer discovery, keep the decisions and open questions in a local notes file so work can resume. Do not interview for simple or clearly specified tasks. State a cheap, reversible assumption instead.

## 1. Pick the workflow

| Request | Do this |
|---|---|
| **Bug** | Reproduce → write a failing test or exact repro command → find the cause → fix narrowly → show the test now passes → run the related suite. If the cause is not clear after one pass, follow [systematic debugging](references/debugging.md). |
| **Small, low-risk change** (no public contract or data affected; bugs use the Bug row) | Make it, run the nearest relevant check plus checks for affected callers, report briefly. No plan or acceptance list needed. |
| **Feature** | Write 2–5 acceptance examples (input → expected result, including one edge and one error case) → implement one end-to-end slice → cover the examples with tests. When the behavior can be stated up front, write the tests first. |
| **Refactor** | Confirm existing tests cover the behavior (add characterization tests if not) → change in small steps → tests stay green after each step. Behavior must not change. For public interfaces, use expand → migrate → contract; see [testing and safe refactoring](references/testing.md). |
| **Design question** | Read [design review](references/design-review.md) and answer with options, trade-offs and a recommendation. No code unless asked. |
| **Review only** | Report findings (format in section 4). Do not edit files unless asked. For an independent review of a diff or PR, git-quality applies when installed. |

## 2. Investigate with evidence

- Search for the symbol, then inspect its implementation, affected **callers** and **tests**. Expand only when dependencies, contracts or unresolved evidence require it. Reuse prior reads while the source and scope still match.
- Separate what you observed (error text, failing output, line numbers) from hypotheses. Confirm or kill each hypothesis with one focused check.
- Use existing deterministic scripts for repeatable checks and transformations. Batch independent reads when supported; repeat a tool call only for changed inputs, incomplete output or a specific verification need.

## 3. Build rules

- Follow the existing architecture and patterns; copy the style of the nearest similar code.
- **Modularity:** each module has one reason to change. Keep I/O at the edges and logic pure where practical, and pass dependencies in, so the code can be tested without its surroundings. Split a module only when the split removes a real coupling, not for symmetry.
- **Contracts:** before changing a public function, endpoint, schema, event or configuration key, find every consumer and keep them working or migrate them in the same change.
- **Decisions:** for a choice with lasting cost (a new dependency, data model, protocol or pattern), state the options considered, the trade-off and why this one, in the PR or the project's decision log.
- Validate input at boundaries; make types and contracts explicit at public interfaces using the project's language and conventions.
- APIs: check validation, authorization on the server, error format, idempotency for retried writes, timeouts, pagination and backwards compatibility.
- Migrations: reversible when possible; never drop or rewrite data without explicit approval.
- No new dependency, framework or abstraction unless the task needs it; say why when you add one.
- **Secrets and personal data:** never hardcode credentials, tokens or connection strings — read them from environment variables or the project's secret store, and use placeholders like `<API_KEY>` in examples. Never put real personal data (names with documents, emails, phone numbers, salaries, health data) in code, fixtures, logs or test names; use synthetic data. If a secret appears in the code or chat, do not repeat it; tell the user to rotate it.

## 4. Review and deliver

Before finishing: choose the test level per [testing](references/testing.md) when tests are missing, run the project's tests for changed code, plus lint/typecheck if configured; re-read your diff for leftovers (debug prints, commented code, unrelated edits). A regression test must fail without the fix. During edits, run focused checks. Run full suites and required gates at integration or release milestones, and earlier when risk or project rules require them. Reuse results only when the revision, inputs and execution context still match.

For architecture, public contract, dependency or security changes, read [Architecture and regression review](references/design-review.md).

Finish with this format (in the user's language). For a bug fix, **Result** names the cause and **Checks run** shows the regression test failing before and passing after. For a small change, **Result** and **Checks run** are enough:

```
**Result:** what changed and why (1–3 lines)
**Files:** path — one-line purpose each
**Checks run:** exact command → result (passed / failed / skipped, counts)
**Not verified:** what was not run and why
**Next step:** only if there is a real one
```

Findings format for reviews: `[severity] file:line — problem → impact → suggested fix`. Severity is `critical`, `high`, `medium` or `low`; style notes are labelled `nit`. No findings is a valid result.

Never report a check as passed if it was not run, was skipped, timed out or its output was truncated.
