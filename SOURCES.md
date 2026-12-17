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

## AI engineering references — end-to-end evolution (2026-12-06)

The ai-engineering skill's system design, model engineering, agent architecture, retrieval, interoperability, security, evaluation, deployment and operations references were written independently. The following public repositories were studied, at the pinned revisions below, for transferable engineering principles:

| Repository | Revision | License |
|---|---|---|
| [aws-samples/sample-ai-agent-architectures-agentcore](https://github.com/aws-samples/sample-ai-agent-architectures-agentcore/tree/482e776ad554d42de32dd5c49faa0a99d62e505e) | `482e776` | MIT-0 |
| [aws-samples/sample-agentic-platform](https://github.com/aws-samples/sample-agentic-platform/tree/d94cc2fe58f530e47a1c51e032fa30f269690198) | `d94cc2f` | MIT-0 |
| [aws-samples/sample-agentic-ai-acceleration-patterns](https://github.com/aws-samples/sample-agentic-ai-acceleration-patterns/tree/8e31c13b90a51bda48d9cd3cb1324df57a51000f) | `8e31c13` | MIT-0 |
| [Azure/agentops](https://github.com/Azure/agentops/tree/0f2173d03a63c73b9cf4a4d9978136cc5dec2909) | `0f2173d` | MIT |
| [muratcankoylan/agent-skills-for-context-engineering](https://github.com/muratcankoylan/agent-skills-for-context-engineering/tree/9f062cad10b9d2d46c0aa4206b025be6bb5a85b1) | `9f062ca` | MIT |
| [Orchestra-Research/AI-research-SKILLs](https://github.com/Orchestra-Research/AI-research-SKILLs/tree/773a52944ba4747a18bd4ae9ade53fff041adcbc) | `773a529` | MIT |
| [itsdecodingai/llm-twin-course](https://github.com/itsdecodingai/llm-twin-course/tree/04e12f374f7f4a42bf6b848f8e99b89364fa23a6) | `04e12f3` | MIT |
| [GokuMohandas/Made-With-ML](https://github.com/GokuMohandas/Made-With-ML/tree/3361aeb8ddfc2affdba9f545c978c38c85cee764) | `3361aeb` | MIT |
| [openai/openai-agents-python](https://github.com/openai/openai-agents-python/tree/a63c6112882b1c6d9bee9a74b057208d6dd10d92) | `a63c611` | MIT |
| [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners/tree/aab2f40139c776699a2f46961ac99c8438c3c184) | `aab2f40` | MIT |

Principles that informed the references, in summary:
- workflow-first design with agents only when needed;
- code versus model orchestration, and manager versus handoff patterns;
- staged tool approval with re-checks and call-ID deduplication;
- a single owner for conversation state, and versioned run state;
- tenant identity taken only from verified claims, workload identity, and narrowed short-lived credentials;
- per-tenant metering and limits, and a uniform invoke and health interface;
- context failure modes and their fixes, and a memory escalation path;
- hybrid retrieval, metadata filters, reranking, and re-indexing as a migration;
- behavioral (invariance and directional) tests and judge calibration;
- release gates kept in the repository, with distinct exit codes;
- production readiness reviews, and traces turned into regression cases;
- parameter-efficient fine-tuning and choosing quantization by target hardware.

No code, skill text or documentation from these repositories is copied. No vendor SDK, service or framework is required, and project names are not used as the skill's identity. Practices that were rejected:
- autonomous "never stop" loops;
- automatic external notifications;
- vendor-specific wiring.

## Data engineering references — modern data engineering and architecture (2026-12-06)

The data-engineering skill's references (architecture patterns, technology decisions, storage and table formats, ingestion and processing, modeling and quality, operations, governance and FinOps, simplification, data for AI) were written independently. No text or code was copied. The following public repositories were studied at the revisions below for transferable principles and current product facts:

| Repository | Revision | License |
|---|---|---|
| DataTalksClub/data-engineering-zoomcamp | `1ca0d38` | none declared |
| DataExpert-io/data-engineer-handbook | `4dde44a` | none declared |
| vaquarkhan/data-engineering-agent-skills | `421ef57` | MIT |
| aws/modern-data-architecture-accelerator | `9c43ef5` | Apache-2.0 |
| GoogleCloudPlatform lakehouse-solutions | `ff3a727` | Apache-2.0 |
| MicrosoftDocs/fabric-docs | `41f3b49` | CC-BY-4.0 |
| databricks-demos/dbdemos | `5ae6661` | custom (NOASSERTION) |
| databricks/tmm | `e5648aa` | custom (NOASSERTION) |
| Snowflake-Labs/sfquickstarts | `8c4c689` | Apache-2.0 |
| apache/iceberg, apache/hudi, apache/spark, apache/flink, apache/kafka, apache/airflow | `bdeb362`, `4d598a4`, `94dacb0`, `b285dbd`, `d0f8e2d`, `3f4e815` | Apache-2.0 |
| delta-io/delta, trinodb/trino, debezium/debezium, dagster-io/dagster, dlt-hub/dlt | `4245faf`, `2cdf802`, `6066432`, `89e61af`, `80f4ddc` | Apache-2.0 |
| dbt-labs/dbt-core | `601a185` | Apache-2.0 (the main branch is a rewrite whose binary has a separate license) |
| duckdb/duckdb, pola-rs/polars | `c3285b7`, `bb50785` | MIT |
| airbytehq/airbyte | `128c721` | ELv2 (source-available) |
| OpenLineage/OpenLineage, bitol-io/open-data-contract-standard | `eb23133`, `7c7597e` | Apache-2.0 |
| open-metadata/OpenMetadata, datahub-project/datahub | `15fca86`, `b7e4a30` | Apache-2.0 |
| great-expectations/great_expectations (now redirects to fivetran/great_expectations) | `e08d1a8` | Apache-2.0 |
| elementary-data/elementary | `7fd966a` | Apache-2.0 |
| sodadata/soda-core | not pinned | ELv2 (source-available) |
| prometheus/prometheus, open-telemetry/opentelemetry-collector | `c50088f`, `9768c4a` | Apache-2.0 |
| grafana/grafana | `d28dade` | AGPL-3.0-only |
| DataDog/integrations-core | `873c681` | BSD-3-Clause |
| GoogleCloudPlatform/bigquery-utils, GoogleCloudPlatform/DataflowTemplates, aws/aws-cdk | `d5bde4f`, `ebee63d`, `60c3527` | Apache-2.0 |
| awslabs/aws-glue-libs | `0af215e` | Amazon Software License |

Unavailable: MicrosoftDocs/architecture-center (404 through the GitHub API) and the OpenMetadata/OpenMetadata path (404; the project lives at open-metadata/OpenMetadata).

Google Cloud names were checked on docs.cloud.google.com on 2026-12-06:
- "Dataplex Universal Catalog has evolved to Knowledge Catalog" (dataplex/docs/introduction).
- Cloud Run functions (functions/docs/concepts/overview).
- "Managed Service for Apache Spark serverless" (dataproc-serverless/docs/overview).
- "Managed Service for Apache Airflow" appears only as the Composer page title, because the page body could not be read.

Not verified, and therefore not stated as facts in the references:
- whether Azure Synapse is retired;
- which of DataZone or SageMaker Unified Studio AWS recommends for new work.

License classes are recorded per component and revision: AGPL-3.0 (Grafana) is OSI-approved copyleft open source, while ELv2 (Airbyte, Soda Core) is source-available and not OSI-approved. Prices are never stated; the references point to official pricing pages and calculators. The "Lia" simplification lessons come only from the user's description.

## Project Context Engineering

Reviewed 2026-12-15. [AGENTS.md](https://agents.md/) and its [repository](https://github.com/agentsmd/agents.md) inform project guidance. [Agent Skills](https://agentskills.io/specification) informs portable packaging and progressive disclosure. See the [host matrix](docs/compatibility.md#project-guidance-by-host) for discovery sources and limits, plus [Codex skills](https://developers.openai.com/codex/skills/), [Codex permissions](https://developers.openai.com/codex/permissions/), [Claude skills](https://code.claude.com/docs/en/skills) and [Claude permissions](https://code.claude.com/docs/en/permissions).

[Gloaguen et al., Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) motivates measuring task quality and cost separately and testing minimal guidance. Its findings are not measurements of Engineering OS. Evidence labels, eos comments, checker thresholds and the factorial pilot are local designs.
