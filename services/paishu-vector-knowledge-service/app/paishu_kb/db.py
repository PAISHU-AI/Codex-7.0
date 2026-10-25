from __future__ import annotations

from contextlib import contextmanager
from datetime import date, datetime, timezone
import hashlib
import json
from typing import Any, Iterator
from uuid import UUID, uuid4

from psycopg import sql
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .chunking import chunk_text
from .config import Settings, get_settings
from .overview import extract_overview
from .lexical import chinese_query_terms


_pool: ConnectionPool | None = None


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def vector_literal(vector: list[float]) -> str:
    return "[" + ",".join(f"{value:.8f}" for value in vector) + "]"


def open_pool(settings: Settings | None = None) -> None:
    global _pool
    if _pool is not None:
        return
    active = settings or get_settings()
    _pool = ConnectionPool(
        conninfo=active.database_url,
        min_size=1,
        max_size=8,
        kwargs={"row_factory": dict_row},
        open=True,
    )
    _pool.wait(timeout=15)


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


@contextmanager
def connection() -> Iterator[Any]:
    if _pool is None:
        open_pool()
    assert _pool is not None
    with _pool.connection() as conn:
        yield conn


def verify_database(settings: Settings) -> dict[str, Any]:
    with connection() as conn:
        extensions = {
            row["extname"]
            for row in conn.execute(
                "SELECT extname FROM pg_extension WHERE extname IN ('vector', 'pg_trgm')"
            )
        }
        if extensions != {"vector", "pg_trgm"}:
            missing = {"vector", "pg_trgm"} - extensions
            raise RuntimeError(f"Database extensions missing: {', '.join(sorted(missing))}")
        migrations = conn.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall()
        if not migrations:
            raise RuntimeError("Database migrations have not been applied.")
        return {"extensions": sorted(extensions), "migrations": [row["version"] for row in migrations]}


