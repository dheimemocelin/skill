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

## Project guidance by host

“Verified” below covers prior repository evidence for a specific path. New hierarchy behavior is documented only. Experimental means untested here. Unsupported means the stated path cannot be relied on with those defaults. No host parity is implied.

| Host | Evidence and scope |
| --- | --- |
| [Codex](https://developers.openai.com/codex/guides/agents-md/) | Verified root guidance on CLI 0.171.0. At startup global guidance precedes project root through launch directory. One nonempty file per directory, override before AGENTS.md before configured fallbacks. Closer instructions take priority. Default project budget 32 KiB. A root launch does not establish child coverage. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Verified relative import on 2.1.331. Direct reading from 2.1.277 is experimental here. By default an applicable CLAUDE.md, .claude/CLAUDE.md or CLAUDE.local.md at or above launch can suppress direct AGENTS.md loading. Ancestors load at startup, descendants on demand. Settings and session support matter. An explicit import covers only the referenced file. |
| [OpenCode](https://opencode.ai/docs/rules/) | Experimental. Global then workspace upward toward home, stopping at the project root for workspaces outside home. Only global guidance loads outside the project. CLAUDE.md is the per-directory fallback. Descendants discovered during exploration. Sources accumulate. |
| [Cursor rules](https://cursor.com/docs/context/rules) | Experimental. The linked guidance describes nested scope but currently redirects to a differently branded surface. Confirm the exact client, version and applied rules before relying on child precedence. |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | Direct AGENTS.md unsupported under the GEMINI.md default. Experimental with explicit context.fileName configuration. Verify the combined hierarchy with /memory show. |

Use harmless, distinct root and child markers in a disposable fixture. Start fresh at each level, read a child file, then inspect active instructions, duplication and overrides. Repeat with and without the Claude bridge. Record versions, settings and observable loading separately from compliance. For skill discovery check project .agents/skills in Codex and .claude/skills in Claude Code independently of project guidance.
