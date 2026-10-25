#!/usr/bin/env python3
"""Validate a commerce-content-pipeline/v1 review-pain-map artifact."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "commerce-content-pipeline/v1"
ARTIFACT_TYPE = "review-pain-map"
STATUSES = {"ready", "needs-input", "needs-review"}
KEBAB_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
UUID_ID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)
ENVELOPE_KEYS = {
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


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _valid_artifact_id(value: Any) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= 128
        and bool(KEBAB_ID.fullmatch(value) or UUID_ID.fullmatch(value))
    )


def _require_string_list(
    value: Any, path: str, errors: list[str], *, allow_empty: bool = True
) -> list[str]:
    if not isinstance(value, list):
        errors.append(f"{path} must be an array")
        return []
    if not allow_empty and not value:
        errors.append(f"{path} must not be empty")
    valid: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            errors.append(f"{path}[{index}] must be a non-empty string")
        else:
            valid.append(item)
    if len(valid) != len(set(valid)):
        errors.append(f"{path} must not contain duplicates")
    return valid


def validate_document(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["artifact must be a JSON object"]

    missing = sorted(ENVELOPE_KEYS - data.keys())
    if missing:
        errors.append("missing envelope keys: " + ", ".join(missing))
    unexpected = sorted(data.keys() - ENVELOPE_KEYS)
    if unexpected:
        errors.append("unexpected envelope keys: " + ", ".join(unexpected))

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must equal {SCHEMA_VERSION}")
    if data.get("artifact_type") != ARTIFACT_TYPE:
        errors.append(f"artifact_type must equal {ARTIFACT_TYPE}")
    if not _valid_artifact_id(data.get("artifact_id")):
        errors.append("artifact_id must be lowercase kebab-case or RFC 4122 UUID")
    if data.get("status") not in STATUSES:
        errors.append("status is invalid")

    status = data.get("status")
    source_refs = _require_string_list(
        data.get("source_refs"),
        "source_refs",
        errors,
        allow_empty=status == "needs-input",
    )
    for field in ("assumptions", "unknowns", "warnings"):
        _require_string_list(data.get(field), field, errors)
    if status in {"needs-input", "needs-review"} and not (
        data.get("unknowns") or data.get("warnings")
    ):
        errors.append(f"{status} artifact must explain its limitation")

    payload = data.get("payload")
    if not isinstance(payload, dict):
        errors.append("payload must be an object")
        return errors

    required_payload = {
        "input_record_count",
        "unique_review_unit_count",
        "theme_count",
        "themes",
    }
    missing_payload = sorted(required_payload - payload.keys())
    if missing_payload:
        errors.append("missing payload keys: " + ", ".join(missing_payload))

    counts: dict[str, int] = {}
    for field in ("input_record_count", "unique_review_unit_count", "theme_count"):
        value = payload.get(field)
        if not _is_int(value) or value < 0:
            errors.append(f"payload.{field} must be a non-negative integer")
        else:
            counts[field] = value

    if (
        "input_record_count" in counts
        and "unique_review_unit_count" in counts
        and counts["input_record_count"] < counts["unique_review_unit_count"]
    ):
        errors.append("input_record_count must be >= unique_review_unit_count")

    themes = payload.get("themes")
    if not isinstance(themes, list):
        errors.append("payload.themes must be an array")
        return errors
    if len(themes) > 10:
        errors.append("payload.themes must contain at most 10 themes")
    if counts.get("theme_count") != len(themes):
        errors.append("payload.theme_count must equal len(payload.themes)")
    if status in {"ready", "needs-review"} and not themes:
        errors.append(f"{status} artifact must contain at least one theme")
    if status == "needs-input" and themes:
        errors.append(f"{status} artifact must not contain asserted themes")

    theme_ids: set[str] = set()
    frequencies: list[int] = []
    all_theme_sources: set[str] = set()
    for index, theme in enumerate(themes):
        path = f"payload.themes[{index}]"
        if not isinstance(theme, dict):
            errors.append(f"{path} must be an object")
            continue
        required = {
            "theme_id",
            "pain",
            "frequency",
            "evidence_quotes",
            "source_refs",
            "content_direction",
            "keywords",
        }
        missing_theme = sorted(required - theme.keys())
        if missing_theme:
            errors.append(f"{path} missing keys: " + ", ".join(missing_theme))

        theme_id = theme.get("theme_id")
        if not isinstance(theme_id, str) or not theme_id.strip():
            errors.append(f"{path}.theme_id must be a non-empty string")
        elif theme_id in theme_ids:
            errors.append(f"{path}.theme_id must be unique")
        else:
            theme_ids.add(theme_id)
        for field in ("pain", "content_direction"):
            if not isinstance(theme.get(field), str) or not theme.get(field, "").strip():
                errors.append(f"{path}.{field} must be a non-empty string")

        frequency = theme.get("frequency")
        if not _is_int(frequency) or frequency < 1:
            errors.append(f"{path}.frequency must be a positive integer")
        else:
            frequencies.append(frequency)
            if counts.get("unique_review_unit_count", 0) < frequency:
                errors.append(f"{path}.frequency exceeds unique_review_unit_count")

        theme_sources = _require_string_list(
            theme.get("source_refs"), f"{path}.source_refs", errors, allow_empty=False
        )
        all_theme_sources.update(theme_sources)
        keywords = _require_string_list(
            theme.get("keywords"), f"{path}.keywords", errors, allow_empty=False
        )
        if not 3 <= len(keywords) <= 6:
            errors.append(f"{path}.keywords must contain 3 to 6 items")

        evidence = theme.get("evidence_quotes")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{path}.evidence_quotes must be a non-empty array")
            continue
        review_units: set[str] = set()
        evidence_sources: set[str] = set()
        for evidence_index, item in enumerate(evidence):
            evidence_path = f"{path}.evidence_quotes[{evidence_index}]"
            if not isinstance(item, dict):
                errors.append(f"{evidence_path} must be an object")
                continue
            for field in ("quote", "review_unit_id", "source_ref"):
                if not isinstance(item.get(field), str) or not item.get(field, "").strip():
                    errors.append(f"{evidence_path}.{field} must be a non-empty string")
            unit_id = item.get("review_unit_id")
            if isinstance(unit_id, str) and unit_id.strip():
                if unit_id in review_units:
                    errors.append(
                        f"{path} repeats review_unit_id {unit_id}; dedupe within one submission"
                    )
                review_units.add(unit_id)
            source_ref = item.get("source_ref")
            if isinstance(source_ref, str) and source_ref.strip():
                evidence_sources.add(source_ref)
        if _is_int(frequency) and frequency != len(review_units):
            errors.append(
                f"{path}.frequency must equal unique evidence review_unit_id count"
            )
        if not evidence_sources.issubset(set(theme_sources)):
            errors.append(f"{path}.source_refs must cover all evidence source_ref values")

    if frequencies != sorted(frequencies, reverse=True):
        errors.append("payload.themes must be sorted by frequency descending")
    if not all_theme_sources.issubset(set(source_refs)):
        errors.append("envelope source_refs must cover every theme source_ref")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.artifact.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    errors = validate_document(data)
    if errors:
        for error in errors:
            print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print(f"VALID {ARTIFACT_TYPE}: {data['artifact_id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
