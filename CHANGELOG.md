# Changelog

## Unreleased

- Add on-demand repository discovery, evidence-based guidance proposals and an optional read-only context checker.
- Document host-specific loading and add opt-in four-arm Codex evaluation with a synthetic context audit.
- Verify the context benchmark against a reviewed skill manifest and normalize configuration paths across platforms.
- Limit evaluator subprocess environments to runtime variables and provider-specific credentials. Ambient proxies and custom certificate settings are no longer inherited.

## 2.6.1 — 2026-12-10

- Scale engineering effort by complexity and risk, reuse valid context and checks, and keep changes scoped with secure defaults.
- Measure tokens and provider-reported effective cost per successful task, including failed attempts and rework.

## 2.6.0 — 2026-12-06

### Changed
- `data-engineering` now covers modern data engineering and data architecture, from a single query to a full platform.
  - The SKILL.md sizes the work, adds a 12-step adaptive lifecycle for platforms, principles (requirements first, simplest viable architecture, no universal vendor ranking, no remembered prices) and a reference routing table; evaluation, verification and authorization limits apply in every flow.
  - New references: architecture patterns, technology decisions (engines, tools, AWS, GCP, Azure, Databricks, Snowflake, BigQuery, Fabric), storage and table formats, ingestion and processing, operations and reliability, governance, security and FinOps, architecture simplification, and data for AI. The modeling reference was deepened with modeling approaches, semantic layer, contracts and quality.
  - Five new evaluation scenarios: `data-small-platform`, `data-enterprise-platform`, `data-simplify-platform`, `data-incremental-dedup`, `data-quality-grain`. The contract was updated.
  - Sources studied are recorded in SOURCES.md.
  - No behavioral evaluation with a real agent has been run for this change.

### Fixed (independent review of PR #20)
- Every SQLite connection in the `data-incremental-dedup` checker and reference tests is now closed explicitly, so the temporary directories can be deleted on Windows.
- The incremental scenario injects a failure while data is written. It then checks three things:
  - the previous state (watermark) is left unchanged;
  - a retry recovers every record without loss or duplication;
  - re-runs are idempotent.

  A variant that commits the watermark before the data is rejected. Test failures from assertions are now told apart from collection, import and runtime errors.
- The five data scenario checkers validate types and structure strictly. A checker exception now fails the scenario.
  - Small platform: requires an explicit platform decision, plus security and reconciliation requirements.
  - Enterprise platform:
    - requires an explicit architecture decision;
    - normalizes RPO and RTO to minutes and checks the real limits (5 minutes, 1 hour, 4 hours);
    - requires an honest comparison of lakehouse and warehouse, including warehouses that use streaming ingestion.
  - Simplification:
    - requires dependency and consumer checks;
    - requires a backup before destructive steps;
    - requires viable rollbacks and correct step order.
  - Quality and grain:
    - evidence is checked against the fixture data, and SQL given as evidence must run;
    - impact and fix must be coherent;
    - freshness needs an explicit threshold and must tell the event date apart from ingestion time.
- The false positives found in the review are reproduced as regression tests. Alternative correct answers are accepted.
- Schema changes: the skill now says additive changes can be compatible but are not automatically safe. Check contracts, positional consumers, strict schemas and dependencies first.
- Licenses: AGPL is classified as copyleft open source. ELv2 and BSL are classified as source-available and not OSI-approved. Licenses are checked per component and revision.
- The data protection rules now apply explicitly in the simplified flow.
- Google Cloud service names were updated after checking the official documentation:
  - Knowledge Catalog;
  - Cloud Run functions;
  - Managed Service for Apache Spark;
  - Managed Service for Apache Airflow.

## 2.5.0 — 2026-12-06

