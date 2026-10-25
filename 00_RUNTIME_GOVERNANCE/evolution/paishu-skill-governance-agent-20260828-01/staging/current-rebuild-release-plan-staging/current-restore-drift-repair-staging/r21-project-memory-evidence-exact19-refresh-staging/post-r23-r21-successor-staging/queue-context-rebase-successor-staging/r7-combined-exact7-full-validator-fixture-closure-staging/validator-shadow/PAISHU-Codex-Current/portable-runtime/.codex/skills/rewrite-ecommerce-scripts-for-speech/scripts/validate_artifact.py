#!/usr/bin/env python3
"""Validate a spoken-script-batch artifact."""

from __future__ import annotations

import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import json
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA = "commerce-content-pipeline/v1"
ARTIFACT_TYPE = "spoken-script-batch"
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
SEGMENTS = ("hook", "sell-point", "reason-cta")
CATEGORIES = {"audience", "pain", "category"}
READINESS = {"shooting-draft", "needs-input", "needs-review"}
KEBAB_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
UUID_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
NUMBER_TOKEN = re.compile(
    r"(?<!\d)[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?"
)
SENTENCE_BREAK = re.compile(r"[。！？!?；;\n]+")
COMPLIANCE_FIELDS = {
    "checked_at",
    "jurisdiction",
    "platform",
    "reviewer",
    "account_type",
    "content_type",
    "product_category",
    "commercial_attributes",
    "review_targets",
    "rule_refs",
    "static_prescreen_only",
    "decision",
}


def nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def valid_id(value: Any) -> bool:
    return nonempty(value) and len(value) <= 128 and bool(KEBAB_ID.fullmatch(value) or UUID_ID.fullmatch(value))


def validate_string_array(data: dict[str, Any], key: str, errors: list[str], require_nonempty: bool = False) -> None:
    values = data.get(key)
    if not isinstance(values, list) or (require_nonempty and not values) or any(not nonempty(item) for item in values):
        qualifier = "non-empty " if require_nonempty else ""
        errors.append(f"{key} must be a {qualifier}array of non-empty strings")
    elif len(values) != len(set(values)):
        errors.append(f"{key} must not contain duplicates")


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
    elif data["status"] == "needs-review" and not (data.get("unknowns") or data.get("warnings")):
        errors.append("needs-review requires at least one unknown or warning")


def number_tokens(text: Any) -> tuple[str, ...]:
    """Return normalized numeric values while preserving percent semantics."""

    if not isinstance(text, str):
        return ()
    normalized: list[str] = []
    for match in NUMBER_TOKEN.findall(text):
        percent = match.endswith("%")
        raw = (match[:-1] if percent else match).replace(",", "")
        try:
            value = Decimal(raw)
        except InvalidOperation:
            continue
        token = format(value.normalize(), "f")
        if "." in token:
            token = token.rstrip("0").rstrip(".")
        if token == "-0":
            token = "0"
        normalized.append(token + ("%" if percent else ""))
    return tuple(normalized)


def position_anchors(value: Any) -> list[tuple[Any, Any]]:
    if not isinstance(value, list):
        return []
    return [
        (position.get("segment"), position.get("sentence_index"))
        for position in value
        if isinstance(position, dict)
    ]


def term_sentence_anchors(
    segments: dict[str, Any], term: str
) -> Counter[tuple[str, int]]:
    anchors: Counter[tuple[str, int]] = Counter()
    for segment in SEGMENTS:
        text = segments.get(segment, {}).get("text", "")
        sentences = [
            sentence for sentence in SENTENCE_BREAK.split(text) if sentence.strip()
        ]
        for sentence_index, sentence in enumerate(sentences, 1):
            anchors[(segment, sentence_index)] += sentence.count(term)
    return anchors


