# Project guidance

<!-- Engineering OS template. Fill in the placeholders, delete what does not apply,
     and merge into existing instructions instead of replacing them.
     Use this as a menu, never as a policy default. Review every example.
     Propose a diff first. Keep only evidenced facts and approved constraints.
     Link sources relative to this file. Local guidance contains only differences.
     Use CLAUDE.md imports only where needed. -->

## Project

- Evidence: <relative links to manifest, CI job or decision record>
- Stack: <languages and versions, frameworks, runtime>
- Layout: <where source, tests, migrations and generated files live>
- Architecture: <main patterns, module boundaries, what talks to what>

## Commands

- Working directory and prerequisites: <scope, runtime, install and run steps>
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

## Skill feedback (optional)

<!-- Delete this section if you do not want agents to record skill problems. -->
- If an Engineering OS skill misled you or failed in a real task, you may write a short report to `.engineering-os/papercuts/PC-NNNN-<slug>.md`. Use one line per field: Skill, Version, Agent, Environment, Date, State (`observed`), Expected, Observed, Evidence, Suggested fix.
- The evidence must be a minimal, sanitized excerpt. Never include credentials, personal data or confidential business data.
- Never edit installed skills to "fix" them. A person reviews the reports and decides what is shared.
