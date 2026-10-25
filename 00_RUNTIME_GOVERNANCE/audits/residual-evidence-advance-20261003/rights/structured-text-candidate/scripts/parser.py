"""Staged source-traceable extraction; no external I/O or provider calls."""

import copy
import datetime
import json
import math
import re
from collections import Counter

VERSION = "3.0.0-candidate"
MAX_SOURCE_CHARS = 250000
MAX_RECORDS = 1000
ID_PATTERN = r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}"
FIELD_PATTERN = re.compile(
    r"([A-Za-z_][A-Za-z0-9_]*) *: *(.*?) *(?:\n)?$"
)
TYPES = {"string", "string_list", "date", "integer", "number", "boolean"}
LABEL_FIELDS = {
    "fact": ("statement", "evidence"),
    "judgment": ("rationale", "evidence", "uncertainty", "alternatives"),
    "action": ("preconditions", "steps", "stop_conditions", "human_approval"),
}
CORE_FIELDS = (
    "id", "title", "knowledge_types", "owner", "status", "access_tier"
)

def knowledge_schema():
    fields = {
        name: {"type": "string", "required": True}
        for name in ("id", "title", "owner", "status", "access_tier")
    }
    fields["id"]["id"] = True
    fields["status"]["enum"] = ["draft", "active", "retired"]
    fields["access_tier"]["enum"] = ["public", "internal", "restricted"]
    fields["knowledge_types"] = {
        "type": "string_list", "required": True,
        "enum": ["fact", "judgment", "action"],
    }
    for name in (
        "statement", "evidence", "rationale", "uncertainty",
        "human_approval", "relation_evidence",
    ):
        fields[name] = {"type": "string"}
    for name in (
        "alternatives", "preconditions", "steps", "stop_conditions",
        "related_ids",
    ):
        fields[name] = {"type": "string_list"}
    fields["related_ids"]["id"] = True
    fields["valid_from"] = {"type": "date"}
    fields["valid_until"] = {"type": "date"}
    return {
        "profile": "knowledge-unit-v2", "fields": fields,
        "threshold": 0.9, "min_chars": 20, "max_chars": 10000,
        "min_coverage": 0.9,
    }

def validate_schema(schema):
    if not isinstance(schema, dict) or schema.get("profile") not in {
        "generic", "knowledge-unit-v2"
    }:
        raise ValueError("invalid_schema_profile")
    fields = schema.get("fields")
    if not isinstance(fields, dict) or not fields:
        raise ValueError("invalid_schema_fields")
    if len(fields) > 100:
        raise ValueError("schema_field_limit")
    for name, rule in fields.items():
        validate_field_rule(name, rule)
    validate_schema_bounds(schema)
    if schema["profile"] == "knowledge-unit-v2":
        required = knowledge_schema()["fields"]
        for name, rule in required.items():
            if name not in fields or fields[name]["type"] != rule["type"]:
                raise ValueError("knowledge_schema_field:" + name)
        for name in CORE_FIELDS:
            if fields[name].get("required") is not True:
                raise ValueError("knowledge_schema_required:" + name)

def validate_field_rule(name, rule):
    if not isinstance(name, str) or not re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*", name
    ):
        raise ValueError("invalid_schema_field_name")
    if not isinstance(rule, dict) or rule.get("type") not in TYPES:
        raise ValueError("invalid_schema_field_type")
    if set(rule) - {"type", "required", "enum", "id"}:
        raise ValueError("unsupported_schema_field_rule")
    for flag in ("required", "id"):
        if flag in rule and not isinstance(rule[flag], bool):
            raise ValueError("invalid_schema_flag")
    if "enum" in rule:
        values = rule["enum"]
        if not isinstance(values, list) or not values:
            raise ValueError("invalid_schema_enum")
        if not all(isinstance(value, str) for value in values):
            raise ValueError("invalid_schema_enum_value")
        if rule["type"] not in {"string", "string_list"}:
            raise ValueError("unsupported_enum_type")
    if rule.get("id") and rule["type"] not in {"string", "string_list"}:
        raise ValueError("unsupported_id_type")

