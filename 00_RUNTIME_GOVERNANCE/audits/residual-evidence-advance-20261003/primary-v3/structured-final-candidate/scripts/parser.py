"""New review candidate: bounded pure parsing; no I/O, imports of local code or model calls."""

from collections import Counter
from copy import deepcopy
from datetime import date
import json
import math
import re

VERSION = "3.0.0-candidate"
ENVELOPE_SCHEMA = "structured-parse-candidate-v1"
UNIT_SCHEMA = "paishu/knowledge-unit-v2"
MAX_SOURCE_CHARS = 250_000
MAX_RECORDS = 1_000
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{1,127}\Z")
LABEL_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(.*?)\s*\Z")
KINDS = {"string", "string_list", "date", "number", "integer", "boolean"}
COMMON = ("id", "title", "category", "owner", "status", "access_tier",
          "knowledge_types", "last_reviewed")
TYPE_FIELDS = {
    "fact": ("statement",),
    "judgment": ("rationale", "evidence_refs", "uncertainty", "alternatives", "confidence"),
    "action": ("preconditions", "steps", "stop_conditions", "human_approval"),
}


def knowledge_schema():
    """Source fields only; the adapter supplies the fixed target schema identifier."""
    fields = {name: {"type": "string", "required": True} for name in COMMON}
    fields["id"]["id"] = True
    fields["last_reviewed"]["type"] = "date"
    fields["status"]["enum"] = ["draft", "review", "active", "deprecated"]
    fields["access_tier"]["enum"] = ["public", "internal", "confidential"]
    fields["knowledge_types"] = {"type": "string_list", "required": True,
                                  "enum": ["fact", "judgment", "action"]}
    for name in ("statement", "rationale", "uncertainty", "confidence",
                 "human_approval", "relation_evidence", "supersedes"):
        fields[name] = {"type": "string"}
    fields["supersedes"]["id"] = True
    for name in ("evidence_refs", "alternatives", "preconditions", "steps",
                 "stop_conditions", "related_ids"):
        fields[name] = {"type": "string_list", "allow_empty": name in {"alternatives", "related_ids"}}
    fields["related_ids"]["id"] = True
    for name in ("valid_from", "valid_until"):
        fields[name] = {"type": "date", "nullable": True}
    return {"profile": "knowledge-unit-v2", "fields": fields, "threshold": 0.9,
            "min_chars": 1, "max_chars": 10_000, "min_coverage": 0.9}


def validate_schema(schema):
    if not isinstance(schema, dict) or schema.get("profile") not in {"generic", "knowledge-unit-v2"}:
        raise ValueError("invalid_schema_profile")
    if set(schema) - {"profile", "fields", "threshold", "min_chars", "max_chars", "min_coverage"}:
        raise ValueError("unsupported_schema_rule")
    fields = schema.get("fields")
    if not isinstance(fields, dict) or not 1 <= len(fields) <= 100:
        raise ValueError("invalid_schema_fields")
    for name, rule in fields.items():
        if not isinstance(name, str) or not re.fullmatch(r"[a-z_][a-z0-9_]*", name):
            raise ValueError("invalid_field_name")
        if not isinstance(rule, dict) or rule.get("type") not in KINDS:
            raise ValueError("invalid_field_rule")
        if set(rule) - {"type", "required", "enum", "id", "nullable", "allow_empty"}:
            raise ValueError("unsupported_field_rule")
        for flag in ("required", "id", "nullable", "allow_empty"):
            if flag in rule and type(rule[flag]) is not bool:
                raise ValueError("invalid_field_flag")
        if "enum" in rule and (rule["type"] not in {"string", "string_list"}
                               or not isinstance(rule["enum"], list) or not rule["enum"]
                               or not all(isinstance(v, str) for v in rule["enum"])):
            raise ValueError("invalid_enum_rule")
        if rule.get("id") and rule["type"] not in {"string", "string_list"}:
            raise ValueError("invalid_id_rule")
    for name in ("threshold", "min_coverage"):
        value = schema.get(name, 0.9)
        if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("invalid_score_bound")
    low, high = schema.get("min_chars", 1), schema.get("max_chars", 10_000)
    if type(low) is not int or type(high) is not int or not 0 <= low <= high <= MAX_SOURCE_CHARS:
        raise ValueError("invalid_length_bound")
    if schema["profile"] == "knowledge-unit-v2" and fields != knowledge_schema()["fields"]:
        raise ValueError("knowledge_schema_drift")


