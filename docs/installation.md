# Installation

Skills are plain folders containing a `SKILL.md` and optional `references/`. Installing them grants your agent no extra permissions.

## With the `skills` CLI (recommended)

Requires Node.js 22.20 or later (`skills` 1.9.1). Run it inside your project:

```bash
npx skills add dheimemocelin/skill                                  # choose skills and agents interactively
npx skills add dheimemocelin/skill --skill software-engineering     # one skill
npx skills add dheimemocelin/skill --skill '*' -a claude-code -a codex -y   # everything, no prompts
npx skills add https://github.com/dheimemocelin/skill/tree/v2.6.1   # pinned release
```

Choose the agents you use: the CLI asks interactively, or pass `-a claude-code`, `-a codex` (repeat `-a` for several). Without `-a`, `-y` installs for the agents the CLI detects, which may not be the ones you want. Claude Code skills go to `.claude/skills/`; Codex and other agents that read the shared layout use `.agents/skills/`. The CLI writes a `skills-lock.json` that records the source commit. Commit it with the skills so teammates get the same version.

```bash
npx skills list                  # what is installed
npx skills update                # move to the latest version
npx skills remove git-quality    # uninstall one skill
```

Installation makes a skill available; it does not guarantee it activates for every request. Activation depends on the host and the wording; naming the skill in the request is the most reliable trigger.

Review updates with `git diff` before committing them. If you edited an installed skill, an update may replace your edits. See [compatibility](compatibility.md) for what has been tested.

## Manual copy (no npm)

Requires Git and Python 3.11+. Use `python` instead of `python3` on Windows if that is your Python 3 executable.

```bash
git clone --branch v2.6.1 --depth 1 https://github.com/dheimemocelin/skill.git engineering-os
cd engineering-os
```

The version tag pins the installation. Do not run unreviewed remote install scripts.

### One skill


From the checkout above, with a sibling consumer named `my-project`:

```bash
python3 -c "from shutil import copytree; copytree('skills/software-engineering', '../my-project/.agents/skills/software-engineering')"
```

This creates missing parents and refuses an existing skill destination, preserving its content. It copies the full folder including references. Use `.claude/skills/software-engineering` for Claude Code. Replace the source/destination skill name together to select another skill. Names and intended tasks are listed in the [README](../README.md#pick-a-skill); the canonical `SKILL.md` is the detailed documentation, not a duplicate catalog.

Minimal software work needs `software-engineering`; add `git-quality` for review/versioning. Install other specialties as needed. The optional `engineering-os` router coordinates installed specialties and does not replace them or automatically install dependencies. Global skill directories are deliberately not touched.

To install all seven skills into a project with no skill directory yet:

```bash
python3 -c "from shutil import copytree; copytree('skills', '../my-project/.agents/skills')"
```

Again, use `.claude/skills` for Claude. This refuses an existing destination tree. If other skills are installed, copy only absent individual folders; review/merge existing Engineering OS folders manually.

## Project instructions and optional agents

Fill in [AGENTS.md](../templates/AGENTS.md), the canonical project guidance read by Codex and other agents, and merge it into existing instructions instead of replacing them. Check [host discovery](compatibility.md#project-guidance-by-host) first. Propose a bridge only when needed and preserve existing host rules. [CLAUDE.md](../templates/CLAUDE.md) imports it with `@AGENTS.md`, a path relative to CLAUDE.md (use `@../AGENTS.md` for `.claude/CLAUDE.md`), so Claude Code reads the same rules (verified with Claude Code 2.1.331; Codex 0.171.0 reads AGENTS.md natively). The templates hold project facts only: stack, commands, conventions, constraints and data policy. Engineering procedures live in the skills. Reopen/restart the host if its discovery requires it. Keep host trust and normal permission settings; installed files do not authorize side effects.

The existing generator adds optional native roles as well as skills. Use a new, empty staging directory for each invocation:

```bash
python3 scripts/build_agent_adapters.py --target codex --output ../engos-stage-NEW
```

Replace `NEW` with a fresh identifier. For Claude use `--target claude`. Inspect and copy/merge only intended files into the consumer. Codex roles are TOML under `.codex/agents`; Claude roles are Markdown under `.claude/agents`. See [Codex](../adapters/codex/README.md) and [Claude](../adapters/claude/README.md) for different permission/dispatch models. Skills work without these agents or the Harness. T3 Code is an experimental host integration; select the underlying provider's adapter and validate actual discovery, tools and permissions.

## Update, synchronize and roll back

1. Preserve consumer work and note the installed Engineering OS commit. Fetch the source repository and review the intended next commit; do not blindly pull or copy over customizations.
2. Generate into another new staging directory, or compare complete individual skill folders from the reviewed revision. Inspect additions, changes and removed references. The generator copies and does not remove stale files.
3. Merge only intended changes; retain consumer AGENTS/CLAUDE rules and local skills. Run consumer checks and an actual representative task when its provider is available.
4. Record the source revision in an authorized, scoped consumer commit. Revert that commit to roll back after preserving unrelated work. Instruction updates need no Harness state migration.

Between machines/server use reviewed Git commits and fresh staging per consumer, with independent per-machine authentication. For a clean tracking branch a reviewed `git pull --ff-only` avoids silent merges; if it fails, inspect divergence before proceeding. Never sync credentials, `.env`, raw provider traces, local settings or `.harness` checkpoints through this repository. Do not overwrite global skills or security policies. No background synchronization service is required.

### Optional local context audit

Ask engineering-os to map a project, propose an AGENTS.md diff, audit conflicts or prepare Codex and Claude Code. The [procedure](../skills/engineering-os/references/project-context.md) ships with the skill. For a deterministic check use a trusted checkout of this repository and Python 3.11+:

```bash
python3 scripts/project_context.py /path/to/project
python3 scripts/project_context.py /path/to/monorepo backend frontend data
```

The first command checks the root. The second checks explicitly named existing directories and their ancestors. No recursive scan, network, project command execution or file updates. JSON lists checked files and locations. An empty list means no guidance was checked. Exit 0 permits review findings, 1 means failed assertions or unsafe/unreadable guidance, 2 means invalid invocation or scope. Run the same command in CI against a stable snapshot. Review scope coverage separately.

Optional Engineering OS assertions are standalone HTML comments in guidance. They are local conventions, outside the AGENTS.md standard. Use only for facts that matter and review the diff first. Examples for a hypothetical package:

```html
<!-- eos:path src/api -->
<!-- eos:path .github/workflows/test.yml -->
<!-- eos:scripts test -->
<!-- eos:dependencies react ^19.0.0 -->
<!-- eos:devDependencies typescript ~5.8.0 -->
```

Paths and package.json are relative to the instruction file. Script assertions require a nonempty declaration. Dependency assertions compare the literal manifest range, without resolving installed versions. Path checks establish existence only. All matching lines count, including examples in code fences. No assertions are required to use the skill.

Review findings cover simple Markdown links, inline npm run names, matching English Always/Never bullets, possible unsafe text, overrides, Claude bridge hints and size (8 KiB editorial hint, estimated 32 KiB Codex chain). Findings may cross inactive host files. No full Markdown parser, host configuration, import expansion, policy enforcement, semantic architecture analysis or arbitrary command validation. Inspect those against current sources. Input is UTF-8, capped at 256 KiB per file. Paths accept at most 128 slash-separated components per input. More than 10,000 unique findings abort the check with exit 2. Duplicate JSON keys invalidate manifest checks. Simple relative Claude imports are checked for local file existence only. Links and special files under the selected root are rejected for reads. Treat filenames as potentially private.