def validate_compliance_check(
    payload: dict[str, Any], status: Any, errors: list[str]
) -> str | None:
    check = payload.get("compliance_check")
    if not isinstance(check, dict):
        errors.append("payload.compliance_check must be an object")
        return None
    if set(check) != COMPLIANCE_FIELDS:
        errors.append("payload.compliance_check has missing or unsupported fields")
    if check.get("static_prescreen_only") is not True:
        errors.append("payload.compliance_check.static_prescreen_only must be true")
    decision = check.get("decision")
    if decision not in {"needs-current-review", "reviewed-with-sources"}:
        errors.append("payload.compliance_check.decision is invalid")
    for key in ("commercial_attributes", "review_targets", "rule_refs"):
        values = check.get(key)
        if (
            not isinstance(values, list)
            or any(not nonempty(value) for value in values)
            or len(values) != len(set(values))
        ):
            errors.append(
                f"payload.compliance_check.{key} must be a unique string array"
            )
    refs = check.get("rule_refs") if isinstance(check.get("rule_refs"), list) else []
    review_targets = (
        check.get("review_targets")
        if isinstance(check.get("review_targets"), list)
        else []
    )
    commercial_attributes = (
        check.get("commercial_attributes")
        if isinstance(check.get("commercial_attributes"), list)
        else []
    )
    if decision == "reviewed-with-sources":
        for key in (
            "checked_at",
            "jurisdiction",
            "platform",
            "reviewer",
            "account_type",
            "content_type",
            "product_category",
        ):
            if not nonempty(check.get(key)):
                errors.append(f"payload.compliance_check.{key} is required after current review")
        if not refs:
            errors.append("payload.compliance_check.rule_refs is required after current review")
        if not commercial_attributes:
            errors.append(
                "payload.compliance_check.commercial_attributes is required after current review"
            )
        if not review_targets:
            errors.append(
                "payload.compliance_check.review_targets is required after current review"
            )
    elif decision == "needs-current-review":
        if (
            nonempty(check.get("checked_at"))
            or nonempty(check.get("reviewer"))
            or bool(refs)
        ):
            errors.append("needs-current-review must not imply a completed current review")
        if status != "needs-input" and not review_targets:
            errors.append(
                "needs-current-review content requires explicit compliance review_targets"
            )
        if status not in {"needs-input", "needs-review"}:
            errors.append(
                "needs-current-review requires top-level status=needs-review"
            )
    return decision if isinstance(decision, str) else None


def validate_segments(value: Any, path: str, errors: list[str]) -> tuple[dict[str, Any], str]:
    if not isinstance(value, dict) or set(value) != set(SEGMENTS):
        errors.append(f"{path} must contain exactly hook, sell-point, and reason-cta")
        return {}, ""
    texts: list[str] = []
    for name in SEGMENTS:
        segment = value[name]
        if not isinstance(segment, dict) or set(segment) != {"time_range", "text"}:
            errors.append(f"{path}.{name} must contain exactly time_range and text")
            continue
        if not nonempty(segment.get("time_range")) or not nonempty(segment.get("text")):
            errors.append(f"{path}.{name} requires time_range and text")
            continue
        texts.append(segment["text"])
    return value, "\n".join(texts)


