# Global Vector Knowledge Service

## Read When

Deploying, querying, ingesting, upgrading, or auditing the PAISHU global knowledge backend.

## Owner

Knowledge-base owner: PAISHU.
Operational stewards: Runtime Agent Expert + Knowledge Base Architect + Rule Governor.

## Update Trigger

PostgreSQL schema, API contract, embedding model, launch-agent behavior, source-ingestion rules, or service boundary changes.

## Validation

The PAISHU CEO knowledge gate, `paishu-kb health`, a source-backed
`paishu-kb search`, schema migration status, and launch-agent status pass.

## Decision

The registered local root remains the canonical, reviewable knowledge source.
For the current default text collection `paishu-global-v4-siliconflow-qwen3-text06b`, that root is currently `knowledge-retrieval/`. The global
service is a derived retrieval projection: it creates embeddings, versions,
indexes, audit events, and a local API without moving authority away from source
files.

## Production Shape

```text
knowledge-retrieval/ (canonical source)
  -> governed importer with source URI + owner + tier + review date
  -> PostgreSQL 17 / pgvector / pg_trgm
  -> query router: exact / lexical / semantic / relationship / hybrid
  -> permission + active state + effective-time filtering
  -> reciprocal-rank fusion + governance rerank + source verification
  -> paishu-context-pack/v1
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
- Knowledge OS 2.0 source supports deterministic query routing across exact,
  lexical, semantic, relationship and hybrid modes. Access, state,
  effective-time, knowledge-type and metadata gates run before fusion;
  governance rerank and source traceability run after retrieval.
- `POST /v1/context/compile` emits `paishu-context-pack/v1`; digital-employee
  context never grants execution authority. `POST /v1/context/feedback` records
  bounded outcome and reason codes without raw prompts or chunks.
- Service v2.0 retains v1.2 dashboard, reversible enable-state, bounded overview
  and read-outcome audit contracts while adding routed retrieval and context
  compilation.
- A result is discovery evidence only. Agents must read the returned source before using a claim in a final deliverable.
- An embedding-model or vector-dimension change requires a new collection and full re-index. Do not alter the active collection in place.

## Local Deployment Boundary

The canonical source is `services/paishu-vector-knowledge-service/`. Its reviewed installer defaults to a zero-write plan. An explicit A2-approved `--apply` deploys a local runtime mirror, creates the database/role, runs migrations and installs launch agents; knowledge ingestion is a separate opt-in action, not an automatic side effect of deployment or normal content production. First-time deployment requires a locally supplied `SILICONFLOW_API_KEY`, which is written only to the protected runtime config.

Knowledge OS 2.0 local runtime activation completed on 2026-08-12 for the three
Live Skills, service 2.0.0, migration `003_knowledge_os_2.sql`, the two bound
indexes, launchd health and installed-source tests. The authorization excluded
provider re-index, external embedding, Current, legacy auto-reclassification and
cleanup; those exclusions are not implied complete by runtime health.

When a governed source lands before provider authorization, record
`projection_pending`. Source governance may complete, but no vector parity or
retrieval-quality claim is allowed until the projection is separately executed
and verified.

## Cross-Platform Installation Kit

Read When: Preparing the standalone macOS or Windows vector-knowledge installer for another computer.
Owner: Rule Governor + Knowledge Base Architect.
Update Trigger: Either platform installer, embedding model, packaged skills, or package exclusion boundary changes.
Validation: `bash services/paishu-vector-knowledge-service/scripts/build_cross_platform_install_kit.sh <output-root>`, ZIP integrity, package checksums, extracted `SKILL.md` validation, and service tests pass.

`services/paishu-vector-knowledge-service/scripts/build_cross_platform_install_kit.sh` creates a timestamped, self-contained macOS + Windows kit from the canonical portable copies of `knowledge-base-architect`, `structured-text-pipeline`, and `paishu-vector-knowledge-service`. The kit contains inspectable service source, those three skill directories, platform-reviewed installation scripts, a verified local backup workflow, and separate approved-source ingestion scripts.

The kit deliberately excludes the current corpus, PostgreSQL data and backups, generated API token, database password, SiliconFlow API key, OAuth state, browser data and plugin caches. Both installers are dry-run by default. On macOS, an approved `SILICONFLOW_API_KEY=... INSTALL-macOS.sh --apply` deploys Homebrew PostgreSQL 17 + pgvector. On Windows, an approved `INSTALL-Windows.ps1 -Apply` uses Docker Desktop with the official `pgvector/pgvector:pg17-bookworm` Linux image, binds PostgreSQL and the API to loopback only, and creates current-user service/backup scheduled tasks. Both platforms create fresh credentials and use SiliconFlow `Qwen/Qwen3-Embedding-0.6B` for the default text collection. The ingestion scripts accept an explicit approved source root; neither platform treats the source folder as an automatic background ingestion target.

The kit is path-independent: installers resolve the package directory from their own locations, resolve target paths from the target user's home/profile variables, print the resolved plan before writing, and never infer a knowledge-source path.

PAISHU-AGI reads the dashboard and per-document overview through its native Rust boundary. The local API token is loaded from the protected runtime `.env`, never serialized to the webview, and the desktop proxy rejects non-loopback service hosts. Overview translation is temporary frontend display state and does not alter source files, revisions, vectors, or database rows.

## Runtime Health Snapshot — 2026-07-29 21:05

Supersession note: the current default text retrieval collection is now
`paishu-global-v4-siliconflow-qwen3-text06b`, backed by SiliconFlow
`Qwen/Qwen3-Embedding-0.6B` at 768 dimensions. Historical v2 snapshots below
remain evidence only and are not active default retrieval policy.

- Captured at `2026-07-29T21:05:00+08:00` after the user-approved AI内容工坊 Module C owner-authored extension sync.
- Runtime totals: `1` collection, `51` enabled/default-retrievable documents, `54` disabled documents, and `718` active chunks.
- The canonical publish manifest declares `84` named source documents. `paishu-global-v2` parity is `84` source documents, `138` database documents, `0` missing documents, `0` changed documents, `0` enabled extras, and `54` disabled extras.
- Stable publish ID `82_打造第二大脑方法论知识资产_待审核.md` remains `review`/`staged` and `non-retrievable-until-review`. Stable publish ID `83_知识库架构专题资产_待审核.md` is now `active` with `active-default-retrieval`.
- Stable course IDs `04`—`11` remain preserved. Stable publish ID `84_AI内容工程化课程_C模块_AI知识库搭建扩展版_待审核.md` is the Module C course extension; it is owner-authored extension content, not original PPTX/PDF body text. Case 2 and Day 3-4 forms remain explicit gaps, and Module H platform heuristics retain a per-item non-official-rule gate.
- Evidence: `docs/memory/evidence/audits/20260729-ai-content-workshop-module-c-extension-vector-sync.json`.

The earlier 2026-07-29 ID 83 active-promotion snapshot and 20:31 AI内容工坊
course-expansion snapshot are historical for chunk totals. They remain useful for
the ID 82 review / ID 83 active status decision and the first 227-page course
source expansion.

## Runtime Health Snapshot — 2026-07-17

- Captured at `2026-07-17T14:36:14+08:00` with read-only `paishu-kb health` (exit `0`).
- Runtime totals: `1` collection, `29` enabled documents, `8` disabled documents, and `301` active chunks.
- Disabled documents remain stored with source metadata, revisions, chunks, and audit history but are excluded from default semantic and lexical retrieval. The aggregate health response does not expose per-document disable reasons; this document does not invent them. A reason-level review requires a separately controlled authenticated document/dashboard read.
- At this snapshot, the canonical publish manifest declared `29` named files.
  Counts are observations, not validator constants. Each entry carries
  `publish_sha256` and `source_asset_sha256`; the Agent-owned knowledge gate
  verifies both and compares ingestion-normalized source hashes with the database
  manifest.
- These totals are a historical timestamped observation, not a permanent
  invariant. Current totals are superseded by the 2026-07-29 snapshot above.

## Historical Curated Rebuild Baseline — 2026-07-15

- Historical state: `paishu-global-v2` was then the sole remaining collection. The former `paishu-global` collection was removed only after a validated PostgreSQL dump and a source/dependency check.
- At that baseline, v2 contained 21 named logical documents and 269 active chunks, with all 21 documents available to default retrieval. This line is historical and is superseded for current totals by the timestamped 2026-07-17 health snapshot above.
- Its source root is `knowledge-retrieval/10_GOVERNANCE/vector-publish/`, generated by `scripts/build_vector_publish_root.py` from governed source assets.
- The publish root intentionally excludes `README.md`, `metadata.yml`, raw DOCX/PDF sources, SQLite data, and structural/raw prompt exports. This prevents file-level duplicates and unnamed titles such as `README` and `metadata`.
- Historical state: service API, CLI and governed ingestion defaults then resolved to `paishu-global-v2`. This is evidence only and is superseded by the current marker-bound v4 policy above.
- Any source-to-vector drift creates an exact A4 reingest plan. It requires a
  fresh validated PostgreSQL dump and post-ingest parity, and it never deletes,
  enables, or disables database-only documents as a side effect.
- Historical rebuild workflow: regenerate the publish root, update the then-active projection, ingest the exact publish root, run source-backed searches, and verify health/status filters. Current workflows must resolve the marker-bound active collection and keep cleanup separate.

<!-- PAISHU_META
updated_at: 2026-09-17T22:16:41+08:00
last_verified_at: 2026-08-13T01:20:00+08:00
source_hash: unknown
authority_scope: project
freshness_status: current
supersedes: service-v1.2-contract,pre-os2-runtime-boundary
superseded_by: none
-->
