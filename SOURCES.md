# Sources, attribution, and licensing

Matt Pocock, Nimrod Fisher, and Impeccable references reviewed on 2026-10-22. TStack reviewed on 2026-10-28 at revision `1085050f3baed1ac724caa4a8166145fb2ac88af`. These repositories informed high-level practices; their skills, scripts, and other files are not bundled in this project.

| Project | Practices consulted | Upstream license |
| --- | --- | --- |
| [Matt Pocock — Skills](https://github.com/mattpocock/skills) | Domain modeling, concise specifications, task slicing, test-first debugging, review, and retrospectives | MIT; see the [upstream license](https://github.com/mattpocock/skills/blob/main/LICENSE) |
| [Nimrod Fisher — Data Analytics Skills](https://github.com/nimrodfisher/data-analytics-skills) | Data quality, semantic metrics, SQL validation, analysis, dashboards, and stakeholder communication | MIT; see the [upstream license](https://github.com/nimrodfisher/data-analytics-skills/blob/main/LICENSE) |
| [pbakaus — Impeccable](https://github.com/pbakaus/impeccable) | Product context, UX shaping, critique, accessibility audits, and visual refinement | Apache-2.0; see the [upstream license](https://github.com/pbakaus/impeccable/blob/main/LICENSE) |
| [Theo Browne — TStack](https://github.com/t3dotgg/tstack) | Bounded independent review loops, optional PR/CI handoff, and evidence-based continuation of existing work | MIT; see the [upstream license](https://github.com/t3dotgg/tstack/blob/main/LICENSE) |

The instructions in this repository are independently written adaptations of general practices. This attribution does not imply endorsement, affiliation, or functional parity. Optional upstream skills, commands, hooks, and engines require separate installation and review.

## Agent configuration formats

The adapters were designed against official documentation checked on 2026-10-22:

| Platform | Format used | Documentation |
| --- | --- | --- |
| Claude Code | Project subagents as Markdown with YAML frontmatter in `.claude/agents/`; project skills in `.claude/skills/` | [Custom subagents](https://code.claude.com/docs/en/sub-agents) |
| Codex CLI | Project custom agents as TOML files in `.codex/agents/`; project skills in `.agents/skills/` | [Subagents](https://developers.openai.com/codex/subagents) and [Skills](https://developers.openai.com/codex/skills) |

These documents informed adapter syntax and discovery behavior only; no upstream agent definitions, skill instructions, or executable components are bundled. TStack contributes high-level workflow ideas only; no TStack skill, script, or text is copied. Agent roles are canonical in `agents/`; generated platform files are derived artifacts. Claude Code subagents use Markdown frontmatter and Claude's native Agent dispatch; Codex uses TOML roles, native subagent dispatch, and project trust. Codex agents inherit the parent sandbox, so read-only behavior must be enforced by the parent session when required. These mechanisms are not interchangeable. Runtime availability and behavior still require testing with the actual CLI versions in use.

If upstream code, documentation, or other copyrightable material is incorporated later, record its source and pinned revision, preserve required notices, include applicable license texts and `NOTICE` files, and document modifications. The MIT license for this repository does not replace third-party obligations. This source record is not a forensic similarity audit.

## Selective AI Templates research — 2026-11-05

Consulted the official [catalog API](https://aitmpl.com/developers/catalog-api/) and pinned component entrypoints at revision `3fb3205142fa453d4079ebad48a94d5a4aa19564` of [claude-code-templates](https://github.com/davila7/claude-code-templates/tree/3fb3205142fa453d4079ebad48a94d5a4aa19564). The [audit](docs/history/ai-templates-audit.md) records component IDs, hashes, local license checks, permissions and adoption decisions. Root MIT does not override component-local Apache-2.0, MIT or CC-BY-4.0 declarations, and missing provenance is explicitly unresolved.

Review, MCP and skill-evaluation procedures are independently written applications of general engineering techniques. No upstream scripts, skill text, templates, hooks or evaluator are bundled; no additional third-party runtime is required. Future incorporation of upstream material must preserve its actual license and required notices.

## Context efficiency reference — Caveman

Reviewed [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman/tree/2e068f735253cce28256744804785f01887d9646) during simplification. Selective reading, evidence-preserving summaries, reuse of valid checks and task-level accounting informed independently written instructions. No Caveman architecture, code, skill text, hooks, proxy, telemetry or dependencies are bundled. Its published savings are not Engineering OS measurements. Upstream declares Apache-2.0 with notices; incorporating upstream material later would require its own license/notice review.

## Evidence-driven evaluation review — 2026-11-30

Read original Matt Pocock implementations at [adadb05629fd2a12717e1db6b4aa698116b6c3c9](https://github.com/mattpocock/skills/tree/adadb05629fd2a12717e1db6b4aa698116b6c3c9) and Lauren Tan's pstack at [837719080ab799afe01f1ed142f0feb64a6302bf](https://github.com/cursor/plugins/tree/837719080ab799afe01f1ed142f0feb64a6302bf/pstack), including each MIT license. The [evaluation audit](docs/history/harness-evolution-evaluation.md) identifies the discovery, specification, testing, review, context, orchestration and memory implementations inspected and the reasons for retaining or rejecting their principles. Measurement validity informed bounded corrections to the existing evaluator. No upstream text, code, agents, hooks or dependencies are incorporated; no Cursor-specific behavior or permission policy is transferred to other environments.

The later [behavioral capability map](docs/behavioral-capability-map.md) expands the same pinned-source review to grill-me/grilling, research, diagnosing-bugs, to-tickets/wayfinder, TDD, blast-radius, benchmark-checklist and pause/session-pickup. Classifications distinguish existing instructions/mechanisms from real execution evidence; no upstream behavior or capability is presumed portable.

## Operational reference provenance

The architecture/security procedure in skills/software-engineering/references/design-review.md and the MCP procedure in skills/ai-engineering/references/mcp-engineering.md were independently written following the selective AI Templates research recorded above. MCP Builder informed the latter. Their provenance is maintained here so operational references can focus on execution. Existing upstream licenses, notices, pinned references and historical audit evidence remain available in this file and its linked records. No required license notice was removed from an incorporated third-party work.

The daily-workflow accounting review also consulted [Caveman accounting and evidence](https://github.com/JuliusBrussee/caveman/blob/2e068f735253cce28256744804785f01887d9646/docs/technical/accounting-and-evidence.md). The historical evaluation description is retained in docs/benchmarks.md.

## Skill maintenance reference — Uber Engineering

[How Uber Evals 1 Million Agent Skill Invocations a Month](https://www.uber.com/be/en/blog/optimizing-ubers-agent-skills/) (Andrew Mager, Jason Varbedain, Uday Kiran Medisetty; Uber Engineering, 2026-11-23). It is the primary technical reference for the [Skill Workshop](workshop/README.md). The following ideas were adapted, scaled down to local files:
- spec-first skill contracts;
- a pass/fail linter that checks for error-recovery guidance;
- papercut reports with expected and observed behavior and a suggested fix;
- trajectory evaluation alongside outcome checks;
- ablation with skills removed;
- deterministic steps moved into scripts ("code mode");
- turning real failures into regression cases.

None of Uber's infrastructure, tooling, marketplace, metrics pipeline or text is incorporated, and Uber's published numbers are not Engineering OS measurements.
