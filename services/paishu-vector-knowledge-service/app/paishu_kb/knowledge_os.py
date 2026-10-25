from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime
import re
from typing import Any, Iterable, Literal, Mapping
from uuid import uuid4

from .evidence_gate import assess_entity_evidence


KnowledgeType = Literal["fact", "judgment", "action"]
RetrievalMode = Literal["auto", "exact", "lexical", "semantic", "relationship", "hybrid"]
ConsumerProfile = Literal["qa", "writing", "research", "digital_employee"]

VALID_KNOWLEDGE_TYPES = frozenset({"fact", "judgment", "action"})
VALID_RETRIEVAL_MODES = frozenset(
    {"auto", "exact", "lexical", "semantic", "relationship", "hybrid"}
)
VALID_CONSUMER_PROFILES = frozenset({"qa", "writing", "research", "digital_employee"})

_IDENTIFIER_RE = re.compile(
    r"(?:\b[A-Z][A-Z0-9_-]{2,}\b|\b[A-Za-z]+-\d{2,}\b|\b\d{2,}(?:\.\d+){1,}\b)"
)
_RELATIONSHIP_TERMS = (
    "关系",
    "关联",
    "依赖",
    "前置",
    "后续",
    "上游",
    "下游",
    "影响",
    "负责人",
    "归属",
    "related",
    "depends on",
    "upstream",
    "downstream",
)


@dataclass(frozen=True)
class QueryRoute:
    requested_mode: str
    resolved_mode: str
    channels: tuple[str, ...]
    reasons: tuple[str, ...]

    @property
    def requires_embedding(self) -> bool:
        return "semantic" in self.channels

    def to_dict(self) -> dict[str, Any]:
        return asdict(self) | {"requires_embedding": self.requires_embedding}


def route_query(query: str, requested_mode: str = "auto") -> QueryRoute:
    """Choose fixed retrieval channels without calling a model.

    Auto-routing is deliberately conservative: identifiers and quoted exact
    names preserve lexical precision, relationship questions add governed
    relation expansion, and ordinary natural-language questions use hybrid
    retrieval. Callers may always request a fixed mode for evaluation.
    """

    normalized = " ".join(query.split()).strip()
    if not normalized:
        raise ValueError("query must not be empty")
    if requested_mode not in VALID_RETRIEVAL_MODES:
        raise ValueError(f"unsupported retrieval mode: {requested_mode}")

    if requested_mode != "auto":
        channels = {
            "exact": ("exact", "lexical"),
            "lexical": ("lexical", "exact"),
            "semantic": ("semantic", "lexical"),
            "relationship": ("relationship", "exact", "lexical", "semantic"),
            "hybrid": ("exact", "lexical", "semantic", "relationship"),
        }[requested_mode]
        return QueryRoute(requested_mode, requested_mode, channels, ("explicit_mode",))

    lowered = normalized.casefold()
    if any(term in lowered for term in _RELATIONSHIP_TERMS):
        return QueryRoute(
            "auto",
            "relationship",
            ("relationship", "exact", "lexical", "semantic"),
            ("relationship_intent", "hybrid_fallback"),
        )
    if _IDENTIFIER_RE.search(normalized) or (
        len(normalized) <= 48
        and ((normalized.startswith(('"', "“", "'")) and normalized.endswith(('"', "”", "'")))
             or normalized.count("/") >= 1)
    ):
        return QueryRoute(
            "auto",
            "exact",
            ("exact", "lexical"),
            ("identifier_or_exact_phrase",),
        )
    return QueryRoute(
        "auto",
        "hybrid",
        ("exact", "lexical", "semantic", "relationship"),
        ("natural_language_query",),
    )


def route_without_semantic(route: QueryRoute, reason: str) -> QueryRoute:
    """Fail soft to local channels when an automatic embedding call is unavailable."""

    channels = tuple(channel for channel in route.channels if channel != "semantic")
    resolved = route.resolved_mode if route.resolved_mode != "semantic" else "lexical"
    return QueryRoute(
        route.requested_mode,
        resolved,
        channels or ("lexical",),
        (*route.reasons, reason),
    )


