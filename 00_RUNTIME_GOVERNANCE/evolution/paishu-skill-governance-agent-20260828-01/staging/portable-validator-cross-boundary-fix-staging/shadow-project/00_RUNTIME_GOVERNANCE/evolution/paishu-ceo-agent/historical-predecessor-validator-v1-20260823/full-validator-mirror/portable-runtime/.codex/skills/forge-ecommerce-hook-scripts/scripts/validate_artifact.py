#!/usr/bin/env python3
"""Validate a hook-script-batch artifact."""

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
ARTIFACT_TYPE = "hook-script-batch"
UPSTREAM_ARTIFACT_TYPE = "commerce-master-kb"
UPSTREAM_REF_PREFIX = "artifact:commerce-master-kb:"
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
READINESS = {"review-required", "needs-input"}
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


def number_tokens(text: Any) -> tuple[str, ...]:
    """Return normalized numeric values while preserving percent semantics."""

    if not isinstance(text, str):
        return ()
    normalized: list[str] = []
    for match in NUMBER_TOKEN.findall(text):
        percent = match.endswith("%")
        raw = match[:-1] if percent else match
        raw = raw.replace(",", "")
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


def term_sentence_anchors(
    segment_texts: dict[str, str], term: str
) -> Counter[tuple[str, int]]:
    anchors: Counter[tuple[str, int]] = Counter()
    for segment in SEGMENTS:
        sentences = [
            sentence for sentence in SENTENCE_BREAK.split(segment_texts.get(segment, ""))
            if sentence.strip()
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
    rule_refs = check.get("rule_refs") if isinstance(check.get("rule_refs"), list) else []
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
        if not rule_refs:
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
            or bool(rule_refs)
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
    # An empty source list is reserved for the explicit needs-input/no-KB state.
    # The payload-dependent restriction is enforced after the payload is read.
    validate_string_array(data, "source_refs", errors)
    for key in ("assumptions", "unknowns", "warnings"):
        validate_string_array(data, key, errors)
    if data.get("status") not in STATUSES:
        errors.append("status must be ready, needs-input, or needs-review")
    elif data["status"] == "needs-input" and not data.get("unknowns"):
        errors.append("needs-input requires at least one unknown")
    elif data["status"] == "needs-review" and not (data.get("unknowns") or data.get("warnings")):
        errors.append("needs-review requires at least one unknown or warning")


def validate_mentions(
    script: dict[str, Any],
    fact_map: dict[str, tuple[str, str]],
    fact_statements: dict[str, str],
    combined_text: str,
    path: str,
    errors: list[str],
) -> list[dict[str, Any]]:
    fact_mentions = script.get("fact_mentions")
    if not isinstance(fact_mentions, list):
        errors.append(f"{path}.fact_mentions must be an array")
    else:
        for index, mention in enumerate(fact_mentions):
            if not isinstance(mention, dict):
                errors.append(f"{path}.fact_mentions[{index}] must be an object")
                continue
            surface = mention.get("surface")
            key = mention.get("fact_id")
            source_ref = mention.get("source_ref")
            if not nonempty(surface) or surface not in combined_text:
                errors.append(f"{path}.fact_mentions[{index}].surface must occur in script text")
            if not nonempty(mention.get("kind")):
                errors.append(f"{path}.fact_mentions[{index}].kind is required")
            if fact_map.get(key, (None, None))[0] != source_ref:
                errors.append(f"{path}.fact_mentions[{index}] has unresolved fact_id/source_ref")

    number_mentions = script.get("number_mentions")
    if not isinstance(number_mentions, list):
        errors.append(f"{path}.number_mentions must be an array")
        return []
    uncovered = combined_text
    for index, mention in enumerate(number_mentions):
        if not isinstance(mention, dict):
            errors.append(f"{path}.number_mentions[{index}] must be an object")
            continue
        surface = mention.get("surface")
        fact_id = mention.get("fact_id")
        source_ref = mention.get("source_ref")
        if not nonempty(surface) or surface not in combined_text or not re.search(r"\d", surface):
            errors.append(f"{path}.number_mentions[{index}].surface must contain a number present in script text")
        else:
            uncovered = uncovered.replace(surface, "")
        mapped = fact_map.get(fact_id)
        if mapped is None or mapped[0] != source_ref or mapped[1] != "verified-number":
            errors.append(f"{path}.number_mentions[{index}] must resolve to a verified-number fact")
        mention_numbers = number_tokens(surface)
        statement_numbers = number_tokens(fact_statements.get(str(fact_id), ""))
        if mention_numbers and (
            not statement_numbers
            or any(number not in statement_numbers for number in mention_numbers)
        ):
            errors.append(
                f"{path}.number_mentions[{index}] numeric value must match its fact statement"
            )
    if re.search(r"\d", uncovered):
        errors.append(f"{path} contains an Arabic digit not covered by number_mentions")
    return number_mentions


def validate_upstream(
    upstream: Any,
    current_refs: set[str],
    kb_id: Any,
    errors: list[str],
) -> dict[str, Any] | None:
    """Validate the stage-4 handoff and return projection lookup tables."""

    if not isinstance(upstream, dict):
        errors.append("upstream artifact root must be an object")
        return None
    if upstream.get("schema_version") != SCHEMA:
        errors.append(f"upstream.schema_version must be {SCHEMA}")
    if upstream.get("artifact_type") != UPSTREAM_ARTIFACT_TYPE:
        errors.append(f"upstream.artifact_type must be {UPSTREAM_ARTIFACT_TYPE}")
    upstream_id = upstream.get("artifact_id")
    if not valid_id(upstream_id):
        errors.append("upstream.artifact_id must be kebab-case or UUID")
    if upstream.get("status") != "ready":
        errors.append("upstream.status must be ready")
    if valid_id(upstream_id):
        expected_ref = f"{UPSTREAM_REF_PREFIX}{upstream_id}"
        if kb_id != upstream_id:
            errors.append("payload.source_kb_artifact_id must equal upstream.artifact_id")
        if expected_ref not in current_refs:
            errors.append(
                "source_refs must contain artifact:commerce-master-kb:<upstream.artifact_id>"
            )
        declared_refs = {ref for ref in current_refs if ref.startswith(UPSTREAM_REF_PREFIX)}
        if declared_refs != {expected_ref}:
            errors.append(
                "source_refs must declare exactly the supplied commerce-master-kb upstream"
            )

    payload = upstream.get("payload")
    if not isinstance(payload, dict):
        errors.append("upstream.payload must be an object")
        return None

    facts = payload.get("facts")
    fact_map: dict[str, dict[str, Any]] = {}
    if not isinstance(facts, list):
        errors.append("upstream.payload.facts must be an array")
    else:
        for index, fact in enumerate(facts):
            if not isinstance(fact, dict):
                errors.append(f"upstream.facts[{index}] must be an object")
                continue
            fact_id = fact.get("fact_id")
            required = (
                fact_id,
                fact.get("source_ref"),
                fact.get("statement"),
                fact.get("kind"),
            )
            if not all(nonempty(value) for value in required):
                errors.append(
                    f"upstream.facts[{index}] requires fact_id, source_ref, statement, and kind"
                )
                continue
            if fact_id in fact_map:
                errors.append(f"duplicate upstream fact_id: {fact_id}")
                continue
            fact_map[fact_id] = fact

    verified_numbers = payload.get("verified_numbers")
    verified_number_keys: set[tuple[str, str]] = set()
    if not isinstance(verified_numbers, list):
        errors.append("upstream.payload.verified_numbers must be an array")
    else:
        for index, record in enumerate(verified_numbers):
            if not isinstance(record, dict):
                errors.append(f"upstream.verified_numbers[{index}] must be an object")
                continue
            fact_id, source_ref = record.get("fact_id"), record.get("source_ref")
            if not nonempty(fact_id) or not nonempty(source_ref):
                errors.append(
                    f"upstream.verified_numbers[{index}] requires fact_id and source_ref"
                )
                continue
            upstream_fact = fact_map.get(fact_id)
            if upstream_fact is None or upstream_fact.get("source_ref") != source_ref:
                errors.append(
                    f"upstream.verified_numbers[{index}] must resolve to an upstream fact"
                )
                continue
            verified_number_keys.add((fact_id, source_ref))

    term_sets: dict[str, set[str]] = {}
    for bucket in ("audience_terms", "pain_terms", "category_terms"):
        values = payload.get(bucket)
        terms: set[str] = set()
        if not isinstance(values, list):
            errors.append(f"upstream.payload.{bucket} must be an array")
        else:
            for index, item in enumerate(values):
                if not isinstance(item, dict) or not nonempty(item.get("term")):
                    errors.append(f"upstream.{bucket}[{index}].term is required")
                    continue
                terms.add(item["term"])
        term_sets[bucket] = terms

    return {
        "facts": fact_map,
        "verified_number_keys": verified_number_keys,
        "term_sets": term_sets,
    }


def validate(data: Any, upstream: Any | None = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["artifact root must be an object"]
    validate_envelope(data, errors)
    payload = data.get("payload")
    if not isinstance(payload, dict):
        return errors + ["payload must be an object"]
    validate_compliance_check(payload, data.get("status"), errors)
    refs = set(data.get("source_refs", [])) if isinstance(data.get("source_refs"), list) else set()
    kb_id = payload.get("source_kb_artifact_id")
    empty_needs_input = data.get("status") == "needs-input" and kb_id == ""
    upstream_refs = {ref for ref in refs if ref.startswith(UPSTREAM_REF_PREFIX)}
    if empty_needs_input:
        if upstream_refs:
            errors.append(
                "needs-input without a KB must not declare a commerce-master-kb artifact"
            )
    elif not valid_id(kb_id):
        errors.append("payload.source_kb_artifact_id must be kebab-case or UUID")
    if not empty_needs_input and not refs:
        errors.append("source_refs may be empty only for needs-input without a KB")
    if upstream is None and upstream_refs:
        errors.append(
            "source_refs declares a commerce-master-kb artifact but --upstream was not provided"
        )
    upstream_context = (
        validate_upstream(upstream, refs, kb_id, errors) if upstream is not None else None
    )
    requested = payload.get("requested_count")
    if not isinstance(requested, int) or isinstance(requested, bool) or not 1 <= requested <= 15:
        errors.append("payload.requested_count must be an integer from 1 to 15")
    targets = payload.get("category_targets")
    if not isinstance(targets, dict) or set(targets) != CATEGORIES:
        errors.append("payload.category_targets must contain audience, pain, and category")
    else:
        if any(not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 5 for value in targets.values()):
            errors.append("category target values must be integers from 0 to 5")
        elif isinstance(requested, int) and sum(targets.values()) != requested:
            errors.append("category target sum must equal requested_count")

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
            if source_ref not in refs:
                errors.append(f"fact_index[{index}].source_ref must resolve in source_refs")
            if upstream_context is not None:
                upstream_fact = upstream_context["facts"].get(fact_id)
                if upstream_fact is None:
                    errors.append(
                        f"fact_index[{index}] fact_id is not present in upstream facts"
                    )
                else:
                    if source_ref != upstream_fact.get("source_ref"):
                        errors.append(
                            f"fact_index[{index}].source_ref must match upstream fact"
                        )
                    if fact.get("statement") != upstream_fact.get("statement"):
                        errors.append(
                            f"fact_index[{index}].statement must match upstream fact"
                        )
                    if kind == "verified-number":
                        if (
                            fact_id,
                            source_ref,
                        ) not in upstream_context["verified_number_keys"]:
                            errors.append(
                                f"fact_index[{index}] verified-number must come from upstream verified_numbers"
                            )
                    elif kind != upstream_fact.get("kind"):
                        errors.append(
                            f"fact_index[{index}].kind must match upstream fact"
                        )
    if data.get("status") == "ready" and not any(kind == "verified-number" for _, kind in fact_map.values()):
        errors.append("ready artifact requires at least one verified-number fact")

    scripts = payload.get("scripts")
    if not isinstance(scripts, list):
        return errors + ["payload.scripts must be an array"]
    if data.get("status") == "ready" and isinstance(requested, int) and len(scripts) != requested:
        errors.append("ready artifact script count must equal requested_count")
    script_ids: set[str] = set()
    ordinals: list[int] = []
    category_counts = {category: 0 for category in CATEGORIES}
    for index, script in enumerate(scripts):
        path = f"scripts[{index}]"
        if not isinstance(script, dict):
            errors.append(f"{path} must be an object")
            continue
        script_id = script.get("script_id")
        if not valid_id(script_id):
            errors.append(f"{path}.script_id must be kebab-case or UUID")
        elif script_id in script_ids:
            errors.append(f"duplicate script_id: {script_id}")
        else:
            script_ids.add(script_id)
        ordinal = script.get("ordinal")
        if not isinstance(ordinal, int) or isinstance(ordinal, bool) or ordinal < 1:
            errors.append(f"{path}.ordinal must be a positive integer")
        else:
            ordinals.append(ordinal)
        hook_category = script.get("hook_category")
        if hook_category not in CATEGORIES:
            errors.append(f"{path}.hook_category is invalid")
        else:
            category_counts[hook_category] += 1
        core_term = script.get("core_term")
        if not nonempty(core_term):
            errors.append(f"{path}.core_term is required")
        elif upstream_context is not None and hook_category in CATEGORIES:
            term_bucket = f"{hook_category}_terms"
            if core_term not in upstream_context["term_sets"].get(term_bucket, set()):
                errors.append(f"{path}.core_term must exist in upstream {term_bucket}")

        segments = script.get("segments")
        combined = ""
        segment_texts: dict[str, str] = {}
        if not isinstance(segments, dict) or set(segments) != set(SEGMENTS):
            errors.append(f"{path}.segments must contain exactly hook, sell-point, and reason-cta")
        else:
            texts = []
            for segment_name in SEGMENTS:
                segment = segments[segment_name]
                if not isinstance(segment, dict) or not nonempty(segment.get("time_range")) or not nonempty(segment.get("text")):
                    errors.append(f"{path}.segments.{segment_name} requires time_range and text")
                    continue
                texts.append(segment["text"])
                segment_texts[segment_name] = segment["text"]
            combined = "\n".join(texts)

        occurrences = script.get("core_term_occurrences")
        if not isinstance(occurrences, list) or len(occurrences) < 4:
            errors.append(f"{path}.core_term_occurrences must contain at least four entries")
        else:
            declared_segment_counts = {segment: 0 for segment in SEGMENTS}
            for occurrence_index, occurrence in enumerate(occurrences):
                if not isinstance(occurrence, dict) or occurrence.get("segment") not in SEGMENTS:
                    errors.append(f"{path}.core_term_occurrences[{occurrence_index}].segment is invalid")
                    continue
                declared_segment_counts[occurrence["segment"]] += 1
                sentence_index = occurrence.get("sentence_index")
                second = occurrence.get("second")
                if not isinstance(sentence_index, int) or isinstance(sentence_index, bool) or sentence_index < 1:
                    errors.append(f"{path}.core_term_occurrences[{occurrence_index}].sentence_index is invalid")
                if not isinstance(second, (int, float)) or isinstance(second, bool) or second < 0:
                    errors.append(f"{path}.core_term_occurrences[{occurrence_index}].second is invalid")
            if not any(item.get("segment") == "hook" and isinstance(item.get("second"), (int, float)) and item["second"] <= 3 for item in occurrences if isinstance(item, dict)):
                errors.append(f"{path} requires a core term occurrence in the first three seconds")
            if nonempty(core_term) and combined.count(core_term) != len(occurrences):
                errors.append(f"{path} actual core term count must equal occurrence count")
            if nonempty(core_term) and segment_texts:
                actual_segment_counts = {
                    segment: segment_texts.get(segment, "").count(core_term)
                    for segment in SEGMENTS
                }
                if actual_segment_counts != declared_segment_counts:
                    errors.append(
                        f"{path} core term occurrence segment counts must match actual segment text"
                    )
                declared_anchors = Counter(
                    (item.get("segment"), item.get("sentence_index"))
                    for item in occurrences
                    if isinstance(item, dict)
                    and item.get("segment") in SEGMENTS
                    and isinstance(item.get("sentence_index"), int)
                    and not isinstance(item.get("sentence_index"), bool)
                )
                if declared_anchors != term_sentence_anchors(segment_texts, core_term):
                    errors.append(
                        f"{path} core term occurrence segment/sentence anchors must match actual text"
                    )

        number_mentions = validate_mentions(
            script, fact_map, fact_statements, combined, path, errors
        )
        if data.get("status") == "ready" and not number_mentions:
            errors.append(f"{path} requires a verified number when artifact status is ready")
        risk = script.get("risk_review")
        if not isinstance(risk, dict):
            errors.append(f"{path}.risk_review must be an object")
        else:
            validate_string_array(risk, "static_flags", errors)
            if risk.get("static_flags") and data.get("status") == "ready":
                errors.append(f"{path}.risk_review.static_flags require needs-review")
            if risk.get("official_check_required") is not True:
                errors.append(f"{path}.risk_review.official_check_required must be true")
            if risk.get("platform_check_required") is not True:
                errors.append(f"{path}.risk_review.platform_check_required must be true")
            if not nonempty(risk.get("note")):
                errors.append(f"{path}.risk_review.note is required")
        if script.get("readiness") not in READINESS:
            errors.append(f"{path}.readiness must be review-required or needs-input")
        if data.get("status") == "ready" and script.get("readiness") != "review-required":
            errors.append(f"{path}.readiness must be review-required when artifact status is ready")
    if ordinals and ordinals != list(range(1, len(ordinals) + 1)):
        errors.append("script ordinals must be consecutive from 1")
    if data.get("status") == "ready" and isinstance(targets, dict):
        if category_counts != targets:
            errors.append("actual hook_category counts must equal category_targets")
    if empty_needs_input:
        if fact_index != []:
            errors.append("needs-input without a KB requires fact_index=[]")
        if scripts != []:
            errors.append("needs-input without a KB requires scripts=[]")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument(
        "--upstream",
        type=Path,
        help=(
            "stage-4 commerce-master-kb JSON required when the artifact "
            "declares an upstream artifact reference"
        ),
    )
    args = parser.parse_args()
    try:
        data = json.loads(args.artifact.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    upstream_data: Any | None = None
    if args.upstream is not None:
        try:
            upstream_data = json.loads(args.upstream.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(
                json.dumps(
                    {"ok": False, "errors": [f"upstream: {exc}"]},
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 1
    errors = validate(data, upstream_data)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
