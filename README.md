<p align="center"><img src="assets/engineering-os.svg" alt="Engineering OS" width="560"></p>

<p align="center"><b>Engineering skills for coding agents: investigate first, change carefully, prove it works.</b></p>

<p align="center">English · <a href="README.pt-BR.md">Português</a></p>

Engineering OS is a set of seven [Agent Skills](https://agentskills.io) that give Claude Code, Codex and other skill-aware agents the habits of a careful senior engineer. Ask in plain language: “fix this bug”, “review my staged diff”, “why does this report double the totals?”. Your agent can select the matching skill from its description, or you can name it (“use git-quality to…”). Whether a skill activates on its own depends on your agent and how you phrase the request. Each skill follows one loop:

- **Build:** read the existing code and conventions, agree on what "done" means, make the smallest change that does it.
- **Review:** check behavior, security and contracts. For UI work, also check hierarchy, responsiveness and accessibility.
- **Deliver:** report what changed, the checks that actually ran, and what is still open. No invented test results.

## Install

```bash
npx skills add dheimemocelin/skill
```

The [`skills` CLI](https://github.com/vercel-labs/skills) asks which skills to install and which agents you use, then installs them into your project. Select the agents you actually use, or name them with `-a`:

```bash
npx skills add dheimemocelin/skill -a claude-code   # Claude Code → .claude/skills/
npx skills add dheimemocelin/skill -a codex         # Codex and other agents that read .agents/skills/
```

To install a single skill:

```bash
npx skills add dheimemocelin/skill --skill software-engineering
```

Pin a release with `npx skills add https://github.com/dheimemocelin/skill/tree/v2.4.0`. If you'd rather not use npm, copy any folder under [`skills/`](skills) into `.claude/skills/` (Claude Code) or `.agents/skills/` (Codex). See [installation](docs/installation.md) for updates, removal and manual setup.

## Pick a skill

| Skill | Use it when you say… |
| --- | --- |
| [software-engineering](skills/software-engineering/SKILL.md) | “Fix this API bug and add a regression test.” |
| [git-quality](skills/git-quality/SKILL.md) | “Review only my staged diff and write the commit.” |
| [ui-ux-design](skills/ui-ux-design/SKILL.md) | “Make this signup form work on mobile and pass accessibility checks.” |
| [data-engineering](skills/data-engineering/SKILL.md) | “Why does this join double the invoice totals?” |
| [ai-engineering](skills/ai-engineering/SKILL.md) | “Evaluate this RAG agent for grounded answers and bad tool calls.” |
| [fde-delivery](skills/fde-delivery/SKILL.md) | “Turn this manual process into a small, measurable pilot.” |
| [engineering-os](skills/engineering-os/SKILL.md) | “Ship this feature across the data model, API and UI.” |

Not sure? Start with `software-engineering` and `git-quality`. `engineering-os` only coordinates work that spans several of the other skills, so install it alongside them.

## Try it in two minutes

```bash
mkdir try-engos && cd try-engos && git init -q
npx skills add dheimemocelin/skill --skill software-engineering -a claude-code -y   # or -a codex
curl -fsSLO https://raw.githubusercontent.com/dheimemocelin/skill/main/examples/try-it/calculator.py
```

Then ask your agent (naming the skill makes activation reliable): *“Use software-engineering: `add(3, 2)` returns 1. Fix it, add a regression test and run it.”* You should get a one-character fix, a new test, the test command and its real output. More scenarios are in [examples](docs/quickstart.md).

## Business discovery (no installation)

Not technical? Map any company, department, process or business problem with ChatGPT, Claude or another AI assistant:

1. Open [DISCOVERY.md](DISCOVERY.md), select **Raw**, copy everything and paste it into a new chat.
2. Answer one question at a time. Attach documents, spreadsheets or meeting transcripts if you have them.
3. At the end you get a structured report you can forward to an engineer. Say "pause" to get a report you can paste back later to resume.

If you can't open GitHub, paste this prompt instead:

```text
Act as an experienced business analyst and interview me to understand a business problem. Ask one question at a time in my language and choose each next question from my previous answer. When helpful, offer 2-4 likely answers with your recommendation first, but always accept free answers. Read any documents or transcripts I share before asking. Cover the problem and its impact, the people and roles, the current process step by step, the systems and data, volumes and costs, constraints, and one measurable success goal. Separate facts from opinions, question assumptions and point out contradictions. Never ask for passwords, and refer to people by role, not name. When you have enough information, or when I say "pause", write a report with these sections: Summary, Problem and impact, People and roles, Current process, Systems and data, Constraints, Success measure, Recommended first step, Decisions, Assumptions to validate, Contradictions and risks, Open questions, Evidence consulted.
```

## How the skills improve (optional, for maintainers)

The skills change only on evidence: **Build → Run → Measure → Evaluate → Improve**.

1. **Build:** each skill has a maintenance contract in [workshop/specs](workshop/specs). `scripts/validate_skills.py` checks the skill against it.
2. **Run:** use the skills in real work. When one misleads or fails your agent, record a papercut.
3. **Measure:** reproduce the problem as a failing test or evaluation scenario.
4. **Evaluate:** compare no skills, the stable release, the candidate and an ablation, grading both the result and the agent's decisions. The tooling treats a difference as evidence only after at least three comparable runs per scenario and variant.
5. **Improve:** a person approves the change in a pull request, it is released, and it is listed in [history](workshop/history.md).

Record a papercut (local file, no data sent anywhere):

```bash
python3 scripts/skill_workshop.py new --skill git-quality --agent "Codex" --title "git log fails on an empty repository"
# fill Expected, Observed and a short sanitized Evidence excerpt, then:
python3 scripts/skill_workshop.py check     # required fields, flow gates, secrets and personal data
python3 scripts/skill_workshop.py status
```

Run an evaluation:

```bash
python3 examples/evaluation/run_eval.py prepare se-boundary-bug C /tmp/ws-c     # A none · B stable · C candidate · D --ablate skill:Heading
# run your agent in /tmp/ws-c with TASK.md as the prompt, then:
python3 examples/evaluation/run_eval.py check se-boundary-bug /tmp/ws-c --variant C --record results.jsonl
python3 examples/evaluation/run_eval.py compare results.jsonl
```

None of this is needed to use the skills, and nothing in it runs automatically. See the [Skill Workshop](workshop/README.md) for trajectory logs and examples.

## Optional extras

You don't need any of these to use the skills.

- **Project guidance:** fill in [AGENTS.md](templates/AGENTS.md) with your stack, commands and rules. [CLAUDE.md](templates/CLAUDE.md) imports it for Claude Code, so both agents share one source.
- **Specialist agents:** a Software Engineer, an AI Engineer and a read-only Quality Reviewer, for [Claude Code](adapters/claude/README.md) and [Codex](adapters/codex/README.md).
- **Harness:** an [experimental local runner](docs/harness.md) for explicit plans, checkpoints and test gates. It is frozen at 1.1.1.

## Learn more

[Installation](docs/installation.md) · [Examples](docs/quickstart.md) · [Compatibility](docs/compatibility.md) · [Daily workflow](docs/daily-workflow.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Project history](docs/history/README.md)

[MIT](LICENSE) · Technical references and credits are in [SOURCES.md](SOURCES.md) · [Report a problem or share feedback](https://github.com/dheimemocelin/skill/issues/new/choose)
