# Global Vector Knowledge Service

## Read When

Deploying, querying, ingesting, upgrading, or auditing the PAISHU global knowledge backend.

## Owner

Runtime Agent Expert + Knowledge Base Architect + Rule Governor.

## Update Trigger

PostgreSQL schema, API contract, embedding model, launch-agent behavior, source-ingestion rules, or service boundary changes.

## Validation

The PAISHU CEO knowledge gate, `paishu-kb health`, a source-backed
`paishu-kb search`, schema migration status, and launch-agent status pass.

## Decision

The registered local root remains the canonical, reviewable knowledge source.
For `paishu-global-v2`, that root is currently `knowledge-retrieval/`. The global
service is a derived retrieval projection: it creates embeddings, versions,
indexes, audit events, and a local API without moving authority away from source
files.

## Production Shape

```text
knowledge-retrieval/ (canonical source)
  -> governed importer with source URI + owner + tier + review date
  -> PostgreSQL 17 / pgvector / pg_trgm
  -> HNSW semantic + lexical reciprocal-rank fusion
  -> localhost-only authenticated API
  -> Codex retrieval skill and content knowledge gate
```

The service binds only to `127.0.0.1:8765`. Its generated API token and PostgreSQL password are stored outside the workspace at `~/Library/Application Support/PAISHU/knowledge-service/config/.env` with mode `0600`; they must not enter source control, portable runtime, packages, prompts, or memory.

The deployment also installs a local daily `pg_dump` launch agent. Backups stay outside the workspace under `~/Library/Application Support/PAISHU/knowledge-service/backups/`, are validated with `pg_restore --list`, use mode `0600`, and retain 14 days by default. Recovery is a deliberate maintenance operation, never an automatic overwrite.

## Integrity And Governance