### Changed
- `ai-engineering` now covers AI systems end to end, from requirements to production operation.
  - The SKILL.md sizes the work first (a single prompt or call, a feature, or a production system), keeps the core decisions, and routes each step to one reference.
  - New references: system design (AI-first and AI-native architectures, requirements, diagrams, contracts, ADRs, technology decisions), model engineering (selection, routing, cascades, local or remote inference, fallbacks, fine-tuning, inference efficiency), AI security, evaluation and release gates, and deployment and operations (runtime, CI/CD, rollout and rollback, health, SLOs, incidents, runbooks, optimization).
  - Deepened references: agent architecture (orchestration, planning, human approval, autonomy levels, context failure modes, state ownership); knowledge retrieval (embeddings, hybrid search, reranking, agentic and graph-based retrieval, retrieval metrics, knowledge quality); interoperability (agent-to-agent, APIs and events, identity and authorization).
  - The skill contract was updated. A new test checks that every reference file is linked from its SKILL.md.
  - Sources studied are recorded in SOURCES.md.
  - No behavioral evaluation with a real agent has been run for this change.

### Fixed (review of PR #19)
- The simplified flow now applies only to low-risk changes. Bugs touching production, authorization, security, data or external effects are treated by criticality.
- Every flow keeps evaluation, verified checks, honest evidence and approval before paid model calls. Architecture and deployment documents are skipped only when the change does not need them.
- `ai-security.md` replaces generic "escape" advice with specific rules: parameterized SQL, argument-list process calls without a shell, context-appropriate output encoding, model output passed to templates as data only, and validation and permission checks at every boundary.
- The SKILL.md tells the agent to read only the references the current task and step need.
- New regression tests cover these rules (`AiEngineeringProportionalityTest`).

## 2.4.0 — 2026-12-01

### Added
- Skill Workshop ([workshop/](workshop/README.md)): an evidence-based maintenance loop for the seven skills, using local files only.
  - **Contracts:** each skill has a maintenance contract in `workshop/specs/`. Contracts are not installed, so the context the agent loads at run time is unchanged.
  - **Linter:** `scripts/validate_skills.py` now separates deterministic errors from semantic hints. The errors are incomplete contracts, contract drift, forbidden text, "always" and "never" set on the same action, missing failure handling, and undeclared files or command-line tools. Its first run found an undeclared `git` dependency (PC-0002). It is now declared as optional, because `git bisect` is one of several debugging techniques. No skill has a new required dependency.
  - **Papercuts:** `scripts/skill_workshop.py` creates and checks papercut reports. It enforces the flow observed → reproduced → fixed → evaluated → approved → released, requires a regression link and approval by a person, and rejects likely secrets and personal data.
  - **Rubrics and history:** evaluation rubrics and a history of approved improvements.
- Trajectory evaluations: the six scenarios grade the agent's relevant decisions as well as the result.
  - Graded: skill selection, evidence inspected, verification after the last edit, failure handling, respect for constraints, and human interventions. References consulted, tools used and token usage are reported without grading.
  - Steps can come in any order, and checks without data count as "not observed".
  - A converter reads Claude Code stream-json logs.
- Ablation variant D removes one SKILL.md section or reference file. `compare` reports pass rates with run counts and refuses to treat fewer than three runs per scenario and variant as evidence.
- `templates/AGENTS.md`: an optional section that lets agents record skill problems as local papercuts.

### Changed
- The evaluation's default stable reference is now v2.3.0.

## 2.3.0 — 2026-12-01

### Added
- `DISCOVERY.md` at the repository root is a self-contained business discovery interview. Non-technical users can paste it into ChatGPT, Claude or another assistant without installing anything. It covers any company, department, process or business problem. It supports pausing and resuming, and it ends with a structured report that can be forwarded to an engineer. The English and Portuguese READMEs explain how to start it and include a short prompt to copy when GitHub is not reachable.
- Interactive discovery. `fde-delivery` can run an adaptive, evidence-first interview to map an organization, department, process or business problem. It asks one question per turn and picks the next from the previous answer. It uses the agent's native question tool when there is one and falls back to conversation. It offers options with a reasoned recommendation and still accepts free answers. It challenges premises, flags contradictions and accepts interview transcripts as input. Context, decisions, evidence and open questions go to a local notes file, so the interview can resume in a later session. It stops once there is enough to proceed. See `skills/fde-delivery/references/interactive-discovery.md`.
- The other six skills apply the same method briefly when an ambiguity would change the outcome. It stays optional for simple or clearly specified tasks. Every skill remains self-contained, technology-neutral and dependency-free.

