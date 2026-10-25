#!/usr/bin/env python3
"""Validate a commerce-master-kb artifact and its optional stage 1-3 lineage."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from decimal import Decimal, InvalidOperation
from pathlib import Path
from types import ModuleType
from typing import Any


SCHEMA = "commerce-content-pipeline/v1"
ARTIFACT_TYPE = "commerce-master-kb"
STATUSES = {"ready", "needs-input", "needs-review"}
ENVELOPE_FIELDS = {
    "schema_version",
    "artifact_type",
    "artifact_id",
    "source_refs",
    "assumptions",
    "unknowns",
    "warnings",
    "status",
    "payload",
}
PAYLOAD_FIELDS = {
    "product_or_service_name",
    "source_registry",
    "facts",
    "modules",
    "audience_terms",
    "pain_terms",
    "category_terms",
    "verified_numbers",
    "claims",
    "diagnosis",
    "downstream_readiness",
    "upstream_evidence_projection",
}
MODULES = {
    "basic_info",
    "customer_profile",
    "competitor_comparison",
    "transaction_cases",
    "sales_faq",
    "content_materials",
}
MODULE_STATUSES = {"complete", "partial", "missing"}
PRIORITIES = {"high", "medium", "low"}
HOOK_INPUT_BUCKETS = {
    "audience_terms",
    "pain_terms",
    "category_terms",
    "verified_numbers",
    "claims",
}
HOOK_BLOCKERS = HOOK_INPUT_BUCKETS | {"source_conflict", "compliance_review"}
PROJECTION_BUCKETS = {
    "review_themes",
    "niche_entries",
    "whitespace_candidates",
    "priority_directions",
}
UPSTREAM_SKILLS = {
    "review-pain-map": "extract-ecommerce-review-pains",
    "niche-entry-map": "identify-ecommerce-niche-angles",
    "content-whitespace-map": "map-ecommerce-content-whitespace",
}
UPSTREAM_ORDER = (
    "review-pain-map",
    "niche-entry-map",
    "content-whitespace-map",
)
KEBAB_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
UUID_ID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)
NUMBER_TOKEN = re.compile(
    r"(?<![\d.])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?![\d.])"
)
SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")
UNIT_ALIASES = {
    "cny": {"cny", "rmb", "人民币", "元", "¥"},
    "rmb": {"cny", "rmb", "人民币", "元", "¥"},
    "%": {"%", "百分之", "percent", "percentage"},
    "percent": {"%", "百分之", "percent", "percentage"},
    "day": {"day", "days", "天", "日"},
    "days": {"day", "days", "天", "日"},
    "hour": {"hour", "hours", "hr", "hrs", "小时"},
    "hours": {"hour", "hours", "hr", "hrs", "小时"},
    "minute": {"minute", "minutes", "min", "mins", "分钟"},
    "minutes": {"minute", "minutes", "min", "mins", "分钟"},
    "second": {"second", "seconds", "sec", "secs", "秒"},
    "seconds": {"second", "seconds", "sec", "secs", "秒"},
    "kg": {"kg", "公斤", "千克"},
    "g": {"g", "克"},
    "ml": {"ml", "毫升"},
    "l": {"l", "升"},
    "year": {"year", "years", "年"},
    "month": {"month", "months", "月"},
}


def nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def valid_id(value: Any) -> bool:
    return nonempty(value) and len(value) <= 128 and bool(
        KEBAB_ID.fullmatch(value) or UUID_ID.fullmatch(value)
    )


def normalize_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def compact_text(value: str) -> str:
    return "".join(normalize_text(value).split())


def canonical_decimal(value: Any) -> str | None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        return None
    if not number.is_finite():
        return None
    text = format(number, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in {"-0", "+0", ""} else text


def numeric_tokens(text: str) -> set[str]:
    tokens: set[str] = set()
    for match in NUMBER_TOKEN.findall(unicodedata.normalize("NFKC", text)):
        try:
            value = Decimal(match.replace(",", ""))
        except InvalidOperation:
            continue
        canonical = format(value, "f")
        if "." in canonical:
            canonical = canonical.rstrip("0").rstrip(".")
        tokens.add("0" if canonical in {"-0", "+0", ""} else canonical)
    return tokens


def source_document_bytes_and_text(
    source_ref: str, value: Any, errors: list[str]
) -> tuple[bytes, str] | None:
    if isinstance(value, bytes):
        blob = value
    elif isinstance(value, str):
        blob = value.encode("utf-8")
    else:
        errors.append(
            f"source_documents[{source_ref!r}] must be UTF-8 text or bytes"
        )
        return None
    try:
        text = blob.decode("utf-8")
    except UnicodeDecodeError:
        errors.append(
            f"source_documents[{source_ref!r}] must be a UTF-8 evidence document"
        )
        return None
    return blob, text


def validate_string_array(
    data: dict[str, Any],
    key: str,
    errors: list[str],
    *,
    require_nonempty: bool = False,
) -> list[str]:
    values = data.get(key)
    if not isinstance(values, list):
        errors.append(f"{key} must be an array of non-empty strings")
        return []
    valid = [item for item in values if nonempty(item)]
    if len(valid) != len(values):
        errors.append(f"{key} must be an array of non-empty strings")
    if require_nonempty and not values:
        errors.append(f"{key} must be a non-empty array of non-empty strings")
    if len(valid) != len(set(valid)):
        errors.append(f"{key} must not contain duplicates")
    return valid


def validate_envelope(data: dict[str, Any], errors: list[str]) -> None:
    extra = sorted(set(data) - ENVELOPE_FIELDS)
    missing = sorted(ENVELOPE_FIELDS - set(data))
    if extra:
        errors.append(f"unsupported envelope fields: {', '.join(extra)}")
    if missing:
        errors.append(f"missing envelope fields: {', '.join(missing)}")
    if data.get("schema_version") != SCHEMA:
        errors.append(f"schema_version must be {SCHEMA}")
    if data.get("artifact_type") != ARTIFACT_TYPE:
        errors.append(f"artifact_type must be {ARTIFACT_TYPE}")
    if not valid_id(data.get("artifact_id")):
        errors.append("artifact_id must be kebab-case or UUID")
    validate_string_array(
        data,
        "source_refs",
        errors,
        require_nonempty=data.get("status") != "needs-input",
    )
    for key in ("assumptions", "unknowns", "warnings"):
        validate_string_array(data, key, errors)
    if data.get("status") not in STATUSES:
        errors.append("status must be ready, needs-input, or needs-review")
    elif data["status"] == "needs-input" and not data.get("unknowns"):
        errors.append("needs-input requires at least one unknown")
    elif data["status"] == "needs-review" and not (
        data.get("unknowns") or data.get("warnings")
    ):
        errors.append("needs-review requires at least one unknown or warning")


def load_sibling_validator(artifact_type: str) -> ModuleType:
    skill_name = UPSTREAM_SKILLS[artifact_type]
    path = (
        Path(__file__).resolve().parents[2]
        / skill_name
        / "scripts"
        / "validate_artifact.py"
    )
    if not path.is_file():
        raise FileNotFoundError(
            f"composed validation requires sibling validator: {path}"
        )
    spec = importlib.util.spec_from_file_location(
        f"commerce_pipeline_{artifact_type.replace('-', '_')}_validator", path
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load sibling validator: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_upstream_chain(
    upstreams: list[Any], source_refs: set[str], errors: list[str]
) -> dict[str, dict[str, Any]]:
    by_type: dict[str, dict[str, Any]] = {}
    for index, upstream in enumerate(upstreams):
        path = f"upstreams[{index}]"
        if not isinstance(upstream, dict):
            errors.append(f"{path} must be an object")
            continue
        artifact_type = upstream.get("artifact_type")
        if artifact_type not in UPSTREAM_SKILLS:
            errors.append(f"{path}.artifact_type is not a supported stage 1-3 artifact")
            continue
        if artifact_type in by_type:
            errors.append(f"duplicate upstream artifact_type: {artifact_type}")
            continue
        by_type[artifact_type] = upstream
        if upstream.get("schema_version") != SCHEMA:
            errors.append(f"{path}.schema_version is incompatible")
        if upstream.get("status") != "ready":
            errors.append(f"{path}.status must be ready")
        artifact_id = upstream.get("artifact_id")
        if not valid_id(artifact_id):
            errors.append(f"{path}.artifact_id must be kebab-case or UUID")
        elif f"artifact:{artifact_type}:{artifact_id}" not in source_refs:
            errors.append(
                f"source_refs must include upstream reference artifact:{artifact_type}:{artifact_id}"
            )

    if set(by_type) != set(UPSTREAM_ORDER):
        errors.append("composed execution requires all three ready stage 1-3 artifacts")
        return by_type

    expected_refs = {
        f"artifact:{kind}:{by_type[kind]['artifact_id']}" for kind in UPSTREAM_ORDER
    }
    declared_refs = {
        ref
        for ref in source_refs
        if any(ref.startswith(f"artifact:{kind}:") for kind in UPSTREAM_ORDER)
    }
    if declared_refs != expected_refs:
        errors.append("stage 1-3 artifact references must exactly match supplied upstream files")

    try:
        stage1_validator = load_sibling_validator("review-pain-map")
        stage2_validator = load_sibling_validator("niche-entry-map")
        stage3_validator = load_sibling_validator("content-whitespace-map")
    except (OSError, ImportError) as exc:
        errors.append(str(exc))
        return by_type

    checks = (
        (
            "review-pain-map",
            stage1_validator.validate_document(by_type["review-pain-map"]),
        ),
        (
            "niche-entry-map",
            stage2_validator.validate_document(
                by_type["niche-entry-map"], by_type["review-pain-map"]
            ),
        ),
        (
            "content-whitespace-map",
            stage3_validator.validate_document(
                by_type["content-whitespace-map"], by_type["niche-entry-map"]
            ),
        ),
    )
    for artifact_type, stage_errors in checks:
        errors.extend(f"upstream {artifact_type}: {error}" for error in stage_errors)
    return by_type


def fact_supports(
    fact_map: dict[str, dict[str, Any]],
    fact_id: Any,
    expected_source_ref: str,
    required_texts: list[str],
    path: str,
    errors: list[str],
) -> None:
    fact = fact_map.get(fact_id) if nonempty(fact_id) else None
    if fact is None:
        errors.append(f"{path} must reference an existing fact_id")
        return
    if fact.get("source_ref") != expected_source_ref:
        errors.append(f"{path} fact must cite {expected_source_ref}")
    statement = fact.get("statement", "")
    for required in required_texts:
        if nonempty(required) and compact_text(required) not in compact_text(statement):
            errors.append(f"{path} fact statement must preserve upstream text: {required}")


def validate_projection_records(
    records: Any,
    bucket: str,
    expected: list[dict[str, Any]],
    id_key: str,
    fact_map: dict[str, dict[str, Any]],
    source_ref: str,
    errors: list[str],
) -> None:
    if not isinstance(records, list):
        errors.append(f"upstream_evidence_projection.{bucket} must be an array")
        return
    expected_by_id = {item[id_key]: item for item in expected}
    observed: set[Any] = set()
    for index, record in enumerate(records):
        path = f"upstream_evidence_projection.{bucket}[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{path} must be an object")
            continue
        record_id = record.get(id_key)
        if record_id in observed:
            errors.append(f"{path}.{id_key} must be unique")
            continue
        observed.add(record_id)
        upstream = expected_by_id.get(record_id)
        if upstream is None:
            errors.append(f"{path}.{id_key} does not exist upstream")
            continue
        if bucket == "review_themes":
            if record.get("pain") != upstream.get("pain"):
                errors.append(f"{path}.pain must exactly preserve upstream pain")
            fact_supports(
                fact_map,
                record.get("fact_id"),
                source_ref,
                [upstream.get("pain", "")],
                f"{path}.fact_id",
                errors,
            )
        elif bucket == "niche_entries":
            for field in ("target_segment", "core_pain"):
                if record.get(field) != upstream.get(field):
                    errors.append(f"{path}.{field} must exactly preserve upstream {field}")
            fact_supports(
                fact_map,
                record.get("target_segment_fact_id"),
                source_ref,
                [upstream.get("target_segment", "")],
                f"{path}.target_segment_fact_id",
                errors,
            )
            fact_supports(
                fact_map,
                record.get("core_pain_fact_id"),
                source_ref,
                [upstream.get("core_pain", "")],
                f"{path}.core_pain_fact_id",
                errors,
            )
        elif bucket == "whitespace_candidates":
            for field in ("verdict", "rationale"):
                if record.get(field) != upstream.get(field):
                    errors.append(f"{path}.{field} must exactly preserve upstream {field}")
            fact_supports(
                fact_map,
                record.get("fact_id"),
                source_ref,
                [upstream.get("verdict", ""), upstream.get("rationale", "")],
                f"{path}.fact_id",
                errors,
            )
        else:
            for field in ("rank", "entry_id", "direction"):
                if record.get(field) != upstream.get(field):
                    errors.append(f"{path}.{field} must exactly preserve upstream {field}")
            fact_supports(
                fact_map,
                record.get("fact_id"),
                source_ref,
                [upstream.get("direction", "")],
                f"{path}.fact_id",
                errors,
            )
    if observed != set(expected_by_id):
        errors.append(
            f"upstream_evidence_projection.{bucket} must cover every upstream {id_key} exactly once"
        )


def validate_upstream_projection(
    projection: Any,
    upstream_by_type: dict[str, dict[str, Any]],
    fact_map: dict[str, dict[str, Any]],
    errors: list[str],
) -> None:
    if not isinstance(projection, dict):
        errors.append("payload.upstream_evidence_projection must be an object")
        return
    missing = sorted(PROJECTION_BUCKETS - set(projection))
    extra = sorted(set(projection) - PROJECTION_BUCKETS)
    if missing:
        errors.append("upstream_evidence_projection missing: " + ", ".join(missing))
    if extra:
        errors.append("upstream_evidence_projection has unsupported keys: " + ", ".join(extra))
    if not upstream_by_type:
        for bucket in PROJECTION_BUCKETS:
            if projection.get(bucket) != []:
                errors.append(
                    f"independent execution requires empty upstream_evidence_projection.{bucket}"
                )
        return
    if set(upstream_by_type) != set(UPSTREAM_ORDER):
        return

    stage1 = upstream_by_type["review-pain-map"]
    stage2 = upstream_by_type["niche-entry-map"]
    stage3 = upstream_by_type["content-whitespace-map"]
    stage1_ref = f"artifact:review-pain-map:{stage1['artifact_id']}"
    stage2_ref = f"artifact:niche-entry-map:{stage2['artifact_id']}"
    stage3_ref = f"artifact:content-whitespace-map:{stage3['artifact_id']}"
    validate_projection_records(
        projection.get("review_themes"),
        "review_themes",
        stage1["payload"].get("themes", []),
        "theme_id",
        fact_map,
        stage1_ref,
        errors,
    )
    validate_projection_records(
        projection.get("niche_entries"),
        "niche_entries",
        stage2["payload"].get("entries", []),
        "entry_id",
        fact_map,
        stage2_ref,
        errors,
    )
    validate_projection_records(
        projection.get("whitespace_candidates"),
        "whitespace_candidates",
        stage3["payload"].get("candidate_validations", []),
        "entry_id",
        fact_map,
        stage3_ref,
        errors,
    )
    validate_projection_records(
        projection.get("priority_directions"),
        "priority_directions",
        stage3["payload"].get("priority_directions", []),
        "rank",
        fact_map,
        stage3_ref,
        errors,
    )


def validate_number_binding(
    record: dict[str, Any],
    index: int,
    fact_map: dict[str, dict[str, Any]],
    errors: list[str],
) -> None:
    path = f"verified_numbers[{index}]"
    surface = record.get("surface")
    value = record.get("value")
    unit = record.get("unit")
    if not nonempty(surface):
        errors.append(f"{path}.surface is required")
        return
    canonical_value = canonical_decimal(value)
    if canonical_value is None:
        errors.append(f"{path}.value must be a finite numeric value")
    elif canonical_value not in numeric_tokens(surface):
        errors.append(f"{path}.value must exactly match a numeric token in surface")
    if not nonempty(unit) or not nonempty(record.get("meaning")):
        errors.append(f"{path} requires unit and meaning")
    fact_id = record.get("fact_id")
    fact = fact_map.get(fact_id) if nonempty(fact_id) else None
    if fact is None:
        return
    statement = fact.get("statement", "")
    if compact_text(surface) not in compact_text(statement):
        errors.append(
            f"{path}.surface must be preserved in its fact.statement after Unicode/whitespace normalization"
        )
    if nonempty(unit):
        normalized_unit = normalize_text(unit)
        aliases = UNIT_ALIASES.get(normalized_unit, {normalized_unit})
        surface_text = normalize_text(surface)
        if not any(alias in surface_text for alias in aliases):
            errors.append(f"{path}.unit must be expressed by surface")
        statement_text = normalize_text(statement)
        if not any(alias in statement_text for alias in aliases):
            errors.append(f"{path}.unit must be expressed by fact.statement")


def validate_downstream_readiness(
    readiness: Any,
    data_status: Any,
    bucket_counts: dict[str, int],
    errors: list[str],
) -> None:
    if not isinstance(readiness, dict) or set(readiness) != {"hook_script_forge"}:
        errors.append(
            "payload.downstream_readiness must contain only hook_script_forge"
        )
        return
    hook = readiness.get("hook_script_forge")
    if not isinstance(hook, dict):
        errors.append("downstream_readiness.hook_script_forge must be an object")
        return
    if set(hook) != {"status", "blocking_fields", "reason"}:
        errors.append(
            "hook_script_forge requires exactly status, blocking_fields, and reason"
        )
    status = hook.get("status")
    if status not in STATUSES:
        errors.append("hook_script_forge.status is invalid")
    blockers = validate_string_array(hook, "blocking_fields", errors)
    unknown_blockers = sorted(set(blockers) - HOOK_BLOCKERS)
    if unknown_blockers:
        errors.append(
            "hook_script_forge.blocking_fields contains unsupported values: "
            + ", ".join(unknown_blockers)
        )
    if not nonempty(hook.get("reason")):
        errors.append("hook_script_forge.reason is required")
    missing_inputs = {
        bucket for bucket in HOOK_INPUT_BUCKETS if bucket_counts.get(bucket, 0) == 0
    }
    if status == "ready":
        if data_status != "ready":
            errors.append("hook_script_forge cannot be ready unless commerce-master-kb is ready")
        if blockers:
            errors.append("hook_script_forge ready requires empty blocking_fields")
        if missing_inputs:
            errors.append(
                "hook_script_forge ready requires non-empty: "
                + ", ".join(sorted(missing_inputs))
            )
    elif status in {"needs-input", "needs-review"}:
        if not blockers:
            errors.append(f"hook_script_forge {status} requires blocking_fields")
        omitted = sorted(missing_inputs - set(blockers))
        if omitted:
            errors.append(
                "hook_script_forge.blocking_fields must list every empty script input: "
                + ", ".join(omitted)
            )


def validate(
    data: Any,
    upstreams: list[Any] | None = None,
    source_documents: dict[str, bytes | str] | None = None,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["artifact root must be an object"]
    validate_envelope(data, errors)
    upstreams = upstreams or []
    top_sources = (
        set(data.get("source_refs", []))
        if isinstance(data.get("source_refs"), list)
        else set()
    )
    declared_upstream_refs = {
        ref
        for ref in top_sources
        if isinstance(ref, str)
        and any(ref.startswith(f"artifact:{kind}:") for kind in UPSTREAM_ORDER)
    }
    upstream_by_type: dict[str, dict[str, Any]] = {}
    if upstreams:
        upstream_by_type = validate_upstream_chain(upstreams, top_sources, errors)
    elif declared_upstream_refs:
        errors.append("stage 1-3 artifact references require --upstream validation")

    if source_documents is None:
        source_documents = {}
    elif not isinstance(source_documents, dict):
        errors.append("source_documents must be a source_ref to UTF-8 document map")
        source_documents = {}
    decoded_documents: dict[str, tuple[bytes, str]] = {}
    for source_ref, document in source_documents.items():
        if not nonempty(source_ref):
            errors.append("source_documents keys must be non-empty source_ref strings")
            continue
        decoded = source_document_bytes_and_text(source_ref, document, errors)
        if decoded is not None:
            decoded_documents[source_ref] = decoded

    payload = data.get("payload")
    if not isinstance(payload, dict):
        return errors + ["payload must be an object"]
    missing_payload = sorted(PAYLOAD_FIELDS - set(payload))
    if missing_payload:
        errors.append("payload missing required fields: " + ", ".join(missing_payload))

    if data.get("status") != "needs-input" and not nonempty(
        payload.get("product_or_service_name")
    ):
        errors.append("payload.product_or_service_name is required")

    registry = payload.get("source_registry")
    registry_refs: set[str] = set()
    registry_map: dict[str, dict[str, Any]] = {}
    raw_registry: dict[str, dict[str, Any]] = {}
    if not isinstance(registry, list) or (
        not registry and data.get("status") != "needs-input"
    ):
        errors.append("payload.source_registry must be a non-empty array")
    else:
        for index, item in enumerate(registry):
            if not isinstance(item, dict):
                errors.append(f"source_registry[{index}] must be an object")
                continue
            ref = item.get("source_ref")
            if not nonempty(ref) or not nonempty(item.get("label")) or not nonempty(
                item.get("source_type")
            ):
                errors.append(
                    f"source_registry[{index}] requires source_ref, label, and source_type"
                )
            elif ref in registry_refs:
                errors.append(f"duplicate source_registry source_ref: {ref}")
            else:
                registry_refs.add(ref)
                registry_map[ref] = item
                if ref not in top_sources:
                    errors.append(
                        f"source_registry source_ref not declared in envelope: {ref}"
                    )
                is_artifact_ref = ref.startswith("artifact:")
                is_pipeline_artifact = item.get("source_type") == "pipeline-artifact"
                if is_artifact_ref != is_pipeline_artifact:
                    errors.append(
                        f"source_registry[{index}] artifact refs must use source_type pipeline-artifact and raw refs must not"
                    )
                if not is_pipeline_artifact:
                    raw_registry[ref] = item
                    content_sha256 = item.get("content_sha256")
                    evidence_excerpt = item.get("evidence_excerpt")
                    if not isinstance(content_sha256, str) or not SHA256_HEX.fullmatch(
                        content_sha256
                    ):
                        errors.append(
                            f"source_registry[{index}].content_sha256 must be lowercase SHA-256 for raw material"
                        )
                    if not nonempty(evidence_excerpt):
                        errors.append(
                            f"source_registry[{index}].evidence_excerpt is required for raw material"
                        )
                    document = decoded_documents.get(ref)
                    if document is None:
                        if data.get("status") == "ready":
                            errors.append(
                                f"ready raw source {ref} requires a matching source document"
                            )
                    else:
                        blob, source_text = document
                        actual_sha256 = hashlib.sha256(blob).hexdigest()
                        if content_sha256 != actual_sha256:
                            errors.append(
                                f"source_registry[{index}].content_sha256 does not match source document {ref}"
                            )
                        if nonempty(evidence_excerpt) and evidence_excerpt not in source_text:
                            errors.append(
                                f"source_registry[{index}].evidence_excerpt is not an exact substring of source document {ref}"
                            )
    unregistered_sources = sorted(top_sources - registry_refs)
    if unregistered_sources:
        errors.append(
            "source_registry must register every envelope source_ref: "
            + ", ".join(unregistered_sources)
        )
    unexpected_documents = sorted(set(decoded_documents) - set(raw_registry))
    if unexpected_documents:
        errors.append(
            "source documents may bind only declared raw-material refs; use --upstream for artifact refs: "
            + ", ".join(unexpected_documents)
        )

    facts = payload.get("facts")
    fact_map: dict[str, dict[str, Any]] = {}
    raw_fact_count = 0
    if not isinstance(facts, list):
        errors.append("payload.facts must be an array")
    else:
        for index, fact in enumerate(facts):
            if not isinstance(fact, dict):
                errors.append(f"facts[{index}] must be an object")
                continue
            fact_id, source_ref = fact.get("fact_id"), fact.get("source_ref")
            if not nonempty(fact_id) or not nonempty(fact.get("statement")) or not nonempty(
                fact.get("kind")
            ):
                errors.append(f"facts[{index}] requires fact_id, statement, and kind")
            elif fact_id in fact_map:
                errors.append(f"duplicate fact_id: {fact_id}")
            if not nonempty(source_ref) or source_ref not in registry_refs:
                errors.append(f"facts[{index}].source_ref must resolve in source_registry")
            if fact.get("verified") is not True:
                errors.append(f"facts[{index}].verified must be true")
            if nonempty(fact_id) and nonempty(source_ref):
                fact_map[fact_id] = fact
            registry_item = registry_map.get(source_ref)
            if registry_item is not None and registry_item.get("source_type") != "pipeline-artifact":
                raw_fact_count += 1
                excerpt = registry_item.get("evidence_excerpt")
                statement = fact.get("statement")
                if nonempty(statement) and nonempty(excerpt) and statement not in excerpt:
                    errors.append(
                        f"facts[{index}].statement must be an exact substring of its raw source evidence_excerpt"
                    )

    modules = payload.get("modules")
    module_map: dict[str, dict[str, Any]] = {}
    if not isinstance(modules, dict):
        errors.append("payload.modules must be an object")
    else:
        missing_modules = sorted(MODULES - set(modules))
        extra_modules = sorted(set(modules) - MODULES)
        if missing_modules:
            errors.append(f"payload.modules missing: {', '.join(missing_modules)}")
        if extra_modules:
            errors.append(
                f"payload.modules contains unsupported keys: {', '.join(extra_modules)}"
            )
        for module_name in MODULES & set(modules):
            module = modules[module_name]
            if not isinstance(module, dict):
                errors.append(f"modules.{module_name} must be an object")
                continue
            module_map[module_name] = module
            status = module.get("status")
            if status not in MODULE_STATUSES:
                errors.append(f"modules.{module_name}.status is invalid")
            items = module.get("items")
            missing_fields = module.get("missing_fields")
            if not isinstance(items, list) or not isinstance(missing_fields, list):
                errors.append(
                    f"modules.{module_name} requires items and missing_fields arrays"
                )
                continue
            if any(not nonempty(item) for item in missing_fields) or len(missing_fields) != len(
                set(missing_fields)
            ):
                errors.append(
                    f"modules.{module_name}.missing_fields must contain unique non-empty strings"
                )
            if status == "complete" and (not items or missing_fields):
                errors.append(
                    f"modules.{module_name} complete requires items and no missing_fields"
                )
            if status == "partial" and (not items or not missing_fields):
                errors.append(
                    f"modules.{module_name} partial requires both items and missing_fields"
                )
            if status == "missing" and (items or not missing_fields):
                errors.append(
                    f"modules.{module_name} missing requires no items and non-empty missing_fields"
                )
            for item_index, item in enumerate(items):
                if not isinstance(item, dict) or not nonempty(item.get("label")) or not nonempty(
                    item.get("value")
                ):
                    errors.append(
                        f"modules.{module_name}.items[{item_index}] requires label and value"
                    )
                    continue
                ids = item.get("fact_ids")
                if not isinstance(ids, list) or not ids:
                    errors.append(
                        f"modules.{module_name}.items[{item_index}].fact_ids must be non-empty"
                    )
                elif any(fact_id not in fact_map for fact_id in ids):
                    errors.append(
                        f"modules.{module_name}.items[{item_index}] contains unknown fact_id"
                    )
                elif not any(
                    compact_text(item["value"])
                    in compact_text(fact_map[fact_id].get("statement", ""))
                    for fact_id in ids
                ):
                    errors.append(
                        f"modules.{module_name}.items[{item_index}].value must be preserved in a cited fact.statement"
                    )

    bucket_counts: dict[str, int] = {}
    for bucket in ("audience_terms", "pain_terms", "category_terms"):
        terms = payload.get(bucket)
        if not isinstance(terms, list):
            errors.append(f"payload.{bucket} must be an array")
            bucket_counts[bucket] = 0
            continue
        bucket_counts[bucket] = len(terms)
        observed_terms: set[str] = set()
        for index, term in enumerate(terms):
            if not isinstance(term, dict) or not nonempty(term.get("term")) or not nonempty(
                term.get("source_ref")
            ):
                errors.append(f"{bucket}[{index}] requires term and source_ref")
                continue
            normalized_term = compact_text(term["term"])
            if normalized_term in observed_terms:
                errors.append(f"{bucket}[{index}].term must be unique after normalization")
            observed_terms.add(normalized_term)
            if term["source_ref"] not in registry_refs:
                errors.append(f"{bucket}[{index}].source_ref is unknown")
            fact_id = term.get("fact_id")
            fact = fact_map.get(fact_id) if nonempty(fact_id) else None
            if fact is None or fact.get("source_ref") != term["source_ref"]:
                errors.append(
                    f"{bucket}[{index}] requires a fact_id/source_ref resolving to the same fact"
                )
            elif normalized_term not in compact_text(fact.get("statement", "")):
                errors.append(f"{bucket}[{index}].term must be preserved in fact.statement")

    numbers = payload.get("verified_numbers")
    if not isinstance(numbers, list):
        errors.append("payload.verified_numbers must be an array")
        numbers = []
    bucket_counts["verified_numbers"] = len(numbers)
    for index, record in enumerate(numbers):
        if not isinstance(record, dict):
            errors.append(f"verified_numbers[{index}] must be an object")
            continue
        fact_id, source_ref = record.get("fact_id"), record.get("source_ref")
        if not nonempty(fact_id) or not nonempty(source_ref):
            errors.append(f"verified_numbers[{index}] requires fact_id and source_ref")
        elif fact_id not in fact_map or fact_map[fact_id].get("source_ref") != source_ref:
            errors.append(
                f"verified_numbers[{index}] fact_id/source_ref does not resolve to the same fact"
            )
        validate_number_binding(record, index, fact_map, errors)
        registry_item = raw_registry.get(source_ref)
        if registry_item is None:
            errors.append(
                f"verified_numbers[{index}] must cite a raw-material source, not an upstream artifact"
            )
        elif nonempty(record.get("surface")) and record["surface"] not in registry_item.get(
            "evidence_excerpt", ""
        ):
            errors.append(
                f"verified_numbers[{index}].surface must be an exact substring of the raw source evidence_excerpt"
            )

    claims = payload.get("claims")
    if not isinstance(claims, list):
        errors.append("payload.claims must be an array")
        claims = []
    bucket_counts["claims"] = len(claims)
    for index, record in enumerate(claims):
        if not isinstance(record, dict) or not nonempty(record.get("claim")):
            errors.append(f"claims[{index}].claim is required")
            continue
        fact_id, source_ref = record.get("fact_id"), record.get("source_ref")
        fact = fact_map.get(fact_id) if nonempty(fact_id) else None
        if fact is None or fact.get("source_ref") != source_ref:
            errors.append(
                f"claims[{index}] fact_id/source_ref does not resolve to the same fact"
            )
        elif compact_text(record["claim"]) not in compact_text(
            fact.get("statement", "")
        ):
            errors.append(f"claims[{index}].claim must be preserved in fact.statement")
        if not nonempty(record.get("allowed_use")):
            errors.append(f"claims[{index}].allowed_use is required")

    diagnosis = payload.get("diagnosis")
    diagnosis_map: dict[str, dict[str, Any]] = {}
    if not isinstance(diagnosis, list):
        errors.append("payload.diagnosis must be an array")
    else:
        for index, item in enumerate(diagnosis):
            if not isinstance(item, dict):
                errors.append(f"diagnosis[{index}] must be an object")
                continue
            module = item.get("module")
            if module not in MODULES:
                errors.append(f"diagnosis[{index}].module is invalid")
            elif module in diagnosis_map:
                errors.append(f"diagnosis[{index}].module must be unique")
            else:
                diagnosis_map[module] = item
            if item.get("status") not in MODULE_STATUSES:
                errors.append(f"diagnosis[{index}].status is invalid")
            if not isinstance(item.get("missing"), list) or any(
                not nonempty(value) for value in item.get("missing", [])
            ):
                errors.append(f"diagnosis[{index}].missing must be an array of strings")
            if not nonempty(item.get("acquisition_action")) or not nonempty(
                item.get("reason")
            ):
                errors.append(f"diagnosis[{index}] requires acquisition_action and reason")
            if item.get("priority") not in PRIORITIES:
                errors.append(f"diagnosis[{index}].priority is invalid")
        if set(diagnosis_map) != MODULES or len(diagnosis) != len(MODULES):
            errors.append("diagnosis must cover all six modules exactly once")
        for module_name in MODULES & set(diagnosis_map) & set(module_map):
            module = module_map[module_name]
            item = diagnosis_map[module_name]
            if item.get("status") != module.get("status"):
                errors.append(
                    f"diagnosis {module_name} status must match modules.{module_name}.status"
                )
            if item.get("missing") != module.get("missing_fields"):
                errors.append(
                    f"diagnosis {module_name} missing must exactly match modules.{module_name}.missing_fields"
                )

    validate_downstream_readiness(
        payload.get("downstream_readiness"), data.get("status"), bucket_counts, errors
    )
    validate_upstream_projection(
        payload.get("upstream_evidence_projection"),
        upstream_by_type,
        fact_map,
        errors,
    )

    if data.get("status") == "ready":
        if not fact_map:
            errors.append("ready commerce-master-kb requires at least one verified fact")
        if not raw_registry or raw_fact_count == 0:
            errors.append(
                "ready commerce-master-kb requires at least one file-bound raw source and raw fact"
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--upstream", type=Path, action="append", default=[])
    parser.add_argument(
        "--source-file",
        action="append",
        default=[],
        metavar="SOURCE_REF=PATH",
        help="bind a raw source_ref to its exact UTF-8 evidence file; repeat as needed",
    )
    args = parser.parse_args()
    try:
        data = json.loads(args.artifact.read_text(encoding="utf-8"))
        upstreams = [
            json.loads(path.read_text(encoding="utf-8")) for path in args.upstream
        ]
    except (OSError, json.JSONDecodeError) as exc:
        print(
            json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2)
        )
        return 1
    source_documents: dict[str, bytes] = {}
    source_file_errors: list[str] = []
    for binding in args.source_file:
        source_ref, separator, path_text = binding.partition("=")
        source_ref = source_ref.strip()
        path_text = path_text.strip()
        if not separator or not source_ref or not path_text:
            source_file_errors.append(
                f"invalid --source-file binding {binding!r}; expected SOURCE_REF=PATH"
            )
            continue
        if source_ref in source_documents:
            source_file_errors.append(
                f"duplicate --source-file binding for {source_ref}"
            )
            continue
        try:
            source_documents[source_ref] = Path(path_text).read_bytes()
        except OSError as exc:
            source_file_errors.append(
                f"cannot read --source-file for {source_ref}: {exc}"
            )
    errors = source_file_errors + validate(data, upstreams, source_documents)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