def ensure_default_collection(settings: Settings) -> None:
    now = utc_now()
    with connection() as conn, conn.transaction():
        existing = conn.execute(
            "SELECT id, embedding_model, embedding_dimensions FROM kb_collections WHERE slug = %s",
            (settings.default_collection,),
        ).fetchone()
        if existing is None:
            conn.execute(
                """
                INSERT INTO kb_collections (
                  id, slug, name, description, embedding_model, embedding_dimensions,
                  default_access_tier, created_at, updated_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    uuid4(),
                    settings.default_collection,
                    "PAISHU Curated Knowledge",
                    "Named, reviewed, one-document-per-asset retrieval projection.",
                    settings.embedding_model,
                    settings.embedding_dimensions,
                    "internal",
                    now,
                    now,
                ),
            )
            return
        if (
            existing["embedding_model"] != settings.embedding_model
            or existing["embedding_dimensions"] != settings.embedding_dimensions
        ):
            raise RuntimeError(
                "The active embedding configuration differs from the persisted collection. "
                "Create a migrated collection instead of changing dimensions in place."
            )


def list_collections() -> list[dict[str, Any]]:
    with connection() as conn:
        return conn.execute(
            """
            SELECT slug, name, description, embedding_model, embedding_dimensions,
                   default_access_tier, created_at, updated_at
              FROM kb_collections
             WHERE status = 'active'
             ORDER BY slug
            """
        ).fetchall()


def document_content_manifest(collection_slug: str) -> dict[str, str]:
    """Return active document hashes for idempotent source ingestion."""
    with connection() as conn:
        collection = _collection(conn, collection_slug)
        rows = conn.execute(
            """
            SELECT external_id, content_hash
              FROM kb_documents
             WHERE collection_id = %s AND status != 'deprecated'
            """,
            (collection["id"],),
        ).fetchall()
        return {row["external_id"]: row["content_hash"] for row in rows}


def create_collection(
    *, slug: str, name: str, description: str | None, access_tier: str, settings: Settings
) -> dict[str, Any]:
    now = utc_now()
    with connection() as conn, conn.transaction():
        return conn.execute(
            """
            INSERT INTO kb_collections (
              id, slug, name, description, embedding_model, embedding_dimensions,
              default_access_tier, created_at, updated_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING slug, name, description, embedding_model, embedding_dimensions,
                      default_access_tier, created_at, updated_at
            """,
            (
                uuid4(),
                slug,
                name,
                description,
                settings.embedding_model,
                settings.embedding_dimensions,
                access_tier,
                now,
                now,
            ),
        ).fetchone()


def _collection(conn: Any, slug: str) -> dict[str, Any]:
    row = conn.execute(
        """
        SELECT id, slug, embedding_model, embedding_dimensions
          FROM kb_collections
         WHERE slug = %s AND status = 'active'
        """,
        (slug,),
    ).fetchone()
    if row is None:
        raise KeyError(f"Unknown active collection: {slug}")
    return row


def record_audit(
    conn: Any,
    *,
    event_type: str,
    actor: str,
    collection_id: UUID | None = None,
    document_id: UUID | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    conn.execute(
        """
        INSERT INTO kb_audit_events (id, event_type, actor, collection_id, document_id, details, created_at)
        VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s)
        """,
        (
            uuid4(),
            event_type,
            actor,
            collection_id,
            document_id,
            json.dumps(details or {}, ensure_ascii=False),
            utc_now(),
        ),
    )


def upsert_document(
    *,
    collection_slug: str,
    external_id: str,
    title: str,
    content: str,
    source_uri: str,
    metadata: dict[str, Any],
    owner: str,
    status: str,
    access_tier: str,
    language: str,
    last_reviewed_at: date | None,
    embeddings: list[list[float]],
    actor: str,
) -> dict[str, Any]:
    chunks = chunk_text(content)
    if not chunks:
        raise ValueError("document has no usable text after normalization")
    if len(chunks) != len(embeddings):
        raise ValueError("chunk and embedding counts do not match")
    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    now = utc_now()
    with connection() as conn, conn.transaction():
        collection = _collection(conn, collection_slug)
        current = conn.execute(
            """
            SELECT id, current_revision, content_hash
              FROM kb_documents
             WHERE collection_id = %s AND external_id = %s
            """,
            (collection["id"], external_id),
        ).fetchone()
        if current is not None and current["content_hash"] == content_hash:
            conn.execute(
                """
                UPDATE kb_documents
                   SET title = %s, source_uri = %s, metadata = %s::jsonb, owner = %s,
                       status = %s, access_tier = %s, language = %s,
                       last_reviewed_at = %s, updated_at = %s
                 WHERE id = %s
                """,
                (
                    title,
                    source_uri,
                    json.dumps(metadata, ensure_ascii=False),
                    owner,
                    status,
                    access_tier,
                    language,
                    last_reviewed_at,
                    now,
                    current["id"],
                ),
            )
            record_audit(
                conn,
                event_type="document.metadata_refreshed",
                actor=actor,
                collection_id=collection["id"],
                document_id=current["id"],
                details={"external_id": external_id, "content_changed": False},
            )
            return {
                "document_id": str(current["id"]),
                "revision": current["current_revision"],
                "chunk_count": len(chunks),
                "content_changed": False,
            }

        if current is None:
            document_id = uuid4()
            revision_number = 1
            conn.execute(
                """
                INSERT INTO kb_documents (
                  id, collection_id, external_id, title, source_uri, metadata, owner,
                  status, access_tier, language, content_hash, current_revision,
                  last_reviewed_at, created_at, updated_at
                ) VALUES (
                  %s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
                """,
                (
                    document_id,
                    collection["id"],
                    external_id,
                    title,
                    source_uri,
                    json.dumps(metadata, ensure_ascii=False),
                    owner,
                    status,
                    access_tier,
                    language,
                    content_hash,
                    revision_number,
                    last_reviewed_at,
                    now,
                    now,
                ),
            )
        else:
            document_id = current["id"]
            revision_number = current["current_revision"] + 1
            conn.execute(
                "UPDATE kb_document_revisions SET active = FALSE, superseded_at = %s WHERE document_id = %s AND active",
                (now, document_id),
            )
            conn.execute(
                "UPDATE kb_chunks SET active = FALSE, superseded_at = %s WHERE document_id = %s AND active",
                (now, document_id),
            )
            conn.execute(
                """
                UPDATE kb_documents
                   SET title = %s, source_uri = %s, metadata = %s::jsonb, owner = %s,
                       status = %s, access_tier = %s, language = %s, content_hash = %s,
                       current_revision = %s, last_reviewed_at = %s, updated_at = %s
                 WHERE id = %s
                """,
                (
                    title,
                    source_uri,
                    json.dumps(metadata, ensure_ascii=False),
                    owner,
                    status,
                    access_tier,
                    language,
                    content_hash,
                    revision_number,
                    last_reviewed_at,
                    now,
                    document_id,
                ),
            )

        revision_id = uuid4()
        conn.execute(
            """
            INSERT INTO kb_document_revisions (
              id, document_id, revision_number, content, content_hash, active, created_at
            ) VALUES (%s, %s, %s, %s, %s, TRUE, %s)
            """,
            (revision_id, document_id, revision_number, content, content_hash, now),
        )
        for chunk, embedding in zip(chunks, embeddings, strict=True):
            conn.execute(
                """
                INSERT INTO kb_chunks (
                  id, document_id, revision_id, chunk_index, content, approximate_tokens,
                  embedding, embedding_model, metadata, active, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s::vector, %s, %s::jsonb, TRUE, %s)
                """,
                (
                    uuid4(),
                    document_id,
                    revision_id,
                    chunk.index,
                    chunk.content,
                    chunk.approximate_tokens,
                    vector_literal(embedding),
                    collection["embedding_model"],
                    json.dumps(metadata, ensure_ascii=False),
                    now,
                ),
            )
        record_audit(
            conn,
            event_type="document.ingested" if current is None else "document.revised",
            actor=actor,
            collection_id=collection["id"],
            document_id=document_id,
            details={
                "external_id": external_id,
                "revision": revision_number,
                "chunk_count": len(chunks),
                "content_changed": True,
            },
        )
        return {
            "document_id": str(document_id),
            "revision": revision_number,
            "chunk_count": len(chunks),
            "content_changed": True,
        }


def search_chunks(
    *,
    collection_slug: str,
    query: str,
    query_embedding: list[float] | None,
    retrieval_channels: list[str],
    top_k: int,
    access_tiers: list[str],
    metadata_filter: dict[str, Any] | None,
    knowledge_types: list[str] | None,
    as_of: date,
    actor: str,
) -> list[dict[str, Any]]:
    tier_values = access_tiers or ["public", "internal", "confidential"]
    metadata = json.dumps(metadata_filter, ensure_ascii=False) if metadata_filter else None
    type_values = knowledge_types or None
    candidate_limit = max(top_k * 4, 20)
    with connection() as conn, conn.transaction():
        collection = _collection(conn, collection_slug)
        candidate_ctes: list[str] = []
        candidate_names: list[str] = []
        channel_parameters: list[Any] = []

        if "exact" in retrieval_channels:
            candidate_names.append("exact")
            candidate_ctes.append(
                """
                exact AS (
                  SELECT e.chunk_id,
                         row_number() OVER (
                           ORDER BY CASE
                             WHEN e.external_id = %s OR e.asset_id = %s THEN 0
                             WHEN lower(e.title) = lower(%s) THEN 1
                             ELSE 2
                           END,
                           similarity(e.title, %s) DESC,
                           e.chunk_index, e.chunk_id
                         ) AS position,
                         'exact'::text AS channel,
                         1.40::double precision AS weight
                    FROM eligible e
                   WHERE e.external_id = %s
                      OR e.asset_id = %s
                      OR lower(e.title) = lower(%s)
                      OR e.title %% %s
                   ORDER BY position
                   LIMIT %s
                )
                """
            )
            channel_parameters.extend([query] * 8 + [candidate_limit])

        if "lexical" in retrieval_channels:
            candidate_names.append("lexical")
            terms = chinese_query_terms(query)
            if terms:
                candidate_ctes.append(
                    """
                    lexical_terms AS (
                      SELECT unnest(%s::text[]) AS term
                    ), lexical_matches AS (
                      SELECT e.chunk_id, e.external_id, e.chunk_index,
                             length(e.content) AS content_length, t.term,
                             CASE WHEN strpos(lower(e.title), t.term) > 0
                                  THEN 3.0 ELSE 1.0 END AS title_weight
                        FROM eligible e CROSS JOIN lexical_terms t
                       WHERE strpos(lower(e.title || ' ' || e.content), t.term) > 0
                    ), lexical_frequency AS (
                      SELECT term, count(DISTINCT external_id) AS frequency
                        FROM lexical_matches GROUP BY term
                    ), lexical_scores AS (
                      SELECT m.chunk_id, min(m.chunk_index) AS chunk_index,
                             sum(m.title_weight * ln(1.0 +
                               (SELECT count(DISTINCT external_id) FROM eligible)
                               / f.frequency::double precision))
                             / sqrt(1.0 + max(m.content_length) / 2000.0) AS relevance
                        FROM lexical_matches m
                        JOIN lexical_frequency f USING (term)
                       GROUP BY m.chunk_id
                      HAVING count(*) >= %s
                    ), lexical AS (
                      SELECT chunk_id,
                             row_number() OVER (
                               ORDER BY relevance DESC, chunk_index, chunk_id
                             ) AS position,
                             'lexical'::text AS channel,
                             1.10::double precision AS weight
                        FROM lexical_scores
                       ORDER BY relevance DESC, chunk_index, chunk_id
                       LIMIT %s
                    )
                    """
                )
                channel_parameters.extend([terms, min(2, len(terms)), candidate_limit])
            else:
                candidate_ctes.append(
                    """
                    lexical AS (
                      SELECT e.chunk_id,
                             row_number() OVER (
                               ORDER BY similarity(e.title || ' ' || e.content, %s) DESC
                             ) AS position,
                             'lexical'::text AS channel,
                             1.10::double precision AS weight
                        FROM eligible e
                       WHERE (e.title || ' ' || e.content) %% %s
                       ORDER BY similarity(e.title || ' ' || e.content, %s) DESC
                       LIMIT %s
                    )
                    """
                )
                channel_parameters.extend([query, query, query, candidate_limit])

        if "semantic" in retrieval_channels:
            if query_embedding is None:
                raise ValueError("semantic retrieval requires a query embedding")
            vector = vector_literal(query_embedding)
            candidate_names.append("semantic")
            candidate_ctes.append(
                """
                semantic AS (
                  SELECT e.chunk_id,
                         row_number() OVER (ORDER BY e.embedding <=> %s::vector) AS position,
                         'semantic'::text AS channel,
                         1.00::double precision AS weight
                    FROM eligible e
                   ORDER BY e.embedding <=> %s::vector
                   LIMIT %s
                )
                """
            )
            channel_parameters.extend([vector, vector, candidate_limit])

        if "relationship" in retrieval_channels:
            candidate_names.append("relationship")
            candidate_ctes.append(
                """
                anchors AS (
                  SELECT DISTINCT e.external_id, e.asset_id, e.related_ids
                    FROM eligible e
                   WHERE e.external_id = %s
                      OR e.asset_id = %s
                      OR lower(e.title) = lower(%s)
                      OR e.title %% %s
                   ORDER BY e.external_id, e.asset_id, e.related_ids
                   LIMIT %s
                ), relation_ids AS (
                  SELECT a.external_id AS relation_id FROM anchors a
                  UNION
                  SELECT a.asset_id FROM anchors a WHERE a.asset_id IS NOT NULL
                  UNION
                  SELECT jsonb_array_elements_text(a.related_ids) FROM anchors a
                ), relationship_candidates AS (
                  SELECT DISTINCT e.chunk_id, e.chunk_index
                    FROM eligible e
                    JOIN relation_ids r
                      ON e.external_id = r.relation_id
                      OR e.asset_id = r.relation_id
                      OR e.related_ids ? r.relation_id
                ), relationship AS (
                  SELECT rc.chunk_id,
                         row_number() OVER (ORDER BY rc.chunk_index, rc.chunk_id) AS position,
                         'relationship'::text AS channel,
                         1.20::double precision AS weight
                    FROM relationship_candidates rc
                   ORDER BY position
                   LIMIT %s
                )
                """
            )
            channel_parameters.extend([query, query, query, query, candidate_limit, candidate_limit])

        if not candidate_names:
            raise ValueError("at least one retrieval channel is required")

        union_sql = " UNION ALL ".join(
            f"SELECT chunk_id, position, channel, weight FROM {name}"
            for name in candidate_names
        )
        optional_ctes = ",".join(candidate_ctes)
        rows = conn.execute(
            f"""
            WITH eligible AS (
              SELECT c.id AS chunk_id, c.chunk_index, c.content, c.embedding,
                     d.external_id, d.title, d.source_uri,
                     d.metadata AS document_metadata, d.access_tier, d.owner,
                     d.last_reviewed_at, d.updated_at, d.content_hash AS document_content_hash,
                     COALESCE(
                       d.metadata->>'id',
                       d.metadata#>>'{{asset_metadata,id}}'
                     ) AS asset_id,
                     CASE
                       WHEN jsonb_typeof(COALESCE(
                         d.metadata->'related_ids',
                         d.metadata#>'{{asset_metadata,related_ids}}',
                         d.metadata->'related',
                         d.metadata#>'{{asset_metadata,related}}'
                       )) = 'array'
                       THEN COALESCE(
                         d.metadata->'related_ids',
                         d.metadata#>'{{asset_metadata,related_ids}}',
                         d.metadata->'related',
                         d.metadata#>'{{asset_metadata,related}}'
                       )
                       ELSE '[]'::jsonb
                     END AS related_ids
                FROM kb_chunks c
                JOIN kb_documents d ON d.id = c.document_id
               WHERE d.collection_id = %s
                 AND d.status = 'active'
                 AND d.enabled
                 AND c.active
                 AND d.access_tier = ANY(%s)
                 AND (%s::jsonb IS NULL OR d.metadata @> %s::jsonb)
                 AND CASE
                   WHEN COALESCE(d.metadata->>'valid_from', d.metadata#>>'{{asset_metadata,valid_from}}')
                        ~ '^\\d{{4}}-\\d{{2}}-\\d{{2}}$'
                   THEN COALESCE(d.metadata->>'valid_from', d.metadata#>>'{{asset_metadata,valid_from}}')::date <= %s
                   ELSE TRUE
                 END
                 AND CASE
                   WHEN COALESCE(d.metadata->>'valid_until', d.metadata#>>'{{asset_metadata,valid_until}}')
                        ~ '^\\d{{4}}-\\d{{2}}-\\d{{2}}$'
                   THEN COALESCE(d.metadata->>'valid_until', d.metadata#>>'{{asset_metadata,valid_until}}')::date >= %s
                   ELSE TRUE
                 END
                 AND (
                   %s::text[] IS NULL
                   OR COALESCE(
                     d.metadata->'knowledge_types',
                     d.metadata#>'{{asset_metadata,knowledge_types}}',
                     jsonb_build_array(COALESCE(
                       d.metadata->>'knowledge_type',
                       d.metadata#>>'{{asset_metadata,knowledge_type}}'
                     ))
                   ) ?| %s::text[]
                 )
            ), {optional_ctes}, candidates AS (
              {union_sql}
            ), ranked AS (
              SELECT chunk_id,
                     SUM(weight / (60 + position)) AS score,
                     array_agg(DISTINCT channel ORDER BY channel) AS retrieval_channels
                FROM candidates
               GROUP BY chunk_id
            )
            SELECT r.score, r.retrieval_channels, e.chunk_id, e.document_content_hash, e.external_id, e.title,
                   e.source_uri, e.document_metadata, e.access_tier, e.owner,
                   e.last_reviewed_at, e.chunk_index, e.content
              FROM ranked r
              JOIN eligible e ON e.chunk_id = r.chunk_id
             ORDER BY r.score DESC, e.updated_at DESC,
                      e.external_id, e.chunk_index, e.chunk_id
             LIMIT %s
            """,
            (
                collection["id"],
                tier_values,
                metadata,
                metadata,
                as_of,
                as_of,
                type_values,
                type_values,
                *channel_parameters,
                top_k,
            ),
        ).fetchall()
        return rows


def record_context_feedback(
    *,
    collection_slug: str,
    actor: str,
    context_pack_id: UUID,
    outcome: str,
    reason_codes: list[str],
    human_review_required: bool,
) -> None:
    """Persist bounded outcome labels without raw prompts, chunks, or secrets."""

    with connection() as conn, conn.transaction():
        collection = _collection(conn, collection_slug)
        record_audit(
            conn,
            event_type="knowledge.context.feedback",
            actor=actor,
            collection_id=collection["id"],
            details={
                "context_pack_id": str(context_pack_id),
                "outcome": outcome,
                "reason_codes": sorted(set(reason_codes)),
                "human_review_required": human_review_required,
            },
        )


def record_read_event(
    *,
    collection_slug: str,
    actor: str,
    succeeded: bool,
    elapsed_ms: int,
    result_count: int = 0,
    error_type: str | None = None,
) -> None:
    with connection() as conn, conn.transaction():
        collection = conn.execute(
            "SELECT id FROM kb_collections WHERE slug = %s",
            (collection_slug,),
        ).fetchone()
        record_audit(
            conn,
            event_type="knowledge.read.succeeded" if succeeded else "knowledge.read.failed",
            actor=actor,
            collection_id=collection["id"] if collection else None,
            details={
                "elapsed_ms": max(0, elapsed_ms),
                "result_count": max(0, result_count),
                "error_type": error_type,
            },
        )


def knowledge_dashboard() -> dict[str, Any]:
    with connection() as conn:
        summary = conn.execute(
            """
            SELECT
              (SELECT count(*) FROM kb_collections WHERE status = 'active') AS collection_count,
              (SELECT count(*) FROM kb_documents WHERE status != 'deprecated') AS total_documents,
              (SELECT count(*) FROM kb_documents WHERE status != 'deprecated' AND enabled) AS enabled_documents,
              (SELECT count(*) FROM kb_documents WHERE status != 'deprecated' AND NOT enabled) AS disabled_documents,
              (SELECT count(*) FROM kb_chunks WHERE active) AS chunk_count,
              pg_database_size(current_database()) AS database_bytes
            """
        ).fetchone()
        metrics = conn.execute(
            """
            SELECT
              count(*) FILTER (
                WHERE event_type IN ('knowledge.searched', 'knowledge.read.succeeded')
              ) AS read_success_count,
              count(*) FILTER (WHERE event_type = 'knowledge.read.failed') AS read_failure_count,
              COALESCE(
                round(avg((details->>'elapsed_ms')::numeric) FILTER (
                  WHERE event_type IN ('knowledge.read.succeeded', 'knowledge.read.failed')
                    AND details ? 'elapsed_ms'
                )),
                0
              )::bigint AS average_read_ms
              FROM kb_audit_events
            """
        ).fetchone()
        documents = conn.execute(
            """
            SELECT d.id, d.title, d.source_uri, d.owner, d.status, d.access_tier,
                   d.enabled, d.updated_at,
                   count(c.id) FILTER (WHERE c.active) AS chunk_count,
                   COALESCE(sum(c.approximate_tokens) FILTER (WHERE c.active), 0) AS approximate_tokens
              FROM kb_documents d
              LEFT JOIN kb_chunks c ON c.document_id = d.id
             WHERE d.status != 'deprecated'
             GROUP BY d.id
             ORDER BY d.enabled DESC, d.updated_at DESC, d.title ASC
            """
        ).fetchall()
        return {
            **summary,
            **metrics,
            "documents": documents,
        }


def knowledge_overview(*, document_id: UUID) -> dict[str, Any]:
    with connection() as conn:
        document = conn.execute(
            """
            SELECT d.id, d.title, d.language, d.source_uri, d.updated_at, r.content
              FROM kb_documents d
              JOIN kb_document_revisions r
                ON r.document_id = d.id
               AND r.revision_number = d.current_revision
               AND r.active
             WHERE d.id = %s
               AND d.status != 'deprecated'
            """,
            (document_id,),
        ).fetchone()
        if document is None:
            raise KeyError(f"Unknown knowledge document: {document_id}")
        return {
            "document_id": document["id"],
            "title": document["title"],
            "language": document["language"],
            "overview": extract_overview(document["content"]),
            "source_uri": document["source_uri"],
            "updated_at": document["updated_at"],
        }


def set_document_enabled(*, document_id: UUID, enabled: bool, actor: str) -> None:
    with connection() as conn, conn.transaction():
        document = conn.execute(
            """
            UPDATE kb_documents
               SET enabled = %s, updated_at = %s
             WHERE id = %s AND status != 'deprecated'
         RETURNING id, collection_id, external_id
            """,
            (enabled, utc_now(), document_id),
        ).fetchone()
        if document is None:
            raise KeyError(f"Unknown knowledge document: {document_id}")
        record_audit(
            conn,
            event_type="knowledge.enabled" if enabled else "knowledge.disabled",
            actor=actor,
            collection_id=document["collection_id"],
            document_id=document["id"],
            details={"external_id": document["external_id"], "enabled": enabled},
        )


def stale_documents(*, collection_slug: str, overdue_days: int) -> list[dict[str, Any]]:
    with connection() as conn:
        collection = _collection(conn, collection_slug)
        return conn.execute(
            """
            SELECT external_id, title, owner, access_tier, source_uri, last_reviewed_at,
                   CURRENT_DATE - last_reviewed_at AS overdue_days
              FROM kb_documents
             WHERE collection_id = %s
               AND status = 'active'
               AND last_reviewed_at IS NOT NULL
               AND last_reviewed_at < CURRENT_DATE - %s
             ORDER BY last_reviewed_at ASC, title ASC
            """,
            (collection["id"], overdue_days),
        ).fetchall()


def health_snapshot() -> dict[str, Any]:
    with connection() as conn:
        return conn.execute(
            """
            SELECT
              (SELECT count(*) FROM kb_collections WHERE status = 'active') AS collection_count,
              (SELECT count(*) FROM kb_documents WHERE status = 'active' AND enabled) AS document_count,
              (SELECT count(*) FROM kb_documents WHERE status != 'deprecated' AND NOT enabled) AS disabled_document_count,
              (SELECT count(*) FROM kb_chunks WHERE active) AS chunk_count
            """
        ).fetchone()