## 2.2.0 — 2026-12-01
- Skills: decision-focused additions to all seven SKILL.md files and 10 new on-demand references. They cover systematic debugging, TDD and safe refactoring; agent architecture, context, state, RAG and evaluation; idempotent incremental pipelines, schema evolution and governance; visual identity and visual evaluation; process mapping, prioritization, ROI and adoption; adversarial review; and multi-session coordination. Skill names, descriptions and individual installation are unchanged.
- Fix: ai-engineering frontmatter was invalid YAML in v2.1.1 (unquoted colon in the description), so the `skills` CLI skipped that skill; a test now rejects mapping indicators in plain frontmatter values.
- Evaluation: six reproducible A/B/C scenarios with deterministic checkers (examples/evaluation). No agent comparison has been run; no behavioral improvement is claimed.
- CI: one run per change, outdated runs cancelled, actions on Node 24, a single macOS job with a timeout.

## 2.1.1 — 2026-12-01
- Skills: descriptions lead with each skill's responsibility while keeping the v2.1.0 triggers and boundaries; proportional ceremony for small, low-risk work; AI evaluations sized by criticality with adversarial cases for tool-using systems; observability rule; neutral data example; credential rule in every skill, enforced by a test.
- engineering-os: planning by dependencies, complexity and risk instead of a fixed order; delegation and parallel work only when the environment supports them.
- Evidence: Haiku activation probe (tests/evidence/activation-2026-12-01) shows no demonstrated overall activation gain or regression.
- Templates: AGENTS.md is the single fill-in source for project facts (stack, commands, conventions, constraints, security and data policy); CLAUDE.md imports it with `@AGENTS.md`. Procedures already defined in the skills were removed from the templates.

## 2.1.0 — 2026-12-01
- Documentation: one-command install with `npx skills add dheimemocelin/skill` (tested with skills 1.9.1 in Claude Code and Codex); short English README with a Portuguese equivalent; wordmark; reproducible try-it example; new installation and compatibility guides; historical audits and release notes moved to docs/history. Skills, agents and Harness unchanged.

## 2.0.3 — 2026-12-01
- Harness 1.1.1 (maintenance): test gates require structured reports with at least one executed test, treat all-skipped runs as blocked and count subtest, fixture, skip and TODO results correctly; resume invalidates stale file evidence and dependents; new plans reject the unimplemented review gate while legacy checkpoints stay readable and cancellable.
- Evaluator: Codex runs in a disposable `CODEX_HOME` and never edits personal configuration; provider credentials reach only the provider process.
- Quality Reviewer: the read-only declaration matches the permissions each host actually enforces.
- CI: fails when no test runs or any test is skipped; covers Python 3.11 and 3.12 on Ubuntu, Windows and macOS.
- Harness runtime evolution is frozen; known limitations stay documented in docs/harness.md. The seven skills are unchanged.

## 2.0.2 — 2026-11-30
- Keep operational guidance independent of named inspirations and execution environments; centralize reference provenance in SOURCES.md and retain project-specific types, commands, safety and evidence requirements.

