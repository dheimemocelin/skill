<div align="center">

<img src="assets/engineering-os.svg" alt="Engineering OS" width="520">

<h3>Expert knowledge. Better agents. Continuous improvement.</h3>

<p>Seven specialized engineering skills for AI agents, from business discovery to production delivery.</p>

<p>
<a href="https://github.com/dheimemocelin/skill/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/dheimemocelin/skill?style=flat-square&color=0284c7&label=release"></a>
<a href="LICENSE"><img alt="License" src="https://img.shields.io/github/license/dheimemocelin/skill?style=flat-square&color=6e7681"></a>
<a href="https://github.com/dheimemocelin/skill/actions/workflows/validate-skills.yml"><img alt="CI and tests" src="https://img.shields.io/github/actions/workflow/status/dheimemocelin/skill/validate-skills.yml?branch=main&style=flat-square&label=CI%20%2B%20tests"></a>
<a href="#the-seven-skills"><img alt="7 skills" src="https://img.shields.io/badge/skills-7-7c3aed?style=flat-square"></a>
<a href="docs/compatibility.md"><img alt="Verified with Claude Code and Codex" src="https://img.shields.io/badge/verified-Claude%20Code%20%C2%B7%20Codex-059669?style=flat-square"></a>
</p>

<p>
<b>English</b> · <a href="README.pt-BR.md">Português</a> · <a href="DISCOVERY.md">Discovery</a> · <a href="docs/quickstart.md">Documentation</a> · <a href="CHANGELOG.md">Changelog</a>
</p>

</div>

<br>

