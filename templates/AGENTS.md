# Project guidance

<!-- Engineering OS template. Fill in the placeholders, delete what does not apply,
     and merge into existing instructions instead of replacing them.
     This file is the canonical source. Place it at the project root; CLAUDE.md imports it. -->

## Project

- Stack: <languages and versions, frameworks, runtime>
- Layout: <where source, tests, migrations and generated files live>
- Architecture: <main patterns, module boundaries, what talks to what>

## Commands

- Test: `<command>` · Lint: `<command>` · Typecheck: `<command>` · Build: `<command>`
- Prefer these commands for verification. Add other checks when the change needs them, and say which ones you ran. Report any command that cannot run instead of guessing its result.

## Conventions

- Commits: <e.g. `type(scope): summary`>
- Branches and PRs: <naming, base branch, who approves>
- Code: <naming, error handling, logging, anything neighbouring code does not make obvious>

## Constraints

- Never: <e.g. edit generated files, touch `legacy/`, run migrations against shared databases>
- Requires explicit authorization: commit, push, merge, deploy, publish, destructive operations and external side effects.

## Security and data

- Credentials come from environment variables or the approved secret store; never write them in code, logs, commits or chat. If one is exposed, do not repeat it and ask for rotation.
- Use synthetic data; never real personal data in code, fixtures, logs, prompts or screenshots.
- Policy: <link to your organization's security and privacy rules>