- Every document keeps an external ID, source URI, content hash, owner, status, access tier, language, metadata and last review date.
- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py`
  is the read-only G10 owner for health, sole-collection, source-manifest,
  dashboard-state, and source-to-vector parity. Service health alone is not a
  parity result.
- Changed content creates a new revision; prior chunks are retained but made non-retrievable.
- `draft`, `review`, and `deprecated` material is excluded from default retrieval.
- Each non-deprecated document also has a reversible `enabled` flag. Disabled knowledge retains source metadata, revisions, chunks and audits but is excluded from semantic and lexical retrieval.
- Search combines cosine-vector and trigram retrieval, then applies reciprocal-rank fusion, access-tier filtering and optional metadata filtering.
- Service v1.2 records successful/failed read outcomes and elapsed milliseconds, exposes authenticated `/v1/dashboard` capacity/inventory metrics, exposes `/v1/documents/{document_id}/enabled` for controlled state changes, and exposes a bounded `/v1/documents/{document_id}/overview` derived from the active persisted revision.
- A result is discovery evidence only. Agents must read the returned source before using a claim in a final deliverable.
- An embedding-model or vector-dimension change requires a new collection and full re-index. Do not alter the active collection in place.

## Local Deployment Boundary

The canonical source is `services/paishu-vector-knowledge-service/`. Its reviewed installer defaults to a zero-write plan. An explicit A4-approved `--apply` deploys a local runtime mirror, creates the database/role, runs migrations and installs launch agents; knowledge ingestion is a separate opt-in action, not an automatic side effect of deployment or normal content production.

## Cross-Platform Installation Kit

Read When: Preparing the standalone macOS or Windows vector-knowledge installer for another computer.
Owner: Rule Governor + Knowledge Base Architect.
Update Trigger: Either platform installer, embedding model, packaged skills, or package exclusion boundary changes.
Validation: `bash services/paishu-vector-knowledge-service/scripts/build_cross_platform_install_kit.sh <output-root>`, ZIP integrity, package checksums, extracted `SKILL.md` validation, and service tests pass.

`services/paishu-vector-knowledge-service/scripts/build_cross_platform_install_kit.sh` creates a timestamped, self-contained macOS + Windows kit from the canonical portable copies of `knowledge-base-architect`, `structured-text-pipeline`, and `paishu-vector-knowledge-service`. The kit contains inspectable service source, those three skill directories, platform-reviewed installation scripts, a verified local backup workflow, and separate approved-source ingestion scripts.

The kit deliberately excludes the current corpus, PostgreSQL data and backups, model cache, generated API token, database password, OAuth state, browser data and plugin caches. Both installers are dry-run by default. On macOS, an approved `INSTALL-macOS.sh --apply --download-model` deploys Homebrew PostgreSQL 17 + pgvector. On Windows, an approved `INSTALL-Windows.ps1 -Apply -DownloadModel` uses Docker Desktop with the official `pgvector/pgvector:pg17-bookworm` Linux image, binds PostgreSQL and the API to loopback only, and creates current-user service/backup scheduled tasks. Both platforms create fresh credentials, download `intfloat/multilingual-e5-base` once, and leave runtime model loading local-only. The ingestion scripts accept an explicit approved source root; neither platform treats the source folder as an automatic background ingestion target.

The kit is path-independent: installers resolve the package directory from their own locations, resolve target paths from the target user's home/profile variables, print the resolved plan before writing, and never infer a knowledge-source path.

PAISHU-AGI reads the dashboard and per-document overview through its native Rust boundary. The local API token is loaded from the protected runtime `.env`, never serialized to the webview, and the desktop proxy rejects non-loopback service hosts. Overview translation is temporary frontend display state and does not alter source files, revisions, vectors, or database rows.

## Runtime Health Snapshot — 2026-07-17

- Captured at `2026-07-17T14:36:14+08:00` with read-only `paishu-kb health` (exit `0`).
- Runtime totals: `1` collection, `29` enabled documents, `8` disabled documents, and `301` active chunks.
- Disabled documents remain stored with source metadata, revisions, chunks, and audit history but are excluded from default semantic and lexical retrieval. The aggregate health response does not expose per-document disable reasons; this document does not invent them. A reason-level review requires a separately controlled authenticated document/dashboard read.
- At this snapshot, the canonical publish manifest declared `29` named files.
  Counts are observations, not validator constants. Each entry carries
  `publish_sha256` and `source_asset_sha256`; the Agent-owned knowledge gate
  verifies both and compares ingestion-normalized source hashes with the database
  manifest.
- These totals are a timestamped observation, not a permanent invariant. Re-capture health after an approved ingest, enable/disable action, collection change, or rebuild.

## Historical Curated Rebuild Baseline — 2026-07-15

- `paishu-global-v2` is the sole remaining collection. The former `paishu-global` collection was removed only after a validated PostgreSQL dump and a source/dependency check.
- At that baseline, v2 contained 21 named logical documents and 269 active chunks, with all 21 documents available to default retrieval. This line is historical and is superseded for current totals by the timestamped 2026-07-17 health snapshot above.
- Its source root is `knowledge-retrieval/10_GOVERNANCE/vector-publish/`, generated by `scripts/build_vector_publish_root.py` from governed source assets.
- The publish root intentionally excludes `README.md`, `metadata.yml`, raw DOCX/PDF sources, SQLite data, and structural/raw prompt exports. This prevents file-level duplicates and unnamed titles such as `README` and `metadata`.
- `paishu-global-v2` is the default and only valid collection for the service API, `paishu-kb` CLI, and governed ingestion scripts. A search without `--collection` resolves to v2; an explicit request for the removed `paishu-global` returns `404`. The 8 AI content engineering modules are active under PAISHU ownership and may support external facts/promotional commitments subject to `kb/evidence-register.yml`.
- Any source-to-vector drift creates an exact A4 reingest plan. It requires a
  fresh validated PostgreSQL dump and post-ingest parity, and it never deletes,
  enables, or disables database-only documents as a side effect.
- Rebuild workflow: regenerate the publish root, create or update v2, ingest the exact publish root, run source-backed searches, verify health and status filters, then remove superseded collections only after an explicitly approved cleanup and dependency validation.
