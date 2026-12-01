# Activation probe — Phase 3 (2026-12-01)

**What was measured:** whether a single-turn Claude Code session (Haiku, `claude-haiku-4-5`) calls the Skill tool for the expected Engineering OS skill. The prompts never name a skill.

**Setup:**
- Claude Code 2.1.331, `--setting-sources project`, `--strict-mcp-config`, `--tools Skill`, `--max-turns 1`.
- Within a run, every case uses the same project path so the prompt cache applies.
- Cases: [cases.json](cases.json). Runner: [run_activation.py](run_activation.py). Raw results: [results.jsonl](results.jsonl), kept as originally recorded.
- After the run, the runner was revised to use a temporary directory unique to each run. Only that directory is ever removed. The recorded results come from the earlier version (commit bb823ad), which reused one fixed path.

**Variants:**
- **Baseline:** skills from tag v2.1.0.
- **Candidate:** skills from branch `refactor/phase3-skills` (059a7b3, before the review fixes), with `engineering-os` from branch `refactor/phase3-engineering-os` (75402e1, before the review fixes). The review fixes were not re-evaluated, because no further paid calls were authorized.

Both variants used the same model, configuration, cases and classification. The baseline ran before any instruction change.

## Coverage

- **Cataloged:** 20 cases in cases.json.
- **Executed:** 14 per variant, 1 run each.
- **Not executed:** 6. Four (neg-chat, simple-typo, amb-improve, multi-ai-feature) were dropped before the baseline to fit the budget. Two (near-dashboard, near-mcp) were stopped by the budget guard.

## Results (14 executed cases per variant)

| Verdict | Baseline | Candidate |
| --- | --- | --- |
| Correct activation | 2 (pos-eos, simple-rename) | 2 (multi-resume, simple-rename) |
| Correct negative | 2 | 2 |
| Incorrect activation | 4 (pos-se→engineering-os, pos-git, multi-resume→ai-engineering, near-review-code) | 2 (pos-git, near-review-code) |
| Expected skill not activated | 6 | 8 |
| Unnecessary activation on negatives | 0 | 0 |
| Insufficient visibility | 0 | 0 |

| Measure | Baseline | Candidate |
| --- | --- | --- |
| Cost (USD) | 0.1822 | 0.1749 |
| Input tokens, total | 164,076 | 164,083 |
| Output tokens, total | 5,468 | 4,746 |
| Duration, total (s) | 121.7 | 105.1 |

Total spend for the Phase 3 evaluation: USD 0.4600 for the probe (two pilots, baseline and candidate) plus USD 0.0012 for the template import check, USD 0.4612 in all (limit 0.50).

## Interpretation

**No overall gain or regression in activation is demonstrated, and no token or time saving is shown.** The probe is too small and too noisy to support either conclusion.
- With 14 cases and one run, the differences (incorrect 4 → 2, not activated 6 → 8) cannot be separated from noise; run-to-run variation was not measured.
- Individual cases moved in both directions. **pos-eos:** baseline activated `engineering-os`, candidate did not. **multi-resume:** baseline picked `ai-engineering`, candidate picked `engineering-os`. Single runs cannot separate these changes from noise.
- The cost, token and duration differences are small and unreplicated, so they show no saving.
- The host's own built-in skills (`run`, `code-review`, `claude-api`) were available in both variants and were often chosen instead. This competition affects both variants equally but depresses activation of project skills.
- In the review cases, both variants combined `engineering-os` with the host's `code-review` instead of `git-quality`.

## Limitations

- The budget allowed no repetitions and no order alternation. The baseline ran first.
- One turn measures discovery only. Answer quality, need for human intervention and reference loading were not evaluated.
- Results apply to Haiku in Claude Code 2.1.331 only. Do not generalize them to other models or hosts.
- The static description test in `tests/test_skill_references.py` checks safety rules. It is not evidence of activation.