def flattened_metadata(row: Mapping[str, Any]) -> dict[str, Any]:
    raw = row.get("document_metadata") or row.get("metadata") or {}
    if not isinstance(raw, Mapping):
        return {}
    nested = raw.get("asset_metadata")
    combined = dict(nested) if isinstance(nested, Mapping) else {}
    combined.update(raw)
    combined.pop("asset_metadata", None)
    return combined


def knowledge_types_from(row: Mapping[str, Any]) -> list[str]:
    metadata = flattened_metadata(row)
    values = metadata.get("knowledge_types", metadata.get("knowledge_type", []))
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list):
        return []
    return sorted({value for value in values if value in VALID_KNOWLEDGE_TYPES})


def _date_value(value: Any) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def verify_source(row: Mapping[str, Any], as_of: date) -> dict[str, Any]:
    """Verify traceability and governance metadata, not the truth of the source text."""

    metadata = flattened_metadata(row)
    issues: list[str] = []
    if not str(row.get("source_uri") or "").strip():
        issues.append("missing_source_uri")
    if not str(row.get("owner") or "").strip():
        issues.append("missing_owner")
    if not knowledge_types_from(row):
        issues.append("untyped_legacy_knowledge")

    valid_from = _date_value(metadata.get("effective_from") or metadata.get("valid_from"))
    valid_until = _date_value(metadata.get("effective_until") or metadata.get("valid_until"))
    review_due_at = _date_value(metadata.get("review_due_at"))
    if valid_from and valid_from > as_of:
        issues.append("not_yet_effective")
    if valid_until and valid_until < as_of:
        issues.append("expired")
    if review_due_at and review_due_at < as_of:
        issues.append("review_overdue")

    source_refs = metadata.get("source_ref")
    if not source_refs:
        issues.append("missing_source_ref")
    source_ids = metadata.get("source_ids")
    if not isinstance(source_ids, list) or not any(
        isinstance(source_id, str) and source_id.strip() for source_id in source_ids
    ):
        issues.append("missing_source_ids")

    return {
        "source_traceable": not any(
            issue in {"missing_source_uri", "missing_source_ref", "missing_source_ids"}
            for issue in issues
        ),
        "governance_eligible": not any(
            issue in {"missing_source_uri", "missing_owner", "not_yet_effective", "expired"}
            for issue in issues
        ),
        "verification_issues": issues,
    }


def governance_rerank(
    rows: Iterable[Mapping[str, Any]], *, as_of: date | None = None
) -> list[dict[str, Any]]:
    """Apply a small transparent governance bonus after retrieval fusion."""

    evaluation_date = as_of or date.today()
    ranked: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        verification = verify_source(item, evaluation_date)
        channels = item.get("retrieval_channels") or []
        if isinstance(channels, str):
            channels = [channels]
        base_score = float(item.get("score") or 0.0)
        bonus = 0.0
        if verification["source_traceable"]:
            bonus += 0.002
        if verification["governance_eligible"]:
            bonus += 0.002
        if knowledge_types_from(item):
            bonus += 0.001
        if "exact" in channels:
            bonus += 0.001
        item.update(verification)
        item["knowledge_types"] = knowledge_types_from(item)
        item["retrieval_channels"] = sorted(set(channels))
        item["retrieval_score"] = base_score
        item["governance_score"] = round(base_score + bonus, 8)
        ranked.append(item)
    ranked.sort(
        key=lambda item: (
            item["governance_eligible"],
            item["governance_score"],
            bool(item["source_traceable"]),
        ),
        reverse=True,
    )
    return ranked