def validate_schema_bounds(schema):
    allowed = {
        "profile", "fields", "threshold", "min_chars",
        "max_chars", "min_coverage",
    }
    if set(schema) - allowed:
        raise ValueError("unsupported_schema_rule")
    for key in ("threshold", "min_coverage"):
        value = schema.get(key, 0.9)
        if type(value) not in (int, float) or not 0 <= value <= 1:
            raise ValueError("invalid_schema_bound:" + key)
    lower, upper = schema.get("min_chars", 1), schema.get("max_chars", 10000)
    if type(lower) is not int or type(upper) is not int:
        raise ValueError("invalid_schema_length")
    if not 0 <= lower <= upper <= MAX_SOURCE_CHARS:
        raise ValueError("invalid_schema_length")

def normalize(raw, origin):
    output, mapping, reasons = [], [], []
    replacements = {"\u00a0": " ", "\t": " ", "\uff1a": ":"}
    index = 0
    while index < len(raw):
        char, width = raw[index], 1
        if char == "\r":
            width = 2 if raw[index:index + 2] == "\r\n" else 1
            replacement = "\n"
        else:
            replacement = replacements.get(char, char)
        output.append(replacement)
        mapping.append([origin + index, origin + index + width])
        if replacement != raw[index:index + width]:
            reasons.append("normalized_character")
        index += width
    return "".join(output), mapping, sorted(set(reasons))

def record_spans(text):
    spans, start = [], 0
    for match in re.finditer(r"(?m)^---[ \t]*\r?$", text):
        if text[start:match.start()].strip():
            spans.append([start, match.start()])
        start = match.end()
    if text[start:].strip():
        spans.append([start, len(text)])
    return spans

def valid_span(span, text_length):
    return (
        isinstance(span, (list, tuple)) and len(span) == 2
        and all(type(value) is int for value in span)
        and 0 <= span[0] < span[1] <= text_length
    )

def span_errors(spans, text_length):
    errors = {}
    for index, span in enumerate(spans):
        if not valid_span(span, text_length):
            errors[index] = "invalid_source_span"
    for left in range(len(spans)):
        if left in errors:
            continue
        for right in range(left + 1, len(spans)):
            if not valid_span(spans[right], text_length):
                continue
            if max(spans[left][0], spans[right][0]) < min(
                spans[left][1], spans[right][1]
            ):
                errors[left] = "overlapping_source_span"
                errors[right] = "overlapping_source_span"
    return errors

def original_span(mapping, start, end, origin):
    if start == end:
        offset = mapping[start][0] if start < len(mapping) else (
            mapping[-1][1] if mapping else origin
        )
        return [offset, offset]
    return [mapping[start][0], mapping[end - 1][1]]

def convert_value(raw, rule):
    kind = rule["type"]
    if kind in {"string", "date"}:
        value = raw
    elif kind == "string_list":
        value = json.loads(raw)
        if not isinstance(value, list) or not value or not all(
            isinstance(item, str) and item.strip() for item in value
        ):
            raise ValueError("invalid_string_list")
    elif kind == "integer":
        if not re.fullmatch(r"-?(0|[1-9][0-9]*)", raw):
            raise ValueError("invalid_integer")
        value = int(raw)
    elif kind == "number":
        value = json.loads(raw)
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("invalid_number")
    else:
        if raw not in ("true", "false"):
            raise ValueError("invalid_boolean")
        value = raw == "true"
    validate_value(value, rule)
    return value

def validate_value(value, rule):
    items = value if rule["type"] == "string_list" else [value]
    if rule["type"] in {"string", "date"} and not value.strip():
        raise ValueError("empty_value")
    if rule["type"] == "date":
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError("invalid_date")
        datetime.date.fromisoformat(value)
    if rule.get("id") and any(
        re.fullmatch(ID_PATTERN, item) is None for item in items
    ):
        raise ValueError("invalid_id")
    if "enum" in rule and any(item not in rule["enum"] for item in items):
        raise ValueError("invalid_enum")

