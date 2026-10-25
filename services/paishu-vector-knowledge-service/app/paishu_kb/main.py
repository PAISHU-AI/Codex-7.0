from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
import hmac
from time import perf_counter
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

from . import db
from .chunking import chunk_text
from .config import get_settings
from .embeddings import get_embedding_engine
from .reranking import get_reranker, RerankingUnavailable
from .knowledge_os import (
    ConsumerProfile,
    KnowledgeType,
    RetrievalMode,
    build_context_pack,
    governance_rerank,
    route_query,
    route_without_semantic,
)


AccessTier = Literal["public", "internal", "confidential"]
DocumentStatus = Literal["draft", "review", "active", "deprecated"]


class CollectionCreate(BaseModel):
    slug: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{1,62}$")
    name: str = Field(min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    default_access_tier: AccessTier = "internal"


class DocumentUpsert(BaseModel):
    collection_slug: str | None = Field(default=None, pattern=r"^[a-z0-9][a-z0-9-]{1,62}$")
    external_id: str = Field(min_length=1, max_length=500)
    title: str = Field(min_length=1, max_length=500)
    content: str = Field(min_length=1, max_length=2_000_000)
    source_uri: str = Field(min_length=1, max_length=2000)
    metadata: dict[str, Any] = Field(default_factory=dict)
    owner: str = Field(min_length=1, max_length=200)
    status: DocumentStatus = "active"
    access_tier: AccessTier = "internal"
    language: str = Field(default="zh-CN", min_length=2, max_length=32)
    last_reviewed_at: date | None = None


class SearchRequest(BaseModel):
    collection_slug: str | None = Field(default=None, pattern=r"^[a-z0-9][a-z0-9-]{1,62}$")
    query: str = Field(min_length=2, max_length=3000)
    top_k: int = Field(default=5, ge=1, le=20)
    access_tiers: list[AccessTier] = Field(default_factory=lambda: ["public", "internal", "confidential"])
    metadata_filter: dict[str, Any] | None = None
    retrieval_mode: RetrievalMode = "auto"
    knowledge_types: list[KnowledgeType] = Field(default_factory=list)
    as_of: date = Field(default_factory=date.today)


class ContextCompileRequest(SearchRequest):
    task: str = Field(min_length=2, max_length=1000)
    consumer_profile: ConsumerProfile = "qa"
    max_context_chars: int = Field(default=12_000, ge=1000, le=50_000)
    required_entities: list[Annotated[str, Field(min_length=1, max_length=200, pattern=r"\S")]] = Field(default_factory=list, max_length=16)


class ContextFeedback(BaseModel):
    collection_slug: str | None = Field(default=None, pattern=r"^[a-z0-9][a-z0-9-]{1,62}$")
    context_pack_id: UUID
    outcome: Literal["helpful", "unhelpful", "failed", "needs_review"]
    reason_codes: list[str] = Field(default_factory=list, max_length=12)
    human_review_required: bool = False


class KnowledgeStateUpdate(BaseModel):
    enabled: bool


def _actor_from_token(token: str) -> str:
    # Do not store the token itself in audit records.
    return "local-service-token"


def require_api_token(x_paishu_kb_token: str | None = Header(default=None)) -> str:
    expected = get_settings().api_token
    if not x_paishu_kb_token or not hmac.compare_digest(x_paishu_kb_token, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid knowledge service token")
    return _actor_from_token(x_paishu_kb_token)


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    db.open_pool(settings)
    db.verify_database(settings)
    db.ensure_default_collection(settings)
    try:
        yield
    finally:
        db.close_pool()


app = FastAPI(
    title="PAISHU Global Vector Knowledge Service",
    version="2.0.0",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, Any]:
    settings = get_settings()
    try:
        engine = get_reranker()
        reranking_status = {"configured": engine is not None,
                            "model": engine.policy['model'] if engine else None,
                            "confidential_external_processing": False}
    except RerankingUnavailable as error:
        reranking_status = {"configured": True, "available": False, "reason": str(error)}
    return {
        "status": "ok",
        "reranking": reranking_status,
        "service": "paishu-vector-knowledge-service",
        "default_collection": settings.default_collection,
        "embedding_provider": settings.embedding_provider,
        "embedding_model": settings.embedding_model,
        "embedding_dimensions": settings.embedding_dimensions,
        "storage": db.health_snapshot(),
    }


@app.get("/v1/collections")
def collections(_: str = Depends(require_api_token)) -> dict[str, Any]:
    return {"collections": db.list_collections()}


@app.get("/v1/dashboard")
def dashboard(_: str = Depends(require_api_token)) -> dict[str, Any]:
    return {
        "refreshed_at": datetime.now(timezone.utc),
        "service_status": "ok",
        "messages": [],
        **db.knowledge_dashboard(),
    }


@app.patch("/v1/documents/{document_id}/enabled")
def update_document_state(
    document_id: UUID,
    payload: KnowledgeStateUpdate,
    actor: str = Depends(require_api_token),
) -> dict[str, Any]:
    try:
        db.set_document_enabled(document_id=document_id, enabled=payload.enabled, actor=actor)
        return {
            "refreshed_at": datetime.now(timezone.utc),
            "service_status": "ok",
            "messages": [],
            **db.knowledge_dashboard(),
        }
    except KeyError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@app.get("/v1/documents/{document_id}/overview")
def document_overview(
    document_id: UUID,
    _: str = Depends(require_api_token),
) -> dict[str, Any]:
    try:
        return db.knowledge_overview(document_id=document_id)
    except KeyError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@app.post("/v1/collections", status_code=status.HTTP_201_CREATED)
def create_collection(payload: CollectionCreate, actor: str = Depends(require_api_token)) -> dict[str, Any]:
    try:
        collection = db.create_collection(
            slug=payload.slug,
            name=payload.name,
            description=payload.description,
            access_tier=payload.default_access_tier,
            settings=get_settings(),
        )
        return {"collection": collection}
    except Exception as error:
        if "duplicate key" in str(error).lower():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="collection slug already exists") from error
        raise


@app.get("/v1/documents/manifest")
def document_manifest(
    collection_slug: str | None = None, _: str = Depends(require_api_token)
) -> dict[str, Any]:
    collection_slug = collection_slug or get_settings().default_collection
    try:
        return {
            "collection_slug": collection_slug,
            "content_hashes": db.document_content_manifest(collection_slug),
        }
    except KeyError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@app.post("/v1/documents/upsert")
def upsert_document(payload: DocumentUpsert, actor: str = Depends(require_api_token)) -> dict[str, Any]:
    try:
        collection_slug = payload.collection_slug or get_settings().default_collection
        chunks = chunk_text(payload.content)
        if not chunks:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="document contains no indexable text")
        texts = [f"{payload.title}\n\n{chunk.content}" for chunk in chunks]
        result = db.upsert_document(
            collection_slug=collection_slug,
            external_id=payload.external_id,
            title=payload.title,
            content=payload.content,
            source_uri=payload.source_uri,
            metadata=payload.metadata,
            owner=payload.owner,
            status=payload.status,
            access_tier=payload.access_tier,
            language=payload.language,
            last_reviewed_at=payload.last_reviewed_at,
            embeddings=get_embedding_engine().passages(texts),
            actor=actor,
        )
        return result
    except KeyError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error