def normalize(raw, origin=0):
    """One output character maps to one exact original half-open span."""
    chars, spans, changed = [], [], False
    position = 0
    while position < len(raw):
        width = 2 if raw[position:position + 2] == "\r\n" else 1
        original = raw[position:position + width]
        replacement = {"\r\n": "\n", "\r": "\n", "\t": " ",
                       "\u00a0": " ", "：": ":"}.get(original, original)
        chars.append(replacement)
        spans.append([origin + position, origin + position + width])
        changed |= replacement != original
        position += width
    return "".join(chars), spans, ["normalized_character"] if changed else []


def _decode(raw, rule):
    kind = rule["type"]
    if raw == "null" and rule.get("nullable"):
        return None
    if kind in {"string", "date"}:
        value = raw
        if not value.strip():
            raise ValueError("empty_string")
        if kind == "date":
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                raise ValueError("invalid_date")
            date.fromisoformat(value)
    else:
        value = json.loads(raw)
        if kind == "string_list":
            if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
                raise ValueError("invalid_list")
            if not value and not rule.get("allow_empty"):
                raise ValueError("empty_list")
        elif kind == "boolean" and type(value) is not bool:
            raise ValueError("invalid_boolean")
        elif kind == "integer" and type(value) is not int:
            raise ValueError("invalid_integer")
        elif kind == "number" and (type(value) not in (int, float) or not math.isfinite(value)):
            raise ValueError("invalid_number")
    items = value if kind == "string_list" else [value]
    if rule.get("id") and any(ID_RE.fullmatch(v) is None for v in items):
        raise ValueError("invalid_id")
    if "enum" in rule and any(v not in rule["enum"] for v in items):
        raise ValueError("invalid_enum")
    return value


def _span_valid(span, length):
    return (isinstance(span, (list, tuple)) and len(span) == 2
            and all(type(v) is int for v in span) and 0 <= span[0] < span[1] <= length)


def _record_spans(text):
    result, start = [], 0
    for match in re.finditer(r"(?m)^---[ \t]*\r?$", text):
        if text[start:match.start()].strip():
            result.append([start, match.start()])
        start = match.end()
    if text[start:].strip():
        result.append([start, len(text)])
    return result


def _required_issues(fields, schema):
    issues = ["missing_required:" + key for key, rule in schema["fields"].items()
              if rule.get("required") and key not in fields]
    if schema["profile"] == "knowledge-unit-v2":
        for kind in fields.get("knowledge_types", []):
            issues.extend("missing_" + kind + ":" + key for key in TYPE_FIELDS[kind] if key not in fields)
        if fields.get("valid_from") and fields.get("valid_until") and fields["valid_from"] > fields["valid_until"]:
            issues.append("reversed_effective_dates")
        if fields.get("related_ids"):
            evidence = fields.get("relation_evidence", "")
            if any(re.search(r"(?<![A-Za-z0-9._:-])" + re.escape(v) + r"(?![A-Za-z0-9._:-])", evidence) is None
                   for v in fields["related_ids"]):
                issues.append("unsupported_relation_evidence")
    return issues


