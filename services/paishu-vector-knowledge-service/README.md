# PAISHU Global Vector Knowledge Service

Read When: Deploying, operating, upgrading, or debugging the local global knowledge service.
Owner: Runtime Agent Expert + Knowledge Base Architect.
Update Trigger: Database schema, embedding model, API, launchd deployment, or source-ingestion behavior changes.
Validation: `paishu-kb health`, an indexed search, and `launchctl print gui/$UID/com.paishu.vector-knowledge-service` all pass.

This service is the derived retrieval and context layer of PAISHU Knowledge OS
2.0. It turns governed workspace knowledge assets into a local, persistent and
authenticated backend. It is not a source authority, is not a cloud service,
and only listens on `127.0.0.1`.

## Architecture

```text
knowledge-retrieval/
  -> paishu-kb ingest
  -> FastAPI ingestion endpoint
  -> embedding provider: SiliconFlow Qwen/Qwen3-Embedding-0.6B for default text retrieval
  -> PostgreSQL 17 + pgvector HNSW + pg_trgm + governed relationships
  -> query router + governance filters + fusion/rerank + source verification
  -> paishu-context-pack/v1
  -> bounded Q&A / writing / research / digital-employee consumers
```

The canonical source remains this folder in the workspace. macOS deploys a runnable mirror to `~/Library/Application Support/PAISHU/knowledge-service/app/`; Windows deploys it to `%LOCALAPPDATA%\PAISHU\knowledge-service\app\`. Credentials stay only in each target computer's generated local config and never enter source control or the installation kit.

## Service Contract

- Health: `GET /health` (no credential, localhost only).
- Collection, ingest, search and governance endpoints: require `X-PAISHU-KB-Token`.
- Dashboard: `GET /v1/dashboard` returns collection/document/chunk capacity, database size, read latency, success/failure counts and the governed knowledge inventory.
- Knowledge overview: `GET /v1/documents/{document_id}/overview` returns a bounded overview extracted from the active persisted revision; it never fabricates content from metadata.
- Knowledge state: `PATCH /v1/documents/{document_id}/enabled` enables or disables retrieval for one knowledge document without deleting its revisions or vectors.
- Ingestion is idempotent by collection + external ID + content hash; changed content creates a retained revision and deactivates old chunks.
- `POST /v1/search` supports auto, exact, lexical, semantic, relationship and
  hybrid routing. It returns the resolved route, channels, fallback receipt and
  governance verification issues.
- `POST /v1/context/compile` emits `paishu-context-pack/v1` with source
  citations, authority statement, constraints and human-review receipt.
- `POST /v1/context/feedback` records only bounded outcome/reason labels; it
  does not persist raw prompts or chunks.
- Search applies active/enabled state, access tier, effective time, optional
  knowledge type and metadata filters before reciprocal-rank fusion, then runs
  transparent governance reranking and source traceability checks.
- Documents carry source URI, owner, status, access tier, review date, typed
  fact/judgment/action metadata and governed relations when supplied.

## Deployment

Run a reviewed installer only after an explicit deployment request. The direct source installer is macOS-only. Its default is a zero-write plan; `--apply` is required before it installs Homebrew packages, creates a PostgreSQL role/database and credentials, or writes launch agents. Knowledge ingestion remains a separate opt-in action.

```bash
bash services/paishu-vector-knowledge-service/scripts/install_local_service.sh --dry-run
bash services/paishu-vector-knowledge-service/scripts/install_local_service.sh --apply
```

The installer intentionally keeps the service local and does not upload workspace knowledge. It installs `paishu-kb` under `~/.local/bin/`.

For another Windows computer, build the cross-platform kit with `scripts/build_cross_platform_install_kit.sh`, review `INSTALL-Windows.ps1` with no flags, then set `SILICONFLOW_API_KEY` locally and run `INSTALL-Windows.ps1 -Apply` in normal PowerShell after Docker Desktop is started in Linux-container / WSL2 mode. Windows uses `pgvector/pgvector:pg17-bookworm`, current-user scheduled tasks, a loopback-only API, and an explicit `INGEST-KNOWLEDGE.ps1` source-root handoff.

## Operations

```bash
paishu-kb health
paishu-kb search "客户素材需要提交什么" --top-k 5
paishu-kb search "FAQ-0042" --mode exact --top-k 5
paishu-kb context "客户素材需要提交什么" --task "回答客户问题" --consumer qa
paishu-kb ingest /absolute/path/to/knowledge-retrieval --access-tier internal
paishu-kb stale --overdue-days 180
bash services/paishu-vector-knowledge-service/scripts/backup_local_database.sh
```

The service now defaults to `EMBEDDING_PROVIDER=siliconflow` with `Qwen/Qwen3-Embedding-0.6B` for text retrieval and `paishu-global-v4-siliconflow-qwen3-text06b` as the default collection. The generated local config must contain `EMBEDDING_API_KEY`; keep that key only in `~/Library/Application Support/PAISHU/knowledge-service/config/.env` or the platform equivalent. Reserve `Qwen/Qwen3-VL-Embedding-8B` for a future visual-retrieval collection, not for the default text corpus. Do not change `EMBEDDING_MODEL` or `EMBEDDING_DIMENSIONS` in the generated `.env` for an existing collection in place. A model or dimension change is a controlled collection migration and full re-index, not a toggle.

```bash
KNOWLEDGE_DEFAULT_COLLECTION=paishu-global-v4-siliconflow-qwen3-text06b
EMBEDDING_PROVIDER=siliconflow
EMBEDDING_MODEL=Qwen/Qwen3-Embedding-0.6B
EMBEDDING_DIMENSIONS=768
EMBEDDING_API_URL=https://api.siliconflow.cn/v1/embeddings
EMBEDDING_API_KEY=<set locally; never commit>
EMBEDDING_QUERY_PREFIX=
EMBEDDING_PASSAGE_PREFIX=
VISUAL_EMBEDDING_MODEL=Qwen/Qwen3-VL-Embedding-8B
```

The current database schema stores `vector(768)`, so SiliconFlow Qwen3 embeddings are configured at 768 dimensions for compatibility. `Qwen/Qwen3-Embedding-0.6B` supports 768-dimensional output; using 1024 or higher dimensions requires a separate schema migration before re-indexing.

After updating the local config, restart the service, verify health reports the SiliconFlow provider and v4 collection, then re-index the governed source root:

```bash
launchctl kickstart -k "gui/$(id -u)/com.paishu.vector-knowledge-service"
paishu-kb health
paishu-kb ingest /absolute/path/to/knowledge-retrieval --access-tier internal
paishu-kb search "客户素材需要提交什么" --top-k 5
```

The installer never ingests by default. Run the reviewed `paishu-kb ingest` command separately, or use `--bootstrap-ingest` only together with an explicitly approved `--apply` deployment.

The workspace source may be A1-ready while the deployed service remains on an
older version. Applying migration `003_knowledge_os_2.sql`, deploying the API,
mirroring Live Skills, re-indexing provider-backed vectors, and rebuilding
Current are separate A2 actions and must not be inferred from these source files.

## Backup And Recovery

macOS registers `com.paishu.vector-knowledge-backup`; Windows registers `PAISHU Vector Knowledge Backup`. Both create a local PostgreSQL custom-format backup at 03:20 each day, validate it with `pg_restore --list`, and retain 14 days by default. Backups stay outside the workspace (`~/Library/Application Support/PAISHU/knowledge-service/backups/` on macOS, `%LOCALAPPDATA%\PAISHU\knowledge-service\backups\` on Windows). Restore only through an approved maintenance operation; do not overwrite a live collection in place.

## Entity Evidence In Context Packs

The source context compiler accepts an optional `required_entities` array on
`POST /v1/context/compile` (at most 16 nonempty names, each at most 200 characters).
Use it for names that cannot be inferred reliably, including Chinese store or
product names. The existing CLI has no explicit-entity flag; this field is an
API input. Mixed identifiers with at least two ASCII letters and two digits are
also detected in the query. Other names are not automatically verified.

`entity_evidence` reports `not_requested`, `present`, or `missing`, with citation
references. It checks only retained excerpts and emitted citation knowledge IDs.
Missing entities add `missing_entity_evidence` to review reasons and set
`constraints.abstain_from_entity_specific_claims=true`; general context remains
available. A mention does not establish a price, date, warranty, relationship, or
other claim. Every branch retains `claim_support=not_assessed` and requires
claim-by-claim citation review and abstention for unsupported claims.

These are context-consumer obligations, not a verified answer-generation filter.
Source implementation does not establish that a deployed service or downstream
consumer applies this contract; those need separate verification.
