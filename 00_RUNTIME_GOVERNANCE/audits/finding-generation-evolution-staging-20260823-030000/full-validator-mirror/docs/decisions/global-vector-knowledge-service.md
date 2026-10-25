# ADR: Global Vector Knowledge Service

## Read When

Changing the knowledge-service backend, service exposure, embeddings, schema, or Codex retrieval integration.

## Owner

Runtime Agent Expert + Knowledge Base Architect + Rule Governor.

## Update Trigger

A new retrieval backend, embedding model, persistence layer, auth mechanism, or network boundary is selected.

## Validation

Migrations, local health, source-backed search, access-tier filtering, and Codex skill checks pass.

## Context

The prior workspace knowledge system was file-based and passively retrieved. It contained useful local assets and a small SQLite projection, but no global, persistent vector backend or authenticated retrieval API.

## Decision

Deploy a local persistent service on this Mac using PostgreSQL 17 with pgvector and pg_trgm, an authenticated FastAPI layer, SiliconFlow `Qwen/Qwen3-Embedding-0.6B` embeddings for the default text collection, and a launchd user agent. The earlier local `intfloat/multilingual-e5-base` deployment is superseded for current defaults.

## Consequences

- Knowledge source authority stays in `knowledge-retrieval/`; PostgreSQL is a derived index and revision ledger.
- The service is production-oriented for a single-owner local machine: persistent database, HNSW vector index, hybrid search, metadata/tier filtering, audit events, versioned documents and a restart-on-login process.
- It is not exposed to the internet, LAN, tunnels or third parties. Any external exposure requires a separate security, authorization and secret-management decision.
- The Codex skill is narrow: it searches, ingests approved source roots, reports staleness and verifies health. It does not bypass the content knowledge gate or source verification.
- Operational visualization may read sanitized metrics and inventory through the authenticated localhost API. Reversible enable/disable controls use a dedicated document flag and do not delete derived vectors or canonical source assets.
- The desktop may request a bounded overview extracted from the current active revision. This is real persisted content, not an AI-generated metadata guess; translation remains a temporary UI concern and never writes back to the knowledge projection.
