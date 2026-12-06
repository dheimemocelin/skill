# Data engineering for AI

Read when preparing data for AI applications: document pipelines, embeddings and vector stores, RAG sources, evaluation and training datasets, features, or data access for agents.

**Boundary:** data-engineering owns the quality, availability, transformation, lineage and governance of the data. ai-engineering (when installed) owns model and agent architecture, retrieval strategy, inference and evaluation of model behavior. Agree the contract between them: what data, schema, freshness, permissions and quality.

## Document pipelines

- Ingest from the systems of record with source ID, version, owner, timestamps, language, access-control list and tenant on every document.
- Parse by structure (headings, sections, tables), keep the original file for replay, and record the parser version.
- Remove duplicates and near-duplicates; detect and handle personal data according to purpose (exclude, mask or restrict).
- Sync incrementally on change and propagate deletions and permission changes to every derived artifact (chunks, embeddings, caches).

## Embedding pipelines and vector stores

- Chunk and embed in a reproducible, versioned pipeline; record the chunking parameters and embedding model version with every vector.
- A change of embedding model or chunking is a re-index: build alongside, let ai-engineering evaluate retrieval, then switch.
- Store vectors where operations are simplest: a vector extension in the existing database or warehouse before a dedicated vector store, unless scale or latency proves otherwise.
- Filter by tenant and permissions on the server, with permission metadata stored alongside vectors.

## Datasets for evaluation, training and fine-tuning

- Version datasets with their lineage (sources, filters, transformations, dates) and a dataset card (purpose, contents, known gaps, license or legal basis).
- Keep evaluation data separate from training and tuning data, and prevent leakage (the same records or near-duplicates in both).
- Use only data with a legal basis for the purpose; minimize and pseudonymize personal data.
- Quality checks as for any dataset: schema, duplicates, label validity, class balance, freshness.

## Features

A feature store is justified when many models reuse features online and offline and need point-in-time correct training data; otherwise, versioned feature tables in the warehouse or lakehouse are enough. Always compute training features as of the event time to avoid leaking future information.

## Data for agents and AI applications

- Expose curated, contracted data through governed views, a semantic layer or narrow APIs, never raw tables or broad database credentials.
- Enforce row- and column-level security for the end user's identity, not the agent's.
- Provide metric definitions through the semantic layer so AI answers agree with dashboards.
- Log which datasets and versions an AI application read, so wrong answers can be traced to data.