def validate_positions(value: Any, path: str, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append(f"{path} must be an array")
        return
    for index, position in enumerate(value):
        if not isinstance(position, dict) or set(position) != {"segment", "sentence_index", "second"}:
            errors.append(f"{path}[{index}] must contain segment, sentence_index, and second")
            continue
        if position.get("segment") not in SEGMENTS:
            errors.append(f"{path}[{index}].segment is invalid")
        sentence = position.get("sentence_index")
        second = position.get("second")
        if not isinstance(sentence, int) or isinstance(sentence, bool) or sentence < 1:
            errors.append(f"{path}[{index}].sentence_index is invalid")
        if not isinstance(second, (int, float)) or isinstance(second, bool) or second < 0:
            errors.append(f"{path}[{index}].second is invalid")


def validate_mentions(
    mentions: Any,
    path: str,
    text: str,
    fact_map: dict[str, tuple[str, str]],
    fact_statements: dict[str, str],
    require_kind: bool,
    errors: list[str],
) -> tuple[set[tuple[str, ...]], str]:
    if not isinstance(mentions, list):
        errors.append(f"{path} must be an array")
        return set(), text
    signatures: set[tuple[str, ...]] = set()
    uncovered = text
    for index, mention in enumerate(mentions):
        if not isinstance(mention, dict):
            errors.append(f"{path}[{index}] must be an object")
            continue
        surface, fact_id, source_ref = mention.get("surface"), mention.get("fact_id"), mention.get("source_ref")
        if not nonempty(surface) or surface not in text:
            errors.append(f"{path}[{index}].surface must occur in its script text")
        mapped = fact_map.get(fact_id)
        if mapped is None or mapped[0] != source_ref:
            errors.append(f"{path}[{index}] has unresolved fact_id/source_ref")
        if require_kind:
            kind = mention.get("kind")
            if not nonempty(kind):
                errors.append(f"{path}[{index}].kind is required")
            signatures.add((str(fact_id), str(source_ref), str(kind)))
        else:
            if not nonempty(surface) or not re.search(r"\d", surface):
                errors.append(f"{path}[{index}].surface must contain a number")
            else:
                uncovered = uncovered.replace(surface, "")
            if mapped is not None and mapped[1] != "verified-number":
                errors.append(f"{path}[{index}] must resolve to a verified-number fact")
            mention_numbers = number_tokens(surface)
            statement_numbers = number_tokens(
                fact_statements.get(str(fact_id), "")
            )
            if mention_numbers and (
                not statement_numbers
                or any(number not in statement_numbers for number in mention_numbers)
            ):
                errors.append(
                    f"{path}[{index}] numeric value must match its fact statement"
                )
            signatures.add(
                (str(fact_id), str(source_ref), *mention_numbers)
            )
    return signatures, uncovered


def validate_change_records(
    value: Any,
    path: str,
    source_text: str,
    rewritten_text: str,
    fact_map: dict[str, tuple[str, str]],
    required_kind: str | None,
    errors: list[str],
) -> None:
    if not isinstance(value, list):
        errors.append(f"{path} must be an array")
        return
    for index, change in enumerate(value):
        if not isinstance(change, dict):
            errors.append(f"{path}[{index}] must be an object")
            continue
        before, after = change.get("before"), change.get("after")
        fact_id, source_ref = change.get("fact_id"), change.get("source_ref")
        if not nonempty(before) or before not in source_text:
            errors.append(f"{path}[{index}].before must occur in source text")
        if not nonempty(after) or after not in rewritten_text:
            errors.append(f"{path}[{index}].after must occur in rewritten text")
        mapped = fact_map.get(fact_id)
        if mapped is None or mapped[0] != source_ref:
            errors.append(f"{path}[{index}] requires a resolved fact_id/source_ref")
        elif required_kind is not None and mapped[1] != required_kind:
            errors.append(f"{path}[{index}] must resolve to a {required_kind} fact")
        if required_kind == "verified-number" and number_tokens(before) != number_tokens(after):
            errors.append(f"{path}[{index}] must preserve the numeric value")


def validate_upstream(upstream: Any, errors: list[str]) -> dict[str, Any]:
    if not isinstance(upstream, dict):
        errors.append("upstream artifact must be an object")
        return {}
    if upstream.get("schema_version") != SCHEMA:
        errors.append("upstream schema_version is incompatible")
    if upstream.get("artifact_type") != "hook-script-batch":
        errors.append("upstream artifact_type must be hook-script-batch")
    if upstream.get("status") != "ready":
        errors.append("upstream status must be ready")
    artifact_id = upstream.get("artifact_id")
    if not valid_id(artifact_id):
        errors.append("upstream artifact_id must be kebab-case or UUID")
    payload = upstream.get("payload")
    if not isinstance(payload, dict):
        errors.append("upstream payload must be an object")
        return {}
    fact_index = payload.get("fact_index")
    if not isinstance(fact_index, list):
        errors.append("upstream payload.fact_index must be an array")
        fact_index = []
    scripts = payload.get("scripts")
    if not isinstance(scripts, list) or not scripts:
        errors.append("upstream payload.scripts must be a non-empty array")
        scripts = []
    requested_count = payload.get("requested_count")
    if (
        not isinstance(requested_count, int)
        or isinstance(requested_count, bool)
        or requested_count != len(scripts)
    ):
        errors.append("upstream requested_count must equal scripts length")
    seen_ids: set[str] = set()
    for index, script in enumerate(scripts):
        path = f"upstream scripts[{index}]"
        if not isinstance(script, dict):
            errors.append(f"{path} must be an object")
            continue
        script_id = script.get("script_id")
        if not valid_id(script_id) or script_id in seen_ids:
            errors.append(f"{path}.script_id must be unique kebab-case or UUID")
        else:
            seen_ids.add(script_id)
        if script.get("ordinal") != index + 1:
            errors.append(f"{path}.ordinal must preserve consecutive source order")
        if script.get("hook_category") not in CATEGORIES:
            errors.append(f"{path}.hook_category is invalid")
        if not nonempty(script.get("core_term")):
            errors.append(f"{path}.core_term is required")
        if not isinstance(script.get("segments"), dict):
            errors.append(f"{path}.segments must be an object")
        for key in ("core_term_occurrences", "fact_mentions", "number_mentions"):
            if not isinstance(script.get(key), list):
                errors.append(f"{path}.{key} must be an array")
        risk = script.get("risk_review")
        if not isinstance(risk, dict) or not isinstance(risk.get("static_flags"), list):
            errors.append(f"{path}.risk_review.static_flags must be an array")
    return {
        "artifact_id": artifact_id,
        "fact_index": fact_index,
        "scripts": scripts,
    }


def fact_signatures(records: Any) -> set[tuple[str, str, str, str]]:
    if not isinstance(records, list):
        return set()
    return {
        (
            str(record.get("fact_id")),
            str(record.get("source_ref")),
            str(record.get("kind")),
            str(record.get("statement")),
        )
        for record in records
        if isinstance(record, dict)
    }


def validate(data: Any, upstream: Any | None = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["artifact root must be an object"]
    validate_envelope(data, errors)
    payload = data.get("payload")
    if not isinstance(payload, dict):
        return errors + ["payload must be an object"]
    compliance_decision = validate_compliance_check(
        payload, data.get("status"), errors
    )
    top_refs = set(data.get("source_refs", [])) if isinstance(data.get("source_refs"), list) else set()
    upstream_refs = [
        ref
        for ref in top_refs
        if isinstance(ref, str) and ref.startswith("artifact:hook-script-batch:")
    ]
    upstream_data: dict[str, Any] = {}
    if upstream is not None:
        upstream_data = validate_upstream(upstream, errors)
        expected_ref = f"artifact:hook-script-batch:{upstream_data.get('artifact_id', '')}"
        if upstream_data.get("artifact_id") and expected_ref not in top_refs:
            errors.append(f"source_refs must include upstream reference {expected_ref}")
    elif upstream_refs:
        errors.append("an upstream hook-script-batch reference requires --upstream validation")
    hook_id = payload.get("source_hook_artifact_id")
    if data.get("status") == "needs-input" and not nonempty(hook_id):
        pass
    elif not valid_id(hook_id):
        errors.append("payload.source_hook_artifact_id must be kebab-case or UUID")
    elif upstream is not None and hook_id != upstream_data.get("artifact_id"):
        errors.append("payload.source_hook_artifact_id must equal upstream artifact_id")
    script_count = payload.get("script_count")
    minimum_count = 0 if data.get("status") == "needs-input" else 1
    if (
        not isinstance(script_count, int)
        or isinstance(script_count, bool)
        or not minimum_count <= script_count <= 15
    ):
        if data.get("status") == "needs-input":
            errors.append("payload.script_count must be an integer from 0 to 15 for needs-input")
        else:
            errors.append("payload.script_count must be an integer from 1 to 15")

    fact_index = payload.get("fact_index")
    fact_map: dict[str, tuple[str, str]] = {}
    fact_statements: dict[str, str] = {}
    if not isinstance(fact_index, list):
        errors.append("payload.fact_index must be an array")
    else:
        for index, fact in enumerate(fact_index):
            if not isinstance(fact, dict):
                errors.append(f"fact_index[{index}] must be an object")
                continue
            fact_id, source_ref, kind = fact.get("fact_id"), fact.get("source_ref"), fact.get("kind")
            if not nonempty(fact_id) or not nonempty(source_ref) or not nonempty(kind) or not nonempty(fact.get("statement")):
                errors.append(f"fact_index[{index}] requires fact_id, source_ref, kind, and statement")
                continue
            if fact_id in fact_map:
                errors.append(f"duplicate fact_index fact_id: {fact_id}")
            fact_map[fact_id] = (source_ref, kind)
            fact_statements[fact_id] = fact.get("statement", "")
            if source_ref not in top_refs:
                errors.append(f"fact_index[{index}].source_ref must resolve in source_refs")
    if upstream is not None and fact_signatures(fact_index) != fact_signatures(
        upstream_data.get("fact_index")
    ):
        errors.append("payload.fact_index must exactly project the upstream fact_index")

    scripts = payload.get("scripts")
    if not isinstance(scripts, list):
        return errors + ["payload.scripts must be an array"]
    if isinstance(script_count, int) and len(scripts) != script_count:
        errors.append("payload.script_count must equal scripts length")
    script_ids: set[str] = set()
    source_ids: set[str] = set()
    source_id_order: list[str] = []
    ordinals: list[int] = []
    upstream_scripts = upstream_data.get("scripts", []) if upstream is not None else []
    upstream_by_id = {
        item.get("script_id"): item
        for item in upstream_scripts
        if isinstance(item, dict) and isinstance(item.get("script_id"), str)
    }
    for index, script in enumerate(scripts):
        path = f"scripts[{index}]"
        if not isinstance(script, dict):
            errors.append(f"{path} must be an object")
            continue
        for key, bucket in (("script_id", script_ids), ("source_script_id", source_ids)):
            value = script.get(key)
            if not valid_id(value):
                errors.append(f"{path}.{key} must be kebab-case or UUID")
            elif value in bucket:
                errors.append(f"duplicate {key}: {value}")
            else:
                bucket.add(value)
                if key == "source_script_id":
                    source_id_order.append(value)
        upstream_script = upstream_by_id.get(script.get("source_script_id"))
        if upstream is not None and upstream_script is None:
            errors.append(f"{path}.source_script_id must resolve to an upstream script")
        ordinal = script.get("ordinal")
        if not isinstance(ordinal, int) or isinstance(ordinal, bool) or ordinal < 1:
            errors.append(f"{path}.ordinal must be a positive integer")
        else:
            ordinals.append(ordinal)
        if script.get("hook_category") not in CATEGORIES:
            errors.append(f"{path}.hook_category is invalid")
        core_term = script.get("core_term")
        if not nonempty(core_term):
            errors.append(f"{path}.core_term is required")

        source_segments, source_text = validate_segments(script.get("source_segments"), f"{path}.source_segments", errors)
        rewritten_segments, rewritten_text = validate_segments(script.get("rewritten_segments"), f"{path}.rewritten_segments", errors)
        if source_segments and rewritten_segments:
            for name in SEGMENTS:
                if source_segments[name].get("time_range") != rewritten_segments[name].get("time_range"):
                    errors.append(f"{path}.{name} time_range changed")
        if script.get("structure_unchanged") is not True:
            errors.append(f"{path}.structure_unchanged must be true")
        if upstream_script is not None:
            if script.get("ordinal") != upstream_script.get("ordinal"):
                errors.append(f"{path}.ordinal must equal upstream ordinal")
            if script.get("hook_category") != upstream_script.get("hook_category"):
                errors.append(f"{path}.hook_category must equal upstream hook_category")
            if script.get("core_term") != upstream_script.get("core_term"):
                errors.append(f"{path}.core_term must equal upstream core_term")
            if script.get("source_segments") != upstream_script.get("segments"):
                errors.append(f"{path}.source_segments must exactly equal upstream segments")
            if script.get("source_fact_mentions") != upstream_script.get("fact_mentions"):
                errors.append(f"{path}.source_fact_mentions must exactly equal upstream fact_mentions")
            if script.get("source_number_mentions") != upstream_script.get("number_mentions"):
                errors.append(f"{path}.source_number_mentions must exactly equal upstream number_mentions")

        protected = script.get("protected_terms")
        core_record: dict[str, Any] | None = None
        if not isinstance(protected, list) or not protected:
            errors.append(f"{path}.protected_terms must be a non-empty array")
        else:
            seen_terms: set[str] = set()
            for term_index, record in enumerate(protected):
                term_path = f"{path}.protected_terms[{term_index}]"
                if not isinstance(record, dict):
                    errors.append(f"{term_path} must be an object")
                    continue
                term = record.get("text")
                if not nonempty(term) or term in seen_terms:
                    errors.append(f"{term_path}.text must be unique and non-empty")
                    continue
                seen_terms.add(term)
                if term == core_term:
                    core_record = record
                before_count, after_count = record.get("before_count"), record.get("after_count")
                before_positions, after_positions = record.get("before_positions"), record.get("after_positions")
                if not isinstance(before_count, int) or isinstance(before_count, bool) or before_count < 1:
                    errors.append(f"{term_path}.before_count must be positive")
                if not isinstance(after_count, int) or isinstance(after_count, bool) or after_count < 1:
                    errors.append(f"{term_path}.after_count must be positive")
                validate_positions(before_positions, f"{term_path}.before_positions", errors)
                validate_positions(after_positions, f"{term_path}.after_positions", errors)
                if isinstance(before_positions, list) and isinstance(before_count, int) and len(before_positions) != before_count:
                    errors.append(f"{term_path}.before_positions length must equal before_count")
                if isinstance(after_positions, list) and isinstance(after_count, int) and len(after_positions) != after_count:
                    errors.append(f"{term_path}.after_positions length must equal after_count")
                if (
                    before_count != after_count
                    or position_anchors(before_positions)
                    != position_anchors(after_positions)
                ):
                    errors.append(
                        f"{term_path} count and segment/sentence anchors must be unchanged"
                    )
                if nonempty(term):
                    if source_text.count(term) != before_count:
                        errors.append(f"{term_path} source text count does not match before_count")
                    if rewritten_text.count(term) != after_count:
                        errors.append(f"{term_path} rewritten text count does not match after_count")
                    if isinstance(before_positions, list) and isinstance(after_positions, list):
                        declared_before = {
                            segment: sum(
                                1
                                for position in before_positions
                                if isinstance(position, dict)
                                and position.get("segment") == segment
                            )
                            for segment in SEGMENTS
                        }
                        declared_after = {
                            segment: sum(
                                1
                                for position in after_positions
                                if isinstance(position, dict)
                                and position.get("segment") == segment
                            )
                            for segment in SEGMENTS
                        }
                        actual_before = {
                            segment: source_segments.get(segment, {})
                            .get("text", "")
                            .count(term)
                            for segment in SEGMENTS
                        }
                        actual_after = {
                            segment: rewritten_segments.get(segment, {})
                            .get("text", "")
                            .count(term)
                            for segment in SEGMENTS
                        }
                        if actual_before != declared_before:
                            errors.append(
                                f"{term_path} before position segment counts must match source text"
                            )
                        if actual_after != declared_after:
                            errors.append(
                                f"{term_path} after position segment counts must match rewritten text"
                            )
                        if Counter(position_anchors(before_positions)) != term_sentence_anchors(
                            source_segments, term
                        ):
                            errors.append(
                                f"{term_path} before segment/sentence anchors must match source text"
                            )
                        if Counter(position_anchors(after_positions)) != term_sentence_anchors(
                            rewritten_segments, term
                        ):
                            errors.append(
                                f"{term_path} after segment/sentence anchors must match rewritten text"
                            )
            if core_record is None:
                errors.append(f"{path}.protected_terms must include core_term")
            else:
                if core_record.get("before_count", 0) < 4:
                    errors.append(f"{path}.core_term must remain at least four times")
                positions = core_record.get("after_positions")
                if isinstance(positions, list) and not any(
                    isinstance(position, dict)
                    and position.get("segment") == "hook"
                    for position in positions
                ):
                    errors.append(f"{path}.core_term must remain in the hook segment")
                if (
                    upstream_script is not None
                    and position_anchors(core_record.get("before_positions"))
                    != position_anchors(upstream_script.get("core_term_occurrences"))
                ):
                    errors.append(
                        f"{path}.core_term before segment/sentence anchors must equal upstream occurrences"
                    )

        source_fact, _ = validate_mentions(
            script.get("source_fact_mentions"), f"{path}.source_fact_mentions", source_text, fact_map, fact_statements, True, errors
        )
        rewritten_fact, _ = validate_mentions(
            script.get("rewritten_fact_mentions"), f"{path}.rewritten_fact_mentions", rewritten_text, fact_map, fact_statements, True, errors
        )
        if source_fact != rewritten_fact:
            errors.append(f"{path} fact mention set changed")
        source_numbers, source_uncovered = validate_mentions(
            script.get("source_number_mentions"), f"{path}.source_number_mentions", source_text, fact_map, fact_statements, False, errors
        )
        rewritten_numbers, rewritten_uncovered = validate_mentions(
            script.get("rewritten_number_mentions"), f"{path}.rewritten_number_mentions", rewritten_text, fact_map, fact_statements, False, errors
        )
        if source_numbers != rewritten_numbers:
            errors.append(f"{path} number mention set changed")
        if re.search(r"\d", source_uncovered):
            errors.append(f"{path}.source_segments contains an untraced Arabic digit")
        if re.search(r"\d", rewritten_uncovered):
            errors.append(f"{path}.rewritten_segments contains an untraced Arabic digit")
        if data.get("status") == "ready" and not rewritten_numbers:
            errors.append(f"{path} ready script requires a verified number")

        log = script.get("modification_log")
        if not isinstance(log, dict) or set(log) != {"colloquial_changes", "number_changes", "scene_changes"}:
            errors.append(f"{path}.modification_log has missing or unsupported fields")
        else:
            validate_string_array(log, "colloquial_changes", errors)
            validate_change_records(
                log.get("number_changes"), f"{path}.modification_log.number_changes", source_text, rewritten_text, fact_map, "verified-number", errors
            )
            validate_change_records(
                log.get("scene_changes"), f"{path}.modification_log.scene_changes", source_text, rewritten_text, fact_map, None, errors
            )
        if script.get("new_experience_claims") != []:
            errors.append(f"{path}.new_experience_claims must be empty")
        if script.get("unsupported_scene_additions") != []:
            errors.append(f"{path}.unsupported_scene_additions must be empty")

        risk = script.get("risk_review")
        if not isinstance(risk, dict):
            errors.append(f"{path}.risk_review must be an object")
        else:
            for key in ("input_flags", "output_flags"):
                validate_string_array(risk, key, errors)
            input_flags = set(risk.get("input_flags", [])) if isinstance(risk.get("input_flags"), list) else set()
            output_flags = set(risk.get("output_flags", [])) if isinstance(risk.get("output_flags"), list) else set()
            if upstream_script is not None:
                upstream_risk = upstream_script.get("risk_review")
                upstream_flags = (
                    upstream_risk.get("static_flags")
                    if isinstance(upstream_risk, dict)
                    else None
                )
                if risk.get("input_flags") != upstream_flags:
                    errors.append(
                        f"{path}.risk_review.input_flags must exactly inherit upstream static_flags"
                    )
            new_flags = output_flags - input_flags
            if new_flags and data.get("status") != "needs-review":
                errors.append(f"{path} new risk flags require needs-review")
            if risk.get("risk_not_increased") is not True and data.get("status") != "needs-review":
                errors.append(f"{path} increased risk requires needs-review")
            if output_flags and data.get("status") == "ready":
                errors.append(f"{path}.risk_review.output_flags require needs-review")
            if risk.get("official_check_required") is not True:
                errors.append(f"{path}.risk_review.official_check_required must be true")
            if risk.get("platform_check_required") is not True:
                errors.append(f"{path}.risk_review.platform_check_required must be true")
            if not nonempty(risk.get("note")):
                errors.append(f"{path}.risk_review.note is required")
        if script.get("readiness") not in READINESS:
            errors.append(f"{path}.readiness is invalid")
        if data.get("status") == "ready" and script.get("readiness") != "shooting-draft":
            errors.append(f"{path}.readiness must be shooting-draft when artifact status is ready")
        if (
            data.get("status") == "needs-review"
            and compliance_decision == "needs-current-review"
            and script.get("readiness") != "needs-review"
        ):
            errors.append(
                f"{path}.readiness must be needs-review while current-rule review is unresolved"
            )

    if ordinals and ordinals != list(range(1, len(ordinals) + 1)):
        errors.append("script ordinals must be consecutive from 1")
    if upstream is not None and data.get("status") != "needs-input":
        expected_source_order = [
            script.get("script_id")
            for script in upstream_scripts
            if isinstance(script, dict)
        ]
        if source_id_order != expected_source_order:
            errors.append("output scripts must cover every upstream script in source order")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--upstream", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.artifact.read_text(encoding="utf-8"))
        upstream = (
            json.loads(args.upstream.read_text(encoding="utf-8"))
            if args.upstream
            else None
        )
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(data, upstream)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
