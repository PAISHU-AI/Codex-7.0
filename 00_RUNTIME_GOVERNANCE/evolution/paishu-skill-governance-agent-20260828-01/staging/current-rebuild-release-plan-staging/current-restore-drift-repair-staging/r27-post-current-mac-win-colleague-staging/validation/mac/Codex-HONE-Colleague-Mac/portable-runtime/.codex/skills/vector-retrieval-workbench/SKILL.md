---
name: vector-retrieval-workbench
description: >-
  Explicit-only <UserName> workbench for selecting, designing, and benchmarking local or
  provider-backed vector retrieval with exact baselines, ANN quality, metadata filters,
  persistence, freshness, tenancy, and deletion semantics. Use via
  $vector-retrieval-workbench when the primary artifact is a retrieval contract, backend
  decision, benchmark packet, or adapter plan. It does not install services, authenticate,
  upload data, create remote indexes, spend money, or replace the fixed <UserName> pgvector
  production service.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Vector Retrieval Workbench

Choose and validate retrieval from evidence, not vendor names. Exact search is the quality
reference; databases and managed services are replaceable adapters.

## Explicit trigger and ownership boundary

Activate only through `$vector-retrieval-workbench` or a host-approved explicit handoff.
It owns:

- retrieval requirements, dataset/query relevance, embedding and metric contracts;
- exact-versus-ANN baselines, index/backend selection, filters, tenancy, freshness,
  persistence, update, deletion, and benchmark design;
- local Chroma, FAISS, and Qdrant adapter plans plus report-only Pinecone mapping;
- observed-versus-planned evidence and a provider-neutral result envelope.

It does not own document ingestion governance, embedding-model procurement, database
deployment, cloud foundations, provider setup, or the existing `paihang-vector-knowledge-service`.
That Skill remains the narrow operator for the current <UserName> PostgreSQL/pgvector service;
this workbench never becomes its backend router.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `DESIGN` | requirements and backend are undecided | retrieval contract and decision matrix |
| `LOCAL_EXACT` | building a correctness reference | exact neighbor and score fixture |
| `ANN_EVAL` | comparing approximate indexes | recall/latency/memory/filter scorecard |
| `SERVICE_ADAPTER` | mapping an already selected local or managed backend | capability, authority, and command plan |
| `FAILURE_REVIEW` | stale, missing, cross-tenant, or inconsistent results | failure taxonomy and smallest fix |

## Required references

Read [adapters-and-commands.md](references/adapters-and-commands.md) for current official
examples and effects. Read [evaluation-protocol.md](references/evaluation-protocol.md)
before accepting a backend. Read [output-contract.md](references/output-contract.md) before
returning a packet. Read [source-attribution.md](references/source-attribution.md) for
provenance or redistribution questions.

## Method

### 1. Freeze the retrieval contract

Record corpus/query/relevance hashes, embedding model and revision, vector dimension,
normalization, distance metric, top-k, filters, tenants, update/delete behavior, freshness,
persistence, scale, latency, memory/disk, privacy, data location, and budget. Never compare
backends with different embeddings or relevance labels.

### 2. Establish an exact reference

Use NumPy or FAISS Flat on a bounded query set to produce reference neighbors. Verify score
direction and normalization. A faster ANN result is acceptable only when its recall and
filtered recall clear the frozen floor.

### 3. Select a capability shape

- **FAISS:** local similarity library; no metadata database, auth, tenant, or service layer.
- **Chroma:** local/application-oriented collection API; explicitly provide embeddings to
  avoid an unintended default model download.
- **Qdrant:** local in-memory, self-hosted, or remote vector service with payload filters.
- **Pinecone:** managed remote service; always `AUTH/DATA_LEAVES_DEVICE/SPEND/REMOTE_MUTATION`
  for index creation or upsert and never the default owner.

### 4. Bind commands and authority

Label examples with `DOWNLOAD`, `AUTH`, `DATA_LEAVES_DEVICE`, `SPEND`, and
`REMOTE_MUTATION`. Package install, container pull, service start, login, index creation,
upsert, delete, and upload remain unexecuted until exact authorization. Read-only remote
queries can still expose data and cost money.

### 5. Evaluate the full lifecycle

Measure recall@k, MRR/nDCG when relevant, p50/p95/p99, build time, RAM/disk, filter recall,
CRUD, read-after-write, persistence/restart, backup/restore, tenant isolation, delete and
tombstone behavior, embedding-version drift, and failure recovery. Record hardware, index
parameters, warmup, concurrency, and variance.

### 6. Make replacement possible

Keep canonical documents, embeddings/recompute contract, IDs, metadata schema, relevance
set, and export/delete plan outside vendor-only state. Never let a managed adapter become
the only source of truth.

## Delivery

Return a `paihang-vector-retrieval-plan/v1` packet with the frozen contract, exact baseline,
adapter capability/authority matrix, effect-labeled unexecuted commands, metrics and floors,
freshness/deletion/tenancy tests, replacement plan, and observed status.

Validate it with:

```bash
python3 scripts/validate_vector_retrieval_plan.py vector-retrieval-plan.json
```

## Safety and failure boundaries

- Do not upload private documents, embeddings, metadata, or queries without approved scope.
- Do not install or start a backend, authenticate, create indexes, upsert/delete records,
  or incur cost from a Skill example.
- Do not claim production readiness from an in-memory smoke test.
- Do not compare latency without identical vectors, queries, filters, hardware, concurrency,
  warmup, and correctness floors.
- Treat dimension, normalization, metric, model revision, filter, or tenant mismatch as a
  correctness failure, not a tuning problem.
- Keep credentials and raw sensitive queries out of packets and benchmark artifacts.

