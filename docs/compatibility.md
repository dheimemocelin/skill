# Compatibility

## Installation with the `skills` CLI

Tested on 2026-12-01 on Linux with `skills` 1.9.1, Node 24, Claude Code 2.1.331 and Codex CLI 0.171.0:

| Check | Result |
| --- | --- |
| `npx skills add dheimemocelin/skill --list` | Lists all 7 skills with their descriptions |
| Install one skill for Claude Code (`--skill git-quality -a claude-code`) | Copied to `.claude/skills/git-quality` with its references |
| Install all skills for Claude Code and Codex (`--skill '*' -a claude-code -a codex --copy`) | Copied to `.claude/skills/` and `.agents/skills/`; files identical to the repository |
| Pinned tag (`.../tree/v2.0.3`) | Installed; `skills-lock.json` records the ref and commit |
| `skills list` and `skills remove` | Listed the installed skill, then removed it |
| Discovery in Codex | `codex debug prompt-input` lists all 7 skills from the project's `.agents/skills` (no model call) |
| Discovery in Claude Code | A real session listed the project-installed `git-quality` skill |

Not tested: Windows and macOS installs through the CLI, and the other agents the CLI supports. They likely work because the skills are plain `SKILL.md` folders, but this has not been verified.

The `skills` CLI is a third-party tool maintained by Vercel Labs. It may send install telemetry; see its documentation if you want to opt out. The manual copy in [installation](installation.md) needs no npm.

## Hosts

- **Claude Code:** skills, project agents and the read-only reviewer's tool allowlist have been verified in real runs. Full implementation parity with Codex has not been measured.
- **Codex CLI:** skill discovery verified. Agent roles are generated and tested structurally. Codex does not enforce `sandbox_mode` from agent files, so run read-only review under a read-only parent session.
- **T3 Code and other hosts:** experimental. Use the adapter for the underlying provider.

Claude Code and Codex differ in tools and permissions; installed files never grant extra permissions.

## Evidence

Behavioral results, benchmarks and their limits: [behavioral capability map](behavioral-capability-map.md), [benchmarks](benchmarks.md), [skill evaluation](skill-evaluation.md) and the [evidence policy](../tests/evidence/README.md). No token saving or cross-host behavioral parity is claimed.
