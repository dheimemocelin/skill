# Contributing

Small, evidence-backed improvements are welcome. Use English for shared documentation and keep the Portuguese entrypoint aligned. Bug reports may be written in English or Portuguese. Be respectful, describe observable behavior and avoid personal or confidential information.

## First contribution

1. Fork and clone the repository; create a focused branch from current main.
2. Read the relevant canonical skill and existing tests before changing it. There are seven skills, three optional agents and an optional serial Harness; do not add another framework or overlapping role.
3. For a behavior change, start from a papercut in the [Skill Workshop](workshop/README.md) and demonstrate the failure with synthetic fixtures before proposing an instruction change. If you change a skill's anchored behavior, update its contract in `workshop/specs/`. Reuse the existing evaluator and review both false negatives and false positives. Markdown presence is not behavioral proof.
4. Run the checks below and review your diff. Preserve unrelated work and upstream history.
5. Open a PR with the problem, smallest change, reproduction, commands/results (including skips), limitations and rollback. Do not merge or publish releases on behalf of the maintainer.

```bash
python3 scripts/validate_skills.py
python3 scripts/skill_workshop.py check
python3 -m unittest discover -s tests -v
git diff --check
```

Python 3.11+ is needed for adapter tests; CI runs once per pull request (and on pushes to main and tags), cancels outdated runs, and uses Python 3.11 and 3.12 on Ubuntu and Windows plus Python 3.12 on macOS, with Node 22, installs `jsonschema` for the test suite and fails if no test runs, any test fails or any test is skipped. Node-dependent tests require a compatible local Node installation. Locally, JSON Schema checks use `jsonschema` if present; a local skip means unverified. Do not claim full standards validation from a run that skipped it. No provider calls run in the ordinary suite. See [benchmarks](docs/benchmarks.md) before running paid calls.

## Scope and source of truth

- Edit canonical instructions in `skills/` and `agents/` only when behavioral evidence justifies the change. Generated adapter files are disposable, not a second source of truth.
- Keep conditional references conditional. Test both generated layouts when changing references or metadata. Do not preload the entire library or impose TypeScript on other stacks.
- Keep permission boundaries explicit. Never weaken a sandbox or permission policy to obtain a passing evaluation.
- New scripts/tests should enforce observable contracts, not the presence of preferred wording. Avoid dependencies unless a demonstrated need justifies them.
- Use focused commits such as `fix(evaluation): preserve historical agent configuration`. Configure a public-safe name/email or GitHub noreply address locally before committing; do not change a contributor's identity or rewrite shared history.

## Evidence and licensing

Version only reviewed, sanitized summaries of synthetic cases. Keep raw traces, environment files, credentials, real customer data and checkpoints out of Git. Do not paste a suspected secret into an issue or PR; follow [SECURITY.md](SECURITY.md).

Link original sources with pinned revisions, inspect their licenses and permissions, and explain adaptations. Do not copy external skill text/code without retaining its required notices. Contributions are provided under this repository's [MIT license](LICENSE); third-party obligations still apply.

Bug reports should include revision, OS, provider/CLI version, command, synthetic reproduction, expected/actual behavior and permission/environment limitations. A missing tool is a limitation, not a pass. Maintainers review changes manually; no response-time or release schedule is promised.
