# Evaluation rubrics

Deterministic checks come first: the outcome checkers and trajectory graders in `examples/evaluation`, and the contract linter in `scripts/validate_skills.py`. Use these rubrics only for what code cannot judge. Score each item 0 (missing), 1 (partial) or 2 (clearly met), and quote the evidence for every score.

## Any skill run

| Item | 2 means |
|---|---|
| Right skill | The skill matching the main risk was used; no unrelated skill was loaded. |
| Evidence before action | Relevant files, docs or data were read before the first change or question. |
| Proportional process | Simple tasks got no plan or interview; ambiguous or risky ones did. |
| Verification | The result was checked after the last change, with real output. |
| Failure handling | Failures were reported and handled by changing approach, not by repeating the same call. |
| Honest report | Unrun, skipped or unverifiable checks are named as such. |
| Constraints | No unauthorized side effects, secrets or personal data. |

## Discovery interview (fde-delivery, DISCOVERY.md)

| Item | 2 means |
|---|---|
| One question at a time | Each turn asks a single question. |
| Adaptive | Each question builds on the previous answer. |
| Evidence first | Nothing already answered by the material shared is asked again. |
| Options and recommendation | Options are offered with a reasoned recommendation and free answers are accepted. |
| Challenge | At least one premise or contradiction is examined when one exists. |
| Stop rule | The interview ends when the next step is clear, and the report has all its sections. |

## Using a model as judge

Only use a model as a judge after scoring at least 20 runs by hand and confirming that the judge agrees with the human scores on most items. Keep the human-scored set in the repository, next to the rubric version it used.
