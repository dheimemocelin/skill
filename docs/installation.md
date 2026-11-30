# Project-scoped installation and updates

Requires Git and Python 3.11+ for the examples/generator. Use `python` instead of `python3` where appropriate. Nothing installs globally or grants permissions. Start from a reviewed source commit; no published release tag is currently available.

```bash
git clone https://github.com/dheimemocelin/skill.git engineering-os
cd engineering-os
git switch --detach <reviewed-commit>
```

Replace `<reviewed-commit>` with an actual reviewed commit SHA; the placeholder is not executable. An exact commit avoids silent updates when main moves. Do not execute an unreviewed remote install script.

## One skill, one local copy command

From the checkout above, with a sibling consumer named `my-project`:

```bash
python3 -c "from shutil import copytree; copytree('skills/software-engineering', '../my-project/.agents/skills/software-engineering')"
```

This creates missing parents and refuses an existing skill destination, preserving its content. It copies the full folder including references. Use `.claude/skills/software-engineering` for Claude Code. Replace the source/destination skill name together to select another skill. Names and intended tasks are indexed in the [README](../README.md#skills-and-practical-examples); the canonical `SKILL.md` is the detailed documentation, not a duplicate catalog.

Minimal software work needs `software-engineering`; add `git-quality` for review/versioning. Install other specialties as needed. The optional `engineering-os` router coordinates installed specialties and does not replace them or automatically install dependencies. Global skill directories are deliberately not touched.

To install all seven skills into a project with no skill directory yet:

```bash
python3 -c "from shutil import copytree; copytree('skills', '../my-project/.agents/skills')"
```

Again, use `.claude/skills` for Claude. This refuses an existing destination tree. If other skills are installed, copy only absent individual folders; review/merge existing Engineering OS folders manually.

## Project instructions and optional agents

Merge applicable portions of [AGENTS.md](../templates/AGENTS.md) for Codex, or [CLAUDE.md](../templates/CLAUDE.md) for Claude, into the consumer's existing instructions. Never replace project rules wholesale. Fill in actual test commands, stack and conventions. Reopen/restart the host if its discovery requires it. Keep host trust and normal permission settings; installed files do not authorize side effects.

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
