---
name: paihang-vector-knowledge-service
description: Operate the <UserName> Knowledge OS 2.0 derived retrieval and context service for exact/lexical, semantic/vector, relationship and hybrid retrieval; governed context compilation; knowledge ingestion; review-staleness checks; or service health diagnosis. Use when a task needs governed facts from the global knowledge backend, a paihang-context-pack/v1, an approved durable knowledge projection, or PostgreSQL plus pgvector verification. Do not use for ordinary project-file search when the global service is not relevant.
metadata:
  version: v2.0
  author: <UserName>
---

# <UserName> Vector Knowledge Service

Use the local service as a retrieval backend, not as a replacement for source material, project rules, or human approval.

## Preconditions

1. Run `paihang-kb health` before claiming the backend is available.
2. If health fails, report the actual failure. Only run the reviewed platform installer after the user explicitly asks to deploy or repair the service. Preview first: macOS uses `install_local_service.sh --dry-run`; Windows uses `INSTALL-Windows.ps1` with no apply flag. Execute only after A2 approval with macOS `--apply` or Windows `-Apply`; first-time installs require a locally supplied `SILICONFLOW_API_KEY`.
3. Never print, copy, commit, or request the generated `.env` file, API token, or database password.

## Search And Query Routing

Use semantic retrieval before final or near-final content when the relevant knowledge is expected to be in the global collection:

```bash
paihang-kb search "<user question>" --top-k 5
```

Auto mode routes identifiers and exact names to exact/lexical search,
relationship questions to governed relation expansion with hybrid fallback, and
ordinary natural-language questions to hybrid retrieval. Fixed evaluation modes
are available with `--mode exact|lexical|semantic|relationship|hybrid`.

Read query route, retrieval channels, source URI and metadata before relying on
a result. Permission, active state and effective-time filters run before fusion;
source verification and governance rerank run after candidate retrieval. If an
automatic embedding call fails, the service reports its exact/lexical fallback.
An explicitly semantic-only request must fail honestly. Treat `draft`, `review`,
stale, expired, untyped legacy or low-confidence material as a cue to verify or
ask for missing source; do not turn a retrieved fragment into an unsupported claim.
Compatibility rule: Read the returned source URI and metadata before relying on a result.

## Context Compiler

For answer, writing, research or digital-employee grounding, request the typed
context contract rather than passing raw chunks directly:

```bash
paihang-kb context "<user question>" \
  --task "<bounded task>" \
  --consumer qa
```

The response must be `paihang-context-pack/v1` with source citations, authority
statement, constraints and review receipt. A digital-employee context pack has
`execution_authority=false` and requires a separate SOP, permission, approval,
audit and exception-escalation decision. Feedback may record bounded outcome and
reason codes only; never store raw prompts, retrieved chunks or secrets as
feedback evidence.

## Ingest Or Rebuild

Ingest only user-approved, governed source roots. The canonical workspace source is `knowledge-retrieval/`.

```bash
paihang-kb ingest "/absolute/path/to/knowledge-retrieval" \
  --collection paihang-global-v4-siliconflow-qwen3-text06b \
  --access-tier internal \
  --owner "<responsible owner>"
```

The current default text retrieval collection is `paihang-global-v4-siliconflow-qwen3-text06b`, backed by SiliconFlow `Qwen/Qwen3-Embedding-0.6B` at 768 dimensions. Reserve `Qwen/Qwen3-VL-Embedding-8B` for a future visual-retrieval collection. Use older collections only through an explicit `--collection` parameter for compatibility reads; do not use them for new text ingestion.

The service deduplicates unchanged files by content hash and retains prior revisions when a source changes. It preserves governed owner, review state, access tier, knowledge types, effective time and relationships when present. Never use ingestion to bypass access tiers, source attribution, review status, or the local knowledge-governance workflow.

## Governance And Diagnosis

```bash
paihang-kb stale --overdue-days 180
```

Read [references/operations.md](references/operations.md) before checking launch-agent status or changing deployment, embedding configuration, endpoint behavior, or schema. An embedding-model or dimension change requires a new collection and full re-index; do not edit the generated environment file in place.
