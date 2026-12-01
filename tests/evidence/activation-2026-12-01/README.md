# Activation probe — Phase 3 (2026-12-01)

**What was measured:** whether a single-turn Claude Code session (Haiku, `claude-haiku-4-5`) calls the Skill tool for the expected Engineering OS skill. The prompts never name a skill.

**Setup:**
- Claude Code 2.1.331, `--setting-sources project`, `--strict-mcp-config`, `--tools Skill`, `--max-turns 1`.
- The same fixed project path is used for every case so the prompt cache applies.
- Cases: [cases.json](cases.json). Runner: [run_activation.py](run_activation.py). Raw results: [results.jsonl](results.jsonl).

**Variants:**
- **Baseline:** skills from tag v2.1.0.
- **Candidate:** skills from branch `refactor/phase3-skills` (059a7b3), with `engineering-os` from branch `refactor/phase3-engineering-os` (75402e1).

Both variants used the same model, configuration, cases and classification. The baseline ran before any instruction change.

## Results (14 cases, 1 run each)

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

Total project spend, including two pilots and the template import check: USD 0.4600 + 0.0012 (limit 0.50).

## Interpretation

**No behavioral improvement is established.** The probe is too small and too noisy to support one.
- With 14 cases and one run, the difference (incorrect 4 → 2, not activated 6 → 8) is within run-to-run variation.
- **pos-eos regressed:** baseline activated `engineering-os`, candidate did not.
- **multi-resume improved:** baseline picked `ai-engineering`, candidate picked `engineering-os`.
- The host's own built-in skills (`run`, `code-review`, `claude-api`) were available in both variants and were often chosen instead. This competition affects both variants equally but depresses activation of project skills.
- In the review cases, both variants combined `engineering-os` with the host's `code-review` instead of `git-quality`.

## Limitations

- The budget allowed no repetitions and no order alternation. The baseline ran first; two of the 16 planned cases (near-dashboard, near-mcp) were not run.
- One turn measures discovery only. Answer quality, need for human intervention and reference loading were not evaluated.
- Results apply to Haiku in Claude Code 2.1.331 only. Do not generalize them to other models or hosts.
- The static description test in `tests/test_skill_references.py` checks safety rules. It is not evidence of activation.
