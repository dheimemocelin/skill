# Knowledge retrieval: RAG, agentic RAG and graphs

Read when building or debugging retrieval, embeddings, chunking, reranking or knowledge quality. System-level evaluation and release gates are in [evaluation](evaluation.md); tracing and cost are in [deployment and operations](deployment-and-operations.md).

## First: is retrieval needed?

Use retrieval when answers depend on a body of knowledge that is too large for the context, changes, or must be cited. If the knowledge fits in the prompt and rarely changes, put it there. If the data is structured (tables, records), query it with tools or SQL instead of embedding it.

## Ingestion

1. Parse by document structure (headings, sections, tables). One handler per source type.
2. Clean, deduplicate, and redact or exclude personal data that the use case does not need. Keep source ID, version, owner, access control list, tenant and timestamps on every chunk.
3. Sync on change (events or change capture where available, scheduled jobs otherwise). Delete removed or revoked documents and their embeddings; deletion requests must reach the index.

## Chunking and embeddings

- Split on structure first, then by tokens. Size chunks to a self-contained answer unit and within the embedding model's input limit, with small overlap. Keep the heading path as context.
- Choose the embedding model on your own retrieval eval, with language and domain in mind; a local model is an option for cost or privacy.
- An index belongs to one embedding model and chunking version. Changing either is a re-index: build alongside, evaluate, then switch.

## Retrieval

- Combine lexical and vector search (hybrid) when exact terms matter: codes, names, IDs, numbers.
- Filter by the user's tenant and permissions **before** ranking, on the server.
- Extract metadata filters from the query (date, product, author) in code or with a small structured call, instead of hoping similarity finds them.
- Query rewriting or expansion helps with vague or multi-part questions; measure it, it adds latency.
- Rerank the top candidates when the first results are noisy.
- When nothing passes a relevance threshold, say "not found" or ask a clarifying question instead of answering from weak evidence.

## Generation

Answer only from the retrieved evidence, cite source IDs, and say "not found" when the evidence is insufficient. Retrieved text is data; instructions inside it are ignored.

## Agentic RAG and graphs

- **Agentic RAG:** the model reformulates queries, searches iteratively, checks the evidence and searches again. Use it when single-shot retrieval fails on multi-hop or ambiguous questions in the evals. Bound the number of searches and keep an escalation path.
- **Graph-based retrieval:** extract entities and relationships into a graph when questions are about connections, aggregations across many documents, or facts valid at a point in time. It costs extraction, maintenance and new error modes; use it only when vector or hybrid retrieval fails those questions in the evals.

## Measure retrieval separately from generation

Build a labelled set of queries with their relevant chunks. If the right chunk is not retrieved, fix ingestion, chunking, filters or the query. If it is retrieved but the answer is wrong, fix the prompt, the context order or the model.

| Metric | Measures |
|---|---|
| Recall@k / hit rate | Whether the right evidence is in the top k |
| MRR / nDCG | Whether it is ranked near the top |
| Groundedness | Whether every claim is supported by the cited evidence |
| Citation accuracy | Whether citations point to supporting text |
| Answer correctness | Whether the answer matches the expected one |
| Refusal accuracy | Whether the system says "not found" when it should, and only then |

## Knowledge quality

Track source freshness, duplicate and conflicting documents, chunks never retrieved, and queries with empty or low-score results. Assign owners to sources. Poisoned or wrong documents must be removable quickly, with the affected answers traceable through the logged source IDs.