def _execute_search(payload: SearchRequest, actor: str) -> dict[str, Any]:
    started = perf_counter()
    collection_slug = payload.collection_slug or get_settings().default_collection
    route = route_query(payload.query, payload.retrieval_mode)
    fallback: dict[str, Any] | None = None
    try:
        query_embedding: list[float] | None = None
        if route.requires_embedding:
            try:
                query_embedding = get_embedding_engine().query(payload.query)
            except Exception as error:
                if payload.retrieval_mode == "semantic":
                    raise
                route = route_without_semantic(route, "embedding_unavailable_local_fallback")
                fallback = {
                    "applied": True,
                    "from": "semantic",
                    "to": list(route.channels),
                    "error_type": type(error).__name__,
                }
        reranking: dict[str, Any] = {"status": "not_configured", "applied": False}
        engine = None
        try:
            engine = get_reranker()
            if engine is not None and engine.policy['collection_slug'] != collection_slug:
                raise RerankingUnavailable('collection outside approved rerank scope')
        except RerankingUnavailable as error:
            reranking = {"status": "unavailable", "applied": False, "reason": str(error)}
            engine = None

        def retrieve(limit: int) -> list[dict[str, Any]]:
            return governance_rerank(db.search_chunks(
                collection_slug=collection_slug,
                query=payload.query,
                query_embedding=query_embedding,
                retrieval_channels=list(route.channels),
                top_k=limit,
                access_tiers=payload.access_tiers,
                metadata_filter=payload.metadata_filter,
                knowledge_types=payload.knowledge_types,
                as_of=payload.as_of,
                actor=actor,
            ), as_of=payload.as_of)

        if engine is None:
            results = retrieve(payload.top_k)
        else:
            candidates = retrieve(512)[:100]
            try:
                results, reranking = engine.rerank(payload.query, candidates, payload.top_k)
                reranking['applied'] = True
            except RerankingUnavailable as error:
                results = retrieve(payload.top_k)
                reranking = {"status": "unavailable", "applied": False, "reason": str(error),
                             "confidential_sent": False, "retry": False}
        db.record_read_event(
            collection_slug=collection_slug,
            actor=actor,
            succeeded=True,
            elapsed_ms=round((perf_counter() - started) * 1000),
            result_count=len(results),
        )
        return {
            "query_route": route.to_dict(),
            "fallback": fallback,
            "reranking": reranking,
            "as_of": payload.as_of,
            "results": results,
        }
    except KeyError as error:
        db.record_read_event(
            collection_slug=collection_slug,
            actor=actor,
            succeeded=False,
            elapsed_ms=round((perf_counter() - started) * 1000),
            error_type=type(error).__name__,
        )
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except Exception as error:
        try:
            db.record_read_event(
                collection_slug=collection_slug,
                actor=actor,
                succeeded=False,
                elapsed_ms=round((perf_counter() - started) * 1000),
                error_type=type(error).__name__,
            )
        except Exception:
            pass
        raise


