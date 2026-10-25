# Knowledge Skill Closed-Loop Run Card

## Read When

Before deciding how a local knowledge task should move between source corpus,
structured extraction, vector projection, content production, or `.skill`
compilation.

## Owner

Knowledge-base owner: PAISHU.
Operational stewards: Project assistant + Knowledge Base Architect + Rule Governor.

## Update Trigger

The knowledge skill chain, vector projection policy, compiled-skill policy, or
knowledge validation commands change.

## Validation

Run `python3 scripts/validate_knowledge_skill_closed_loop.py` and
`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root
knowledge-retrieval --format json`, then
`python3 scripts/audit_knowledge_governance.py`; when vector retrieval is part
of the task, also run `paishu-kb health` and source-backed smoke searches.

## Purpose

This card is the compact operating rule for PAISHU knowledge skills. It prevents
three recurring mistakes:

- treating `knowledge-retrieval/` as a deployed backend;
- treating every knowledge asset as a `.skill`;
- treating `paishu-knowledge-pipeline` as a fourth required package member.

## Authority Layers

| Layer | Authority | What It Can Do | What It Cannot Do |
|---|---|---|---|
| Source corpus | `knowledge-retrieval/` and other registered roots | Own source files, curated `kb/`, metadata, governance, review state, and access tier. | Act as a background ingestion daemon or prove a running backend exists. |
| Vector projection | `paishu-global-v4-siliconflow-qwen3-text06b` | Provide rebuildable semantic and keyword retrieval over approved source assets. | Replace, edit, or override source assets. |
| Context pack | `paishu-context-pack/v1` | Carry routed, filtered, reranked, source-cited context to a bounded consumer. | Grant execution authority or replace source verification. |
| Knowledge skill | `.skill` under `knowledge-retrieval/99_COMPILED_SKILLS/` or Portable after approval | Make a curated knowledge base portable, installable, and directly invokable. | Become the default output for one-off notes or temporary drafts. |
| Personal note | Obsidian vault auto-write path | Preserve cleaned generated content or conversation-derived notes for personal review. | Replace governed RAG source, runtime memory, or vector projection. |

## Canonical Skill Chain

The deployment/package contract is exactly three skills:

```text
knowledge-base-architect
-> structured-text-pipeline
-> paishu-vector-knowledge-service
```

Use it as follows:

1. `knowledge-base-architect` owns source architecture, categories, metadata,
   lifecycle, permissions, review state, fact/judgment/action typing, and
   source-backed knowledge assets.
2. `structured-text-pipeline` participates only when the material is repeated,
   tabular, form-like, log-like, or semi-structured enough to benefit from a
   deterministic parser plus quality signals.
3. `paishu-vector-knowledge-service` owns service health, approved ingestion,
   current default text projection, hash-based unchanged-file deduplication,
   revision retention, routed hybrid retrieval, governance rerank, source
   traceability, `paishu-context-pack/v1`, and bounded feedback.

`paishu-knowledge-pipeline` is a project-local optional coordinator. Use it when
the task asks for inventory, cleaning, naming, review gates, vector-publish root
preparation, ingestion coordination, or retrieval smoke tests. It is not a
required member of the cross-platform three-skill package and must not delete
source files or legacy collections by default.

`knowledge-graph-skill-builder` is not part of normal source ingestion. Use it
only when the accepted outcome is an installable or shareable knowledge skill.

## Decision Gates

| User intent | Route | Stop Condition | Verification |
|---|---|---|---|
| Save or organize reusable local knowledge | `knowledge-base-architect` | Source, metadata, governance, and review state are present. | `python3 scripts/audit_knowledge_governance.py` |
| Parse repeated structured material | `structured-text-pipeline` support under `knowledge-base-architect` | Parser schema, accepted/rejected counts, quality signals, and source spans are recorded. | Parser fixtures or focused sample audit. |
| Publish to global retrieval | `paishu-vector-knowledge-service`, optionally coordinated by `paishu-knowledge-pipeline` | Health, approved publish root, source/database parity, and smoke searches pass. | `paishu-kb health`, `paishu-kb search`, `python3 scripts/audit_knowledge_governance.py` |
| Ground a bounded consumer | `paishu-vector-knowledge-service` context compiler | `paishu-context-pack/v1` carries citations, authority, constraints and review receipt. | `paishu-kb context`, focused Knowledge OS 2.0 tests. |
| Produce final content from knowledge | Content production knowledge gate | Source files have been read; gaps are marked or sent back to the user. | Source-backed final output check. |
| Compile a knowledge `.skill` | `knowledge-graph-skill-builder` | Package exists, graph/index/protocol checks pass, and output is stored under the compiled-skill root. | Builder quality gates and `.skill` ZIP validation. |
| Handle external client knowledge base | Client deliverable path, not local RAG by default | Delivered in requested external format without silent local ingestion. | Delivery file inspection and explicit retention decision if any. |

## Normal Closed Loop

```text
intake
-> source isolation and classification
-> immutable source registration + real SHA-256
-> source-backed cleaning / structuring
-> UTF-8 Markdown knowledge + four Markdown indexes
-> metadata + review state + governance
-> optional structured parser quality report
-> optional vector-publish root
-> approval gate for ingestion
-> paishu-global-v4-siliconflow-qwen3-text06b projection
-> source-backed retrieval smoke tests
-> optional paishu-context-pack/v1 for Q&A / writing / research / digital employee
-> project docs / evidence / closeout
-> optional .skill compilation only when needed
```

## Validation Commands

Use these commands as the default read-only checks:

```bash
python3 scripts/validate_knowledge_skill_closed_loop.py
python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json
python3 scripts/audit_knowledge_governance.py
paishu-kb health
```

When a task claims retrieval publication, add at least three task-relevant
searches and read the returned source files before using the result:

```bash
paishu-kb search "<task-specific query>" --top-k 5
```

When a package or runtime-facing skill changed, this card is not enough. Follow
the Portable/Live/Current release gates instead of treating the knowledge audit
as runtime parity evidence.

## Optimization Rules

- Prefer one curated asset per reusable knowledge unit; merge overlapping
  sources only with provenance preserved.
- Keep `draft` and `review` items out of default retrieval unless an approved
  status-aware migration preserves their state.
- Do not infer deployment from corpus existence; check `paishu-kb health`.
- Do not infer source truth from vector chunks; read the source URI.
- Do not compile `.skill` packages for one-off notes, temporary drafts, tiny
  fragments, or permission-unclear content.
- Do not run ingestion, deployment, deletion, provider actions, Live sync, or
  Current rebuild from this card without the separate required authorization.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T04:50:23+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