def parse_fields(text, normalized, mapping, span, schema):
    data, traces, errors, signals, seen = {}, {}, [], [], set()
    consumed, available, offset = 0, 0, 0
    for line in normalized.splitlines(keepends=True):
        available += len(line.strip())
        if not line.strip():
            offset += len(line)
            continue
        match = FIELD_PATTERN.fullmatch(line)
        if not match:
            errors.append("unparsed_line")
            offset += len(line)
            continue
        key = match.group(1).lower()
        if key in seen:
            errors.append("duplicate_field:" + key)
        seen.add(key)
        if key != match.group(1):
            signals.append("label_case_drift")
        if key not in schema["fields"]:
            errors.append("unknown_field:" + key)
        else:
            consumed += len(line.strip())
            value_span = original_span(
                mapping, offset + match.start(2),
                offset + match.end(2), span[0],
            )
            traces[key] = {
                "source_span": value_span,
                "source_value": text[value_span[0]:value_span[1]],
                "normalized_text": match.group(2),
            }
            try:
                data[key] = convert_value(match.group(2), schema["fields"][key])
                traces[key]["parsed_value"] = copy.deepcopy(data[key])
            except (ValueError, TypeError, OverflowError, json.JSONDecodeError):
                errors.append("invalid_value:" + key)
        offset += len(line)
    return data, traces, errors, signals, consumed / max(available, 1)

def validate_record(data, traces, schema):
    errors = []
    for name, rule in schema["fields"].items():
        if rule.get("required") and name not in data:
            errors.append("missing_required:" + name)
    if schema["profile"] == "knowledge-unit-v2":
        labels = data.get("knowledge_types", [])
        if any(label not in LABEL_FIELDS for label in labels):
            errors.append("invalid_knowledge_type")
        for label in labels:
            for name in LABEL_FIELDS.get(label, ()):
                if name not in data:
                    errors.append("missing_" + label + ":" + name)
    if "valid_from" in data and "valid_until" in data:
        if data["valid_from"] > data["valid_until"]:
            errors.append("reversed_effective_dates")
    if data.get("related_ids"):
        evidence = data.get("relation_evidence", "")
        tokens = set(re.findall(ID_PATTERN, evidence))
        if not all(target in tokens for target in data["related_ids"]):
            errors.append("unsupported_relation_evidence")
        if "related_ids" not in traces or "relation_evidence" not in traces:
            errors.append("unsupported_relation_source")
    return errors

def score_record(raw, coverage, signals, schema):
    reasons = sorted(set(signals))
    score = 1.0
    if "normalized_character" in reasons:
        score -= 0.05
    if "label_case_drift" in reasons:
        score -= 0.1
    if len(raw.strip()) < schema.get("min_chars", 1):
        score -= 0.2
        reasons.append("short_record")
    if len(raw) > schema.get("max_chars", 10000):
        score -= 0.3
        reasons.append("long_record")
    if coverage < schema.get("min_coverage", 0.9):
        score -= 0.3
        reasons.append("low_source_coverage")
    return round(max(0.0, score), 6), sorted(set(reasons))

def extract_record(text, reference, span, schema):
    raw = text[span[0]:span[1]]
    normalized, mapping, signals = normalize(raw, span[0])
    data, traces, errors, parse_signals, coverage = parse_fields(
        text, normalized, mapping, span, schema
    )
    errors.extend(validate_record(data, traces, schema))
    confidence, reasons = score_record(
        raw, coverage, signals + parse_signals, schema
    )
    if confidence < schema.get("threshold", 0.9):
        errors.append("low_confidence")
    if data.get("related_ids"):
        reasons.append("relation_requires_semantic_review")
    return {
        "schema_version": (
            "paishu/knowledge-unit-v2"
            if schema["profile"] == "knowledge-unit-v2" else "structured/v1"
        ),
        "data": data, "source_ref": reference, "source_span": list(span),
        "field_provenance": traces,
        "normalization_map": mapping,
        "confidence": confidence,
        "confidence_reasons": sorted(set(reasons)) or ["schema_and_trace_valid"],
        "review_required": bool(errors or reasons),
        "authoritative": False,
        "rejection_reasons": sorted(set(errors)),
        "fallback_eligible": True,
    }

