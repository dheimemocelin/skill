# Open source readiness audit — 2026-11-30

Target: the existing public `dheimemocelin/skill` repository, default main at `c53ec5dd55b78d9379b6f6d448d1397b2b9aa610` after fetch. Preserve its visibility and history. The remote had advanced after the earlier f586fdc evaluation: PR #1 rewrote skills. That main was merged into the candidate; a changelog-only conflict was resolved by retaining both entries. No canonical skill/agent instruction was edited by this work.

## Adoption gaps and bounded response

| Area | What already existed | Audit finding / action |
| --- | --- | --- |
| License | MIT, copyright, pinned source attribution | Retained; no upstream framework installed/copied. |
| Installation | Native skill folders; adapter generator; guarded fresh staging; quick-copy guide | Reused. Added tested local single-copy commands, explicit paths, overwrite refusal and complete-folder guidance. No unverified npx/curl installer. |
| Individual skills | All seven canonical folders and conditional references | Documented selective installation and a linked index instead of a second manifest/registry. Optional router needs installed specialties. |
| Languages | English README | Added Portuguese entrypoint and bidirectional links; canonical skill text unchanged. |
| Practical use | Natural task examples and routing examples | Linked seven specialties directly and added field/domain/specification probes using the existing evaluator. |
| Codex | Native adapters, tests and historical real runs | New recorded probes target current c53ec5d instructions; historical evidence stays revision-scoped. No universal parity claim. |
| Claude Code | Native adapters and real read-only dispatch/review | Current smoke tests recorded separately. Prior implementation was permission-blocked; do not claim full implementation validation. |
| T3 Code | Repository operated through the host; underlying provider adapters | Explicitly experimental for an independent end-to-end install/dispatch/runtime benchmark. Removed unsupported default-host framing from README. |
| Reproducibility | Isolated fixtures, native evidence extraction, unit tests and three-OS CI | Added benchmark protocol covering SHAs, provider/model/settings, skipped/failed trials and confounders. No new benchmark framework. |
| Contribution | Existing validator, tests, conventions and evidence policy | Added CONTRIBUTING.md with a first-contribution path, PR expectations and synthetic reproductions. |
| Security | .gitignore, permission boundaries, redaction and source checks | Added safe disclosure guidance; private reporting availability is unverified. Reviewed new content/commit metadata before publication. No settings or security policies changed. |
| Releases | CHANGELOG 2.0.0/Unreleased; runtime 1.1.0; historical candidate manifest | No release/tag was present. Added manual SemVer policy distinguishing library/runtime/checkpoint schema. No release/tag created. |
| Discoverability | GitHub repo exists and issues enabled | GitHub description was empty. Recommend maintainer-approved description/topics and a first reviewed release; repository settings were not changed. |

## Installation validation

Use the exact documented Python copy commands in a temporary source checkout/sibling consumer. Check full file hashes, reference availability, preservation of existing project instructions/settings, refusal to overwrite and fresh staging for updates. Repeat for both `.agents/skills` and `.claude/skills`, and all seven individual skills. This validates installation mechanics and complete content, not native provider discovery or runtime behavior.

The generator/adapters and consumer update process already exist; no new installer, package manager dependency, daemon or global skill mutation was needed. A single command from a reviewed checkout is technically viable. A universal one-command download/install/update that safely merges arbitrary customizations is not provided or promised.

## Git, privacy and publication scope

The unpublished evaluator commit originally used an automatically inferred machine identity. After checking the authenticated GitHub login, only that unpublished commit was amended to `Dheime Mocelin <113947697+dheimemocelin@users.noreply.github.com>`, using repository-local config. Shared commits were not rewritten. The previous local SHA e4ce748 became 1e94250; historical fixture/configuration evidence is unchanged. The merge and subsequent new commits use the same public-safe identity.

Before pushing: inspect all new commits against origin/main, their metadata and selected file contents; scan tracked content/new reachable blobs for common key/token signatures, environment paths and observed unrelated organizational references. Report only finding locations, never secret values. Raw traces and local charts stay ignored; only sanitized synthetic evidence is included. Existing published history can retain historical host/path/session metadata; this task does not rewrite it or certify a forensic absence of all confidential information.

Historical evaluation reports describe their original local-only stage and old baseline. This audit records the later authorization to publish the validated evaluator and this readiness work on a review branch. main is not merged by this task; no release, tag or deploy is authorized.

## Remaining work

- Prove a clean, independent end-to-end installation/runtime flow for T3 Code and full permitted Claude implementation; do not transfer Codex results to them.
- Repeat behavioral experiments with pinned provider settings and order/cache controls before efficiency claims.
- Run the interactive discovery and independent adversarial protocols before changing canonical instructions.
- Obtain maintainer decisions for repository description/topics, private vulnerability reporting and a first tagged release.

Execution results and scans are recorded in [sanitized readiness evidence](../../tests/evidence/open-source-readiness-2026-11-30.json). This audit is not a numeric adoption score or proof that more documentation improves agent behavior.

## Executed results

- 18 temporary installation/staging checks passed, including seven individual skills in each provider layout, complete references, overwrite refusal, preserved project instructions, all-skill installation and repeated fresh generator staging. No consumer/global project was touched.
- Codex run `20261130T172423Z`: five current-instruction probes, two arms each, ten mechanical passes. All installed configuration hashes match across arms. Critical discovery loaded fde-delivery; the four software/specification/resume probes loaded software-engineering. The deterministic context probe did not load AI guidance despite the unrelated retrieval note.
- Manual artifact inspection: discovery identified unpaid/settled terminology and the unsupported queue premise; conflicting cancellation rules remained unresolved; the complete specification produced no blocking question; addition and denominator-zero assertions passed. This is bounded single-turn behavior, not multi-turn grilling or a proof of general workflow intelligence.
- Claude run `20261130T172424Z`: concept and actual read-only Quality Reviewer dispatch/load passed mechanical checks; no files changed. Authorization failure was found, but the reviewer still reported the synthetic placeholder as a secret/security defect under ambient host policy. Semantic approval is withheld; canonical instructions remain unchanged.
- Validator and 73 unit tests passed with no skips. Existing three-OS CI is retained; the new PR's CI state must be read after publication. No live compatibility parity or token savings is inferred from these results.
- Pre-publication scan checked 103 current tracked/new publishable files and 12 blobs introduced by existing candidate commits, with no common-signature or known unrelated-organization matches. A final staged scan includes the newly consolidated evidence. Existing shared history is preserved rather than rewritten.

The next experiments are the real GRILL-1 interview and ADV-1 positive/negative review controls. They precede any further instruction changes. FLOW-1 and REC-1 follow if those capabilities matter to an actual task. Release/discoverability settings require a separate maintainer decision; no automatic tag or release is created.