def build_context_pack(
    *,
    query: str,
    task: str,
    route: QueryRoute,
    results: Iterable[Mapping[str, Any]],
    consumer_profile: str = "qa",
    max_context_chars: int = 12_000,
    as_of: date | None = None,
    required_entities: Iterable[str] = (),
) -> dict[str, Any]:
    """Compile retrieval results into a bounded, source-cited context contract."""

    if consumer_profile not in VALID_CONSUMER_PROFILES:
        raise ValueError(f"unsupported consumer profile: {consumer_profile}")
    if max_context_chars < 1000:
        raise ValueError("max_context_chars must be at least 1000")

    evaluation_date = as_of or date.today()
    context_items: list[dict[str, Any]] = []
    citations: list[dict[str, Any]] = []
    remaining = max_context_chars
    for position, raw in enumerate(results, start=1):
        row = dict(raw)
        metadata = flattened_metadata(row)
        content = str(row.get("content") or "").strip()
        scope_evidence = row.get("scope_evidence") or []
        scope_text = "\n\n".join(
            evidence["text"] for evidence in scope_evidence
            if isinstance(evidence, Mapping) and isinstance(evidence.get("text"), str)
        )
        if scope_text and scope_text not in content:
            content = scope_text + "\n\n" + content
        if not content or remaining <= 0:
            continue
        excerpt = content[:remaining]
        remaining -= len(excerpt)
        citation_id = f"S{position}"
        source_ids = metadata.get("source_ids")
        if not isinstance(source_ids, list):
            source_ids = []
        source_ids = [
            source_id.strip()
            for source_id in source_ids
            if isinstance(source_id, str) and source_id.strip()
        ]
        source_date = _date_value(metadata.get("source_date"))
        last_verified_at = _date_value(metadata.get("last_verified_at"))
        review_due_at = _date_value(metadata.get("review_due_at"))
        citations.append(
            {
                "citation_id": citation_id,
                "title": row.get("title"),
                "knowledge_id": metadata.get("knowledge_id") or metadata.get("id"),
                "knowledge_file": metadata.get("canonical_document") or metadata.get("relative_path"),
                "source_ids": source_ids,
                "source_ref": metadata.get("source_ref"),
                "source_date": source_date.isoformat() if source_date else None,
                "last_verified_at": last_verified_at.isoformat() if last_verified_at else None,
                "review_due_at": review_due_at.isoformat() if review_due_at else None,
                "freshness_status": metadata.get("freshness_status"),
                "status": metadata.get("status"),
                "source_uri": row.get("source_uri"),
                "owner": row.get("owner"),
                "last_reviewed_at": row.get("last_reviewed_at"),
                "source_traceable": bool(row.get("source_traceable")),
                "verification_issues": row.get("verification_issues") or [],
            }
        )
        context_items.append(
            {
                "citation_id": citation_id,
                "knowledge_types": row.get("knowledge_types") or knowledge_types_from(row),
                "retrieval_channels": row.get("retrieval_channels") or [],
                "governance_score": row.get("governance_score", row.get("score")),
                "content": excerpt,
                "verification_issues": row.get("verification_issues") or [],
            }
        )

    issues = sorted(
        {
            issue
            for item in context_items
            for issue in item.get("verification_issues", [])
        }
    )
    entity_evidence = assess_entity_evidence(query, context_items, citations, required_entities)
    if not context_items:
        issues = sorted(set(issues) | {"no_context"})
    if entity_evidence["missing_entities"]:
        issues = sorted(set(issues) | {"missing_entity_evidence"})
    requires_review = not context_items or bool(issues)
    if consumer_profile == "digital_employee":
        requires_review = True

    return {
        "schema_version": "paishu-context-pack/v1",
        "context_pack_id": str(uuid4()),
        "compiled_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "as_of": evaluation_date.isoformat(),
        "task": task,
        "query": query,
        "consumer_profile": consumer_profile,
        "query_route": route.to_dict(),
        "authority": {
            "source_of_truth": "governed_source_assets",
            "retrieval_projection_is_authority": False,
        },
        "context_items": context_items,
        "citations": citations,
        "entity_evidence": entity_evidence,
        "constraints": {
            "answer_only_from_context": True,
            "cite_source_ids": True,
            "execution_authority": False,
            "human_approval_required": consumer_profile == "digital_employee",
            "abstain_from_entity_specific_claims": bool(entity_evidence["missing_entities"]),
            "verify_each_claim_against_cited_excerpt": True,
            "abstain_on_unsupported_claims": True,
        },
        "review": {
            "required": requires_review,
            "reason_codes": issues or (["no_context"] if not context_items else []),
        },
    }
