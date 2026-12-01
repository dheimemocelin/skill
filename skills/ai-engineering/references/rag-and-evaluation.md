# RAG, evaluation and observability

Read when building or debugging retrieval, or when designing evaluations, tracing and cost controls.

## RAG pipeline decisions

1. **Ingestion:** parse by document structure (headings, sections, tables). Keep source ID, version, access control list and timestamps on every chunk.
2. **Chunking:** size chunks to a self-contained answer unit and keep the heading path as context. Re-measure retrieval after changing the size.
3. **Retrieval:** combine lexical and vector search when exact terms (codes, names, IDs) matter. Filter by the user's permissions *before* ranking. Rerank when the top results are noisy.
4. **Generation:** answer only from the retrieved evidence, cite source IDs, and say "not found" when the evidence is insufficient.
5. **Freshness:** re-index on source change, and delete removed or revoked documents from the index.

**Agentic RAG** lets the model reformulate queries, search iteratively or choose among sources. Use it when single-shot retrieval fails on multi-hop or ambiguous questions in the evals. Bound the number of searches.

## Debug by stage

Measure retrieval separately from generation. If the right chunk is not among the top results, fix ingestion, chunking or the query. If it is, but the answer is wrong, fix the prompt, the context order or the model.

| Metric | Measures |
|---|---|
| Recall@k / hit rate | Whether the right evidence is retrieved |
| Groundedness | Whether every claim is supported by the cited evidence |
| Citation accuracy | Whether citations point to supporting text |
| Answer correctness | Whether the answer matches the expected one |
| Refusal accuracy | Whether the system says "not found" when it should, and only then |

## Evaluation practice

- Version a dataset of cases with expected outcomes, tagged by type (typical, edge, adversarial, out of scope).
- Prefer deterministic checks (exact match, schema validity, correct tool and arguments). Use a model as judge only with a written rubric, calibrated against human labels on a sample.
- Compare variants on the same cases, report per-case differences, and repeat runs when outputs vary. Small samples cannot show small improvements.
- Gate releases on the critical cases (safety, authorization, money) rather than on the average score.
- Evaluate agents on the trajectory (tools chosen, steps, side effects) as well as on the final answer.

## Observability

Per request, record a trace ID, prompt and model version, the retrieved source IDs, tool calls with arguments and results (redacted), tokens, latency per step, cost, errors and the user feedback signal. Personal data is masked or excluded. Without traces, production failures cannot be reproduced.

## Latency and cost levers

In order: shorter context, prompt caching for stable prefixes, a smaller model for easy steps (routing), fewer agent steps, parallel independent calls, and streaming for perceived latency. Measure before and after each change; never trade away a critical-case eval.