@app.post("/v1/search")
def search(payload: SearchRequest, actor: str = Depends(require_api_token)) -> dict[str, Any]:
    return _execute_search(payload, actor)


@app.post("/v1/context/compile")
def compile_context(
    payload: ContextCompileRequest,
    actor: str = Depends(require_api_token),
) -> dict[str, Any]:
    search_result = _execute_search(payload, actor)
    route = route_query(payload.query, payload.retrieval_mode)
    if search_result["fallback"]:
        route = route_without_semantic(route, "embedding_unavailable_local_fallback")
    pack = build_context_pack(
        query=payload.query,
        task=payload.task,
        route=route,
        results=search_result["results"],
        consumer_profile=payload.consumer_profile,
        max_context_chars=payload.max_context_chars,
        as_of=payload.as_of,
        required_entities=payload.required_entities,
    )
    pack['reranking'] = search_result.get('reranking') or {'status': 'not_configured', 'applied': False}
    if pack['reranking']['status'] == 'unavailable':
        pack['review']['required'] = True
        pack['review']['reason_codes'] = sorted(set(pack['review']['reason_codes']) | {'reranking_unavailable'})
    return pack


@app.post("/v1/context/feedback", status_code=status.HTTP_202_ACCEPTED)
def context_feedback(
    payload: ContextFeedback,
    actor: str = Depends(require_api_token),
) -> dict[str, Any]:
    collection_slug = payload.collection_slug or get_settings().default_collection
    db.record_context_feedback(
        collection_slug=collection_slug,
        actor=actor,
        context_pack_id=payload.context_pack_id,
        outcome=payload.outcome,
        reason_codes=payload.reason_codes,
        human_review_required=payload.human_review_required,
    )
    return {
        "accepted": True,
        "context_pack_id": payload.context_pack_id,
        "mutation_authority": False,
    }


@app.get("/v1/governance/stale")
def stale(
    collection_slug: str | None = None,
    overdue_days: int = 180,
    _: str = Depends(require_api_token),
) -> dict[str, Any]:
    if not 1 <= overdue_days <= 730:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="overdue_days must be 1..730")
    collection_slug = collection_slug or get_settings().default_collection
    try:
        return {
            "collection_slug": collection_slug,
            "overdue_days": overdue_days,
            "documents": db.stale_documents(
                collection_slug=collection_slug,
                overdue_days=overdue_days,
            ),
        }
    except KeyError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