Engineering OS gives Claude Code, Codex and other [Agent Skills](https://agentskills.io) hosts the habits of a careful senior engineer: **investigate first, change carefully, prove it works.** Ask in plain language. Your agent picks the matching skill, or you name it.

## Quick Start

```bash
npx skills add dheimemocelin/skill
```

The [`skills` CLI](https://github.com/vercel-labs/skills) asks which skills and agents to use. To choose them directly:

```bash
npx skills add dheimemocelin/skill -a claude-code                            # → .claude/skills/
npx skills add dheimemocelin/skill -a codex                                  # → .agents/skills/
npx skills add dheimemocelin/skill --skill software-engineering              # one skill
npx skills add https://github.com/dheimemocelin/skill/tree/v2.6.1            # pinned release
```

No npm? Copy any folder from [`skills/`](skills) into `.claude/skills/` or `.agents/skills/`. Updates, removal and manual setup are covered in [installation](docs/installation.md).

<details>
<summary><b>Try it in two minutes</b></summary>

```bash
mkdir try-engos && cd try-engos && git init -q
npx skills add dheimemocelin/skill --skill software-engineering -a claude-code -y   # or -a codex
curl -fsSLO https://raw.githubusercontent.com/dheimemocelin/skill/main/examples/try-it/calculator.py
```

Then ask: *“Use software-engineering: `add(3, 2)` returns 1. Fix it, add a regression test and run it.”* Expect a one-character fix, a new test and the real test output. More in the [examples](docs/quickstart.md).

</details>

## The Seven Skills

Every skill installs and works on its own. Start with `software-engineering` and `git-quality`. Add `engineering-os` when work spans several areas.

| Skill | Use it when you say… |
| --- | --- |
| [**software-engineering**](skills/software-engineering/SKILL.md) | “Fix this API bug and add a regression test.” |
| [**git-quality**](skills/git-quality/SKILL.md) | “Review only my staged diff and write the commit.” |
| [**ui-ux-design**](skills/ui-ux-design/SKILL.md) | “Make this signup form work on mobile and pass accessibility checks.” |
| [**data-engineering**](skills/data-engineering/SKILL.md) | “Why does this join double the invoice totals?” |
| [**ai-engineering**](skills/ai-engineering/SKILL.md) | “Evaluate this RAG agent for grounded answers and bad tool calls.” |
| [**fde-delivery**](skills/fde-delivery/SKILL.md) | “Turn this manual process into a small, measurable pilot.” |
| [**engineering-os**](skills/engineering-os/SKILL.md) | “Ship this feature across the data model, API and UI.” |

## Business Discovery

Map any company, department, process or business problem, with no installation.

1. Open [DISCOVERY.md](DISCOVERY.md), select **Raw**, copy everything and paste it into ChatGPT, Claude or another assistant.
2. Answer one question at a time, and attach documents or meeting transcripts if you have them.
3. Get a structured report to hand to an engineer. Say "pause" to get a report you can paste back later to resume.

<details>
<summary><b>Can't open GitHub? Copy this prompt instead</b></summary>

```text
Act as an experienced business analyst and interview me to understand a business problem. Ask one question at a time in my language and choose each next question from my previous answer. When helpful, offer 2-4 likely answers with your recommendation first, but always accept free answers. Read any documents or transcripts I share before asking. Cover the problem and its impact, the people and roles, the current process step by step, the systems and data, volumes and costs, constraints, and one measurable success goal. Separate facts from opinions, question assumptions and point out contradictions. Never ask for passwords, and refer to people by role, not name. When you have enough information, or when I say "pause", write a report with these sections: Summary, Problem and impact, People and roles, Current process, Systems and data, Constraints, Success measure, Recommended first step, Decisions, Assumptions to validate, Contradictions and risks, Open questions, Evidence consulted.
```

</details>

## How It Works

**Architecture: how the system is organized.** Skills load in layers, so the agent only reads what the current step needs.

<p align="center"><img src="assets/architecture.svg" alt="Architecture: requests reach the agent runtime; seven independent skills, with engineering-os as an optional coordinator of six specialties; progressive disclosure; deliverables; optional Skill Workshop" width="100%"></p>

**Execution Workflow: how the agent works.** Steps are used as needed. Simple tasks go straight to the matching skill and a focused check.

<p align="center"><img src="assets/workflow.svg" alt="Execution workflow: Understand, Decide, Execute, Verify, Deliver, with loops back and optional feedback" width="100%"></p>

Ask engineering-os to “map this repository”, “propose an AGENTS.md diff from the architecture” or “audit stale instructions and security risks”. See [Project Context Engineering](skills/engineering-os/references/project-context.md) and the [optional local check](docs/installation.md#optional-local-context-audit).

Optional extras: a shared [AGENTS.md](templates/AGENTS.md) template, three specialist agents for [Claude Code](adapters/claude/README.md) and [Codex](adapters/codex/README.md), and an experimental [Harness](docs/harness.md), frozen at 1.1.1.

## Skill Lifecycle

**How the skills evolve.** A skill changes only on evidence, and only after a person approves.

<p align="center"><img src="assets/lifecycle.svg" alt="Skill lifecycle: Build, Run, Measure, Evaluate, Improve" width="100%"></p>

## Skill Workshop

An optional maintenance toolkit for contributors. It is never installed with the skills, and nothing in it runs automatically or sends data anywhere.

```bash
python3 scripts/skill_workshop.py new --skill git-quality --agent "Codex" --title "git log fails on an empty repository"
python3 scripts/skill_workshop.py check                                                 # fields, flow gates, sensitive data
python3 examples/evaluation/run_eval.py prepare se-boundary-bug C /tmp/ws-c             # A · B · C · D (ablation)
python3 examples/evaluation/run_eval.py check se-boundary-bug /tmp/ws-c --variant C --record results.jsonl
python3 examples/evaluation/run_eval.py compare results.jsonl
```

Contracts, papercuts, trajectory evaluations and worked examples are in the [Skill Workshop guide](workshop/README.md).

## Compatibility

| Host | Status |
| --- | --- |
| Claude Code | Skill install and discovery verified; project agents verified in real runs |
| Codex CLI | Skill install and discovery verified; agent roles tested structurally |
| Other Agent Skills hosts | Expected to work (plain `SKILL.md` folders), not verified |

The `skills` CLI install was tested on Linux. CI runs the test suite on Linux, Windows and macOS. Details and limits are in [compatibility](docs/compatibility.md). No behavioral improvement is claimed without a comparable evaluation.

## Contributing

Small, evidence-backed improvements are welcome. Read [CONTRIBUTING](CONTRIBUTING.md), start from a papercut and include a reproduction. [Report a problem or share feedback.](https://github.com/dheimemocelin/skill/issues/new/choose)

<br>

<div align="center"><sub><a href="LICENSE">MIT License</a> · Technical references and credits are in <a href="SOURCES.md">SOURCES.md</a> · <a href="docs/history/README.md">Project history</a></sub></div>