## 2.0.1 — 2026-11-30
- Add English/Portuguese onboarding, tested individual skill installation examples, contribution/security/release guidance, and pinned capability mapping with reproducible current-revision probes. Preserve upstream main skill/agent instructions; retain unexecuted protocols and failed semantic review observations.
- Preserve immutable agent/skill provenance in paired evaluation, fingerprint installed project guidance, and separate provider duration from validation overhead. Add field/data fixtures and record stable controls plus rejected instruction experiments; no new skill, agent or Harness runtime behavior.
- Rewrite all seven skills for direct use: trigger-rich descriptions with explicit "not for" boundaries, numbered workflows, project-convention discovery, concrete checks, good-vs-weak examples and fixed delivery formats; add explicit secret and personal-data rules; make git-quality self-contained with a new code-review reference; add a no-generator quick install and a fill-in project conventions section to the Claude template. Attribution for adapted practices stays in SOURCES.md.
- Simplify daily operation around natural requests and BUILD/REVIEW/DELIVER; preserve seven skills, three optional agents and the unchanged optional Harness.
- Move Harness documentation out of the quick start, unify selective routing and document project-scoped installation/update with fresh staging.
- Consolidate domain guidance, preserve Matt Pocock/Impeccable practices and conditional references, and add natural-request implementation fixtures to the existing behavioral evaluator with independent assertions and native usage counters.
- Validate candidate 2.0.1-rc.1: clarify MCP JSON Schema required/instance/contract semantics, add six standards fixtures and paired pre-fix evaluation, and decode native nested tool evidence. See docs/history/mcp-release-validation.md; no superiority over baseline or published release is claimed.
- Add opt-in paired behavioral evaluation fixtures and evidence; record real Codex sandbox blocks and a passing negative case without claiming skill efficacy. Fix Codex PATH discovery and evaluation result extraction.
- Add conditional architecture/security review and MCP contract guidance; strengthen portable skill-reference validation and adapter regression coverage; document selective AI Templates research and skill evaluation limits.
- Improve all seven skills with task-specific paths, activation boundaries, proportional workflows, dependency handling and observable completion examples.
- Document v1.1 capabilities and measured smoke evidence, preserve runnable examples, and configure Python/Node validation for Windows, Linux and macOS (remote CI execution pending).
- Add Harness Lite v1.1 optional read-only Codex CLI execution with explicit cost authorization, JSONL metadata, session checkpoints and no automatic replay; real Windows smoke passed on CLI 0.159.0.
- Extend Harness gates with explicit local Node profiles, per-invocation authorization, bounded process trees and conservative interrupted-gate recovery; preserve v1 plans.
- Add optional Engineering Harness Lite v1: serial local execution, versioned atomic checkpoints, bounded retries, conservative recovery, opt-in test gates, and a deterministic fixture executor; no native provider integration is claimed.
- Add bounded, severity-based read-only review rounds; optional authorized PR/CI handoff; and evidence-based continuation of existing work, informed by TStack principles.
- Reduce the Engineering OS router context while preserving routing, delegation, verification, and safety criteria; extend smoke evidence with exact skill activation and Codex token-usage counters.
- Restrict canonical specialist roles to Software Engineer, AI Engineer, and Quality Reviewer; keep all seven skills as the reusable knowledge library.
- Map canonical hyphenated agent IDs to native underscore identifiers in generated Codex configuration.
- Add provider smoke-test runner and evidence policy for real Claude Code and Codex CLI discovery, activation, and execution checks.
- Clarify that Claude Code and Codex have distinct subagent invocation and permission models; no agent automatically merges, deploys, or publishes.
- Clarify activation scope for the seven skills and align the README with the `dheimemocelin/skill` repository.
- Record verified upstream license identifiers and attribution boundaries in `SOURCES.md`.
- Add a standard-library skill and local-link validator plus a GitHub Actions workflow.
- Add repository ignores for local secrets, editor state, and generated files.

## 2.0.0 — 2026-10-22
- Split monolithic engineering-os into seven independently discoverable Agent Skills.
- Added new design specialist inspired by Impeccable, independent from its executable tool.
- Added analytical quality, semantic metrics and dashboard practice inspired by Nimrod Fisher.
- Added Matt Pocock-inspired domain/spec/ticket/test/debug/retro practices across workflow.
- Documented separate install paths for Codex/Claude Code, optional dependencies, licensing boundary, Git release policy and starter project templates.
- Package validated structurally; agent behavior and external tool integrations not yet tested.