def _score(raw, coverage, signals, schema, issues):
    reasons = list(signals)
    if len(raw.strip()) < schema.get("min_chars", 1):
        reasons.append("short_record")
    if len(raw) > schema.get("max_chars", 10_000):
        reasons.append("long_record")
    if coverage < schema.get("min_coverage", 0.9):
        reasons.append("low_source_coverage")
    if issues:
        reasons.append("structural_issues")
    score = max(0.0, 1.0 - 0.05 * bool(signals) - 0.25 * bool(issues)
                - 0.2 * sum(r in reasons for r in ("short_record", "long_record", "low_source_coverage")))
    return round(score, 6), sorted(set(reasons)) or ["structural_trace_complete"]


def _parse_record(text, reference, span, schema, mode):
    raw = text[span[0]:span[1]]
    normalized, mapping, signals = normalize(raw, span[0])
    fields, traces, issues, seen = {}, {}, [], set()
    offset = covered = total = 0
    for line in normalized.splitlines(keepends=True):
        body = line.rstrip("\n")
        total += len(body.strip())
        if body.strip():
            match = LABEL_RE.fullmatch(body)
            if not match:
                issues.append("unparsed_line")
            else:
                key, value = match.group(1), match.group(2)
                if key in seen:
                    issues.append("duplicate_field:" + key)
                elif key not in schema["fields"]:
                    issues.append("unknown_field:" + key)
                else:
                    start, end = offset + match.start(2), offset + match.end(2)
                    if start == end:
                        issues.append("invalid_value:" + key)
                    else:
                        field_span = [mapping[start][0], mapping[end - 1][1]]
                        try:
                            parsed = _decode(value, schema["fields"][key])
                            fields[key] = parsed
                            traces[key] = {"source_span": field_span,
                                           "source_value": text[field_span[0]:field_span[1]],
                                           "parsed_value": deepcopy(parsed)}
                            covered += len(body.strip())
                        except (ValueError, TypeError, OverflowError):
                            issues.append("invalid_value:" + key)
                seen.add(key)
        offset += len(line)
    issues.extend(_required_issues(fields, schema))
    if mode == "free-form":
        issues.append("free_form_requires_review")
    confidence, reasons = _score(raw, covered / max(total, 1), signals, schema, issues)
    if confidence < schema.get("threshold", 0.9):
        issues.append("low_confidence")
    return {"schema": ENVELOPE_SCHEMA, "target_schema": schema["profile"],
            "extracted_fields": fields, "field_provenance": traces,
            "source_ref": reference, "source_span": list(span), "source_text": raw,
            "normalization_map": mapping, "extraction_confidence": confidence,
            "confidence_reasons": reasons, "issues": sorted(set(issues)),
            "authoritative": False, "ingestion_ready": False, "review_required": True}


