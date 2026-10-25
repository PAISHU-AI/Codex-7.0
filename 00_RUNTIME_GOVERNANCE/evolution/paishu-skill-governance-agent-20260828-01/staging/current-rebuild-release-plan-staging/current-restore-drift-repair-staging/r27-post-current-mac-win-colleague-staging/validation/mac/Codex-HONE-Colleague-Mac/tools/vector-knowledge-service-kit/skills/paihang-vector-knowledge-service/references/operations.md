# <UserName> Vector Knowledge Service Operations

## Canonical And Runtime Paths

| Purpose | macOS | Windows |
|---|---|---|
| Canonical service source | `<project>/services/paihang-vector-knowledge-service/` | Same portable source in the cross-platform kit |
| Canonical knowledge source | `<project>/knowledge-retrieval/` | Same governed source root, transferred separately |
| Deployed application mirror | `~/Library/Application Support/<UserName>/knowledge-service/app/` | `%LOCALAPPDATA%\<UserName>\knowledge-service\app\` |
| Credentials and local config | `~/Library/Application Support/<UserName>/knowledge-service/config/.env` | `%LOCALAPPDATA%\<UserName>\knowledge-service\config\.env` |
| Persistent database | Homebrew PostgreSQL 17 database `paihang_knowledge` | Docker Desktop Linux container `pgvector/pgvector:pg17-bookworm` |
| Runtime persistence | Current-user launch agents | Current-user PowerShell scheduled tasks |
| Local database backups | `~/Library/Application Support/<UserName>/knowledge-service/backups/` | `%LOCALAPPDATA%\<UserName>\knowledge-service\backups\` |
| Logs | `~/Library/Logs/<UserName>/knowledge-service/` | `%LOCALAPPDATA%\<UserName>\knowledge-service\logs\` |

## Cross-Platform Deployment

- macOS: preview with `INSTALL-macOS.sh --dry-run`, then use `SILICONFLOW_API_KEY=... INSTALL-macOS.sh --apply` only after A2 approval. It deploys Homebrew PostgreSQL 17 + pgvector, a localhost launch agent, and a daily validated backup.
- Windows: preview with `INSTALL-Windows.ps1`, then set `$env:SILICONFLOW_API_KEY` and use `INSTALL-Windows.ps1 -Apply` only after A2 approval and after Docker Desktop is started with Linux containers / WSL2. It deploys the official pgvector PostgreSQL 17 image, binds PostgreSQL and the FastAPI service to loopback only, creates current-user scheduled tasks, and validates a first local backup.
- The installation kit never carries a corpus, database, token, password, or SiliconFlow API key. The destination generates fresh credentials and only imports a separately approved source root through the explicit ingestion script.

## Service Boundary

- Listens only on `127.0.0.1:8765`; do not expose it to a LAN, tunnel, proxy, or public network without a separate security review.
- Uses PostgreSQL 17, pgvector HNSW cosine search, pg_trgm exact/lexical search,
  governed relationship expansion, reciprocal-rank fusion, source verification,
  governance rerank, `paihang-context-pack/v1`, revisions and audit events.
- Uses `EMBEDDING_PROVIDER=siliconflow` with `Qwen/Qwen3-Embedding-0.6B` for the default text retrieval collection; keep the API key only in the generated local config. Reserve `Qwen/Qwen3-VL-Embedding-8B` for a future visual-retrieval collection.
- `GET /health` is unauthenticated for local supervision. All `/v1/*` knowledge operations require `X-<UserName>-KB-Token`.

## Safe Operating Rules

- Preserve `source_uri`, owner, status, access tier and review date on every imported record.
- Query with the smallest access tier set required by the task.
- Keep secrets only in the generated local config file with restrictive owner-only permissions.
- Verify backups with `pg_restore --list`; retain the default 14-day window unless a user-approved retention policy changes it.
- Migrate model or dimensions by creating a new collection and re-indexing, never by altering an existing collection in place. The current schema stores `vector(768)`, so higher-dimensional online embeddings require a separate schema migration before ingestion.
- The current SiliconFlow text retrieval collection is `paihang-global-v4-siliconflow-qwen3-text06b`; keep older local or VL text-index collections available only through an explicit collection parameter or mark them deprecated after successful migration.
- Treat a failed health check, migration failure or zero-result smoke test as an unavailable service; do not claim deployment complete.
- Knowledge OS 2.0 source code and migration files do not prove the deployed
  service is upgraded. Deployment, migration 003, Live Skill mirroring, provider
  re-index and Current rebuild remain separate exact A2 actions.