def unresolved_record(reference, error):
    return {
        "source_ref": reference, "source_span": None, "data": {},
        "field_provenance": {}, "normalization_map": [],
        "confidence": 0.0, "confidence_reasons": [error],
        "review_required": True, "authoritative": False,
        "rejection_reasons": [error], "fallback_eligible": False,
    }

def reject(record, reason):
    record["rejection_reasons"] = sorted(
        set(record["rejection_reasons"] + [reason])
    )
    record["review_required"] = True

def validate_batch(records):
    counts = Counter(
        record["data"]["id"] for record in records
        if isinstance(record["data"].get("id"), str)
    )
    for record in records:
        if counts.get(record["data"].get("id"), 0) > 1:
            reject(record, "duplicate_id")
    changed = True
    while changed:
        changed = False
        accepted_ids = {
            record["data"].get("id") for record in records
            if not record["rejection_reasons"]
        }
        for record in records:
            if record["rejection_reasons"]:
                continue
            if any(
                target not in accepted_ids
                for target in record["data"].get("related_ids", [])
            ):
                reject(record, "unresolved_related_id")
                changed = True

def audit(records):
    accepted = [record for record in records if not record["rejection_reasons"]]
    rejected = [record for record in records if record["rejection_reasons"]]
    pending = [
        record for record in rejected if record["fallback_eligible"]
    ]
    total = len(records)
    return {
        "total": total, "accepted": len(accepted), "rejected": len(rejected),
        "fallback_count": 0, "fallback_actual": 0,
        "fallback_pending": len(pending),
        "review_required": sum(record["review_required"] for record in records),
        "sample_count": min(total, 10),
        "sample_warning": "fewer_than_ten" if total < 10 else None,
    }

def fallback_requests(records, text, schema):
    requests = []
    for record in records:
        if not record["rejection_reasons"] or not record["fallback_eligible"]:
            continue
        start, end = record["source_span"]
        requests.append({
            "source_ref": record["source_ref"], "source_span": [start, end],
            "source_text": text[start:end], "target_schema": copy.deepcopy(schema),
            "reasons": list(record["rejection_reasons"]),
            "state": "pending_review_or_authorized_schema_guided_extraction",
            "executed": False,
        })
    return requests

def run_pipeline(text, source_ref, schema, mode="stable", spans=None):
    validate_schema(schema)
    if not isinstance(text, str) or len(text) > MAX_SOURCE_CHARS:
        raise ValueError("invalid_or_oversized_source")
    if not isinstance(source_ref, str) or not source_ref.strip():
        raise ValueError("explicit_source_ref_required")
    if mode not in {"stable", "semi-stable", "free-form"}:
        raise ValueError("invalid_mode")
    selected = record_spans(text) if spans is None else spans
    if not isinstance(selected, list) or len(selected) > MAX_RECORDS:
        raise ValueError("invalid_or_oversized_record_set")
    errors = span_errors(selected, len(text))
    records = []
    for index, span in enumerate(selected):
        if index in errors:
            record = unresolved_record(source_ref, errors[index])
        else:
            record = extract_record(text, source_ref, span, schema)
            if mode == "free-form":
                reject(record, "free_form_requires_schema_guided_extraction")
        records.append(record)
    validate_batch(records)
    return {
        "parser_version": VERSION, "mode": mode,
        "schema": copy.deepcopy(schema),
        "accepted": [r for r in records if not r["rejection_reasons"]],
        "rejected": [r for r in records if r["rejection_reasons"]],
        "metrics": audit(records),
        "fallback_requests": fallback_requests(records, text, schema),
        "downstream_state": "source_material_requires_owner_validation",
    }