def to_flat_knowledge_unit(envelope):
    """Return a structurally checked flat candidate, never an ingestion decision."""
    pending = {"state": "pending", "unit": None, "authoritative": False,
               "ingestion_ready": False, "review_required": True, "issues": []}
    if not isinstance(envelope, dict) or envelope.get("schema") != ENVELOPE_SCHEMA or envelope.get("target_schema") != "knowledge-unit-v2":
        pending["issues"] = ["unsupported_candidate_contract"]
        return pending
    fields, traces = envelope.get("extracted_fields"), envelope.get("field_provenance")
    if not isinstance(fields, dict) or not isinstance(traces, dict):
        pending["issues"] = ["invalid_candidate_fields"]
        return pending
    schema = knowledge_schema()
    declared_issues = envelope.get("issues", [])
    if not isinstance(declared_issues, list) or not all(isinstance(i, str) for i in declared_issues):
        pending["issues"] = ["invalid_candidate_issues"]
        return pending
    issues = list(declared_issues)
    raw, span = envelope.get("source_text"), envelope.get("source_span")
    if not isinstance(raw, str) or not _span_valid(span, span[1] if isinstance(span, list) and len(span) == 2 and type(span[1]) is int else 0):
        issues.append("unresolvable_source_span")
    elif span[1] - span[0] != len(raw):
        issues.append("unresolvable_source_span")
    if not isinstance(envelope.get("source_ref"), str) or not envelope["source_ref"].strip():
        issues.append("missing_source_ref")
    for key, value in fields.items():
        if not isinstance(key, str):
            issues.append("invalid_candidate_field_name")
            continue
        trace = traces.get(key)
        if key not in schema["fields"]:
            issues.append("unknown_field:" + key)
            continue
        if not isinstance(trace, dict) or not isinstance(raw, str) or "unresolvable_source_span" in issues:
            issues.append("untraceable_field:" + key)
            continue
        bounds = trace.get("source_span")
        if not _span_valid(bounds, span[1]) or bounds[0] < span[0]:
            issues.append("untraceable_field:" + key)
            continue
        source_value = raw[bounds[0] - span[0]:bounds[1] - span[0]]
        try:
            normalized, _, _ = normalize(source_value)
            decoded = _decode(normalized, schema["fields"][key])
            if source_value != trace.get("source_value") or decoded != value or decoded != trace.get("parsed_value"):
                issues.append("provenance_value_mismatch:" + key)
        except (ValueError, TypeError, OverflowError):
            issues.append("invalid_value:" + key)
    # Only decoded, trace-checked values may reach type-dependent validation.
    if not issues:
        issues.extend(_required_issues(fields, schema))
    if issues:
        pending["issues"] = sorted(set(issues))
        return pending
    unit = {"schema_version": UNIT_SCHEMA, **deepcopy(fields),
            "source_ref": envelope["source_ref"], "source_span": list(span),
            "authoritative": False, "ingestion_ready": False, "review_required": True}
    return {**pending, "state": "flat_candidate_requires_owner_review", "unit": unit}


def run_pipeline(text, source_ref, schema=None, mode="stable", spans=None):
    schema = knowledge_schema() if schema is None else deepcopy(schema)
    validate_schema(schema)
    if not isinstance(text, str) or len(text) > MAX_SOURCE_CHARS:
        raise ValueError("invalid_or_oversized_source")
    if not isinstance(source_ref, str) or not source_ref.strip():
        raise ValueError("explicit_source_ref_required")
    if mode not in {"stable", "semi-stable", "free-form"}:
        raise ValueError("invalid_mode")
    selected = _record_spans(text) if spans is None else spans
    if not isinstance(selected, list) or len(selected) > MAX_RECORDS:
        raise ValueError("invalid_record_set")
    if any(not _span_valid(s, len(text)) for s in selected):
        raise ValueError("invalid_source_span")
    ordered = sorted(selected)
    if any(left[1] > right[0] for left, right in zip(ordered, ordered[1:])):
        raise ValueError("overlapping_source_span")
    records = [_parse_record(text, source_ref, s, schema, mode) for s in selected]
    counts = Counter(r["extracted_fields"].get("id") for r in records
                     if isinstance(r["extracted_fields"].get("id"), str))
    for record in records:
        identifier = record["extracted_fields"].get("id")
        if isinstance(identifier, str) and counts.get(identifier, 0) > 1:
            record["issues"] = sorted(set(record["issues"] + ["duplicate_id"]))
    flagged = [r for r in records if r["issues"]]
    requests = [{"source_ref": r["source_ref"], "source_span": r["source_span"],
                 "source_text": r["source_text"], "target_schema": deepcopy(schema),
                 "issues": r["issues"], "executed": False} for r in flagged]
    return {"parser_version": VERSION, "mode": mode, "candidates": records,
            "metrics": {"total": len(records), "structurally_complete": len(records) - len(flagged),
                        "flagged": len(flagged), "review_required": len(records),
                        "fallback_actual": 0, "fallback_pending": len(requests),
                        "sample_warning": "fewer_than_ten" if len(records) < 10 else None},
            "fallback_requests": requests, "authoritative": False, "ingestion_ready": False}
