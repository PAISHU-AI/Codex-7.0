#!/usr/bin/env python3
"""Validate content-whitespace-map and optional niche-entry-map composition."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "commerce-content-pipeline/v1"
ARTIFACT_TYPE = "content-whitespace-map"
UPSTREAM_TYPE = "niche-entry-map"
STATUSES = {"ready", "needs-input", "needs-review"}
COVERAGE_LEVELS = {"saturated", "concentrated", "limited", "absent", "unknown"}
DEMAND_LEVELS = {"direct-evidence", "indirect-signal", "insufficient-evidence"}
VERDICTS = {"validated", "rejected", "needs-review"}
CHECK_RESULTS = {"cleared", "risk", "unknown"}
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


def _string_list(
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


def _evidence_array(
    value: Any,
    path: str,
    errors: list[str],
    *,
    allow_empty: bool = False,
) -> set[str]:
    if not isinstance(value, list):
        errors.append(f"{path} must be an array")
        return set()
    if not allow_empty and not value:
        errors.append(f"{path} must not be empty")
    refs: set[str] = set()
    for index, item in enumerate(value):
        item_path = f"{path}[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{item_path} must be an object")
            continue
        if not isinstance(item.get("observation"), str) or not item.get(
            "observation", ""
        ).strip():
            errors.append(f"{item_path}.observation must be a non-empty string")
        source_ref = item.get("source_ref")
        if not isinstance(source_ref, str) or not source_ref.strip():
            errors.append(f"{item_path}.source_ref must be a non-empty string")
        else:
            refs.add(source_ref)
    return refs


def _validate_upstream(
    upstream: Any, errors: list[str]
) -> dict[str, tuple[str, str]]:
    if not isinstance(upstream, dict):
        errors.append("upstream artifact must be a JSON object")
        return {}
    if upstream.get("schema_version") != SCHEMA_VERSION:
        errors.append("upstream schema_version is incompatible")
    if upstream.get("artifact_type") != UPSTREAM_TYPE:
        errors.append(f"upstream artifact_type must equal {UPSTREAM_TYPE}")
    if not _valid_artifact_id(upstream.get("artifact_id")):
        errors.append(
            "upstream artifact_id must be lowercase kebab-case or RFC 4122 UUID"
        )
    if upstream.get("status") != "ready":
        errors.append("upstream status must be ready for composed execution")
    payload = upstream.get("payload")
    if not isinstance(payload, dict) or not isinstance(payload.get("entries"), list):
        errors.append("upstream payload.entries must be an array")
        return {}
    entries: dict[str, tuple[str, str]] = {}
    for index, entry in enumerate(payload["entries"]):
        path = f"upstream payload.entries[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{path} must be an object")
            continue
        entry_id = entry.get("entry_id")
        target = entry.get("target_segment")
        pain = entry.get("core_pain")
        if not isinstance(entry_id, str) or not entry_id.strip():
            errors.append(f"{path}.entry_id must be a non-empty string")
            continue
        if entry_id in entries:
            errors.append(f"upstream entry_id {entry_id} is duplicated")
            continue
        if not isinstance(target, str) or not target.strip():
            errors.append(f"{path}.target_segment must be a non-empty string")
            continue
        if not isinstance(pain, str) or not pain.strip():
            errors.append(f"{path}.core_pain must be a non-empty string")
            continue
        if not isinstance(entry.get("source_refs"), list):
            errors.append(f"{path}.source_refs must be an array")
        entries[entry_id] = (target, pain)
    return entries


def validate_document(data: Any, upstream: Any | None = None) -> list[str]:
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
    status = data.get("status")
    if status not in STATUSES:
        errors.append("status is invalid")

    source_refs = _string_list(
        data.get("source_refs"),
        "source_refs",
        errors,
        allow_empty=status == "needs-input",
    )
    for field in ("assumptions", "unknowns", "warnings"):
        _string_list(data.get(field), field, errors)
    if status in {"needs-input", "needs-review"} and not (
        data.get("unknowns") or data.get("warnings")
    ):
        errors.append(f"{status} artifact must explain its limitation")

    upstream_entries: dict[str, tuple[str, str]] | None = None
    upstream_refs = [ref for ref in source_refs if ref.startswith(f"artifact:{UPSTREAM_TYPE}:")]
    if upstream is not None:
        upstream_entries = _validate_upstream(upstream, errors)
        if isinstance(upstream, dict) and isinstance(upstream.get("artifact_id"), str):
            expected_ref = f"artifact:{UPSTREAM_TYPE}:{upstream['artifact_id']}"
            if expected_ref not in source_refs:
                errors.append(f"source_refs must include upstream reference {expected_ref}")
    elif upstream_refs:
        errors.append("an upstream reference requires --upstream validation")

    payload = data.get("payload")
    if not isinstance(payload, dict):
        errors.append("payload must be an object")
        return errors
    required_payload = {
        "competitor_content_scope",
        "competitor_scene_matrix",
        "candidate_validations",
        "priority_count",
        "priority_directions",
    }
    missing_payload = sorted(required_payload - payload.keys())
    if missing_payload:
        errors.append("missing payload keys: " + ", ".join(missing_payload))
    scope = payload.get("competitor_content_scope")
    if not isinstance(scope, str):
        errors.append("payload.competitor_content_scope must be a string")
    elif status != "needs-input" and not scope.strip():
        errors.append("payload.competitor_content_scope must not be empty")

    matrix = payload.get("competitor_scene_matrix")
    if not isinstance(matrix, list):
        errors.append("payload.competitor_scene_matrix must be an array")
        matrix = []
    direction_ids: set[str] = set()
    all_nested_refs: set[str] = set()
    for index, direction in enumerate(matrix):
        path = f"payload.competitor_scene_matrix[{index}]"
        if not isinstance(direction, dict):
            errors.append(f"{path} must be an object")
            continue
        required = {
            "direction_id",
            "direction",
            "coverage_level",
            "competitor_refs",
            "coverage_evidence",
            "source_refs",
        }
        absent = sorted(required - direction.keys())
        if absent:
            errors.append(f"{path} missing keys: " + ", ".join(absent))
        direction_id = direction.get("direction_id")
        if not isinstance(direction_id, str) or not direction_id.strip():
            errors.append(f"{path}.direction_id must be a non-empty string")
        elif direction_id in direction_ids:
            errors.append(f"{path}.direction_id must be unique")
        else:
            direction_ids.add(direction_id)
        if not isinstance(direction.get("direction"), str) or not direction.get(
            "direction", ""
        ).strip():
            errors.append(f"{path}.direction must be a non-empty string")
        if direction.get("coverage_level") not in COVERAGE_LEVELS:
            errors.append(f"{path}.coverage_level is invalid")
        _string_list(
            direction.get("competitor_refs"),
            f"{path}.competitor_refs",
            errors,
            allow_empty=False,
        )
        evidence_refs = _evidence_array(
            direction.get("coverage_evidence"), f"{path}.coverage_evidence", errors
        )
        direction_refs = set(
            _string_list(
                direction.get("source_refs"),
                f"{path}.source_refs",
                errors,
                allow_empty=False,
            )
        )
        if not evidence_refs.issubset(direction_refs):
            errors.append(f"{path}.source_refs must cover coverage evidence")
        all_nested_refs.update(direction_refs)

    validations = payload.get("candidate_validations")
    if not isinstance(validations, list):
        errors.append("payload.candidate_validations must be an array")
        validations = []
    candidate_ids: set[str] = set()
    candidate_by_id: dict[str, dict[str, Any]] = {}
    for index, candidate in enumerate(validations):
        path = f"payload.candidate_validations[{index}]"
        if not isinstance(candidate, dict):
            errors.append(f"{path} must be an object")
            continue
        required = {
            "entry_id",
            "target_segment",
            "core_pain",
            "matrix_direction_ids",
            "coverage_level",
            "coverage_evidence",
            "pseudo_gap_checks",
            "demand_evidence_level",
            "demand_evidence",
            "verdict",
            "rationale",
            "source_refs",
        }
        absent = sorted(required - candidate.keys())
        if absent:
            errors.append(f"{path} missing keys: " + ", ".join(absent))
        entry_id = candidate.get("entry_id")
        if not isinstance(entry_id, str) or not entry_id.strip():
            errors.append(f"{path}.entry_id must be a non-empty string")
        elif entry_id in candidate_ids:
            errors.append(f"{path}.entry_id must be unique")
        else:
            candidate_ids.add(entry_id)
            candidate_by_id[entry_id] = candidate
        for field in ("target_segment", "core_pain", "rationale"):
            if not isinstance(candidate.get(field), str) or not candidate.get(
                field, ""
            ).strip():
                errors.append(f"{path}.{field} must be a non-empty string")
        matrix_ids = _string_list(
            candidate.get("matrix_direction_ids"),
            f"{path}.matrix_direction_ids",
            errors,
            allow_empty=False,
        )
        if not set(matrix_ids).issubset(direction_ids):
            errors.append(f"{path}.matrix_direction_ids must exist in scene matrix")
        if candidate.get("coverage_level") not in COVERAGE_LEVELS:
            errors.append(f"{path}.coverage_level is invalid")
        coverage_refs = _evidence_array(
            candidate.get("coverage_evidence"), f"{path}.coverage_evidence", errors
        )
        demand_level = candidate.get("demand_evidence_level")
        if demand_level not in DEMAND_LEVELS:
            errors.append(f"{path}.demand_evidence_level is invalid")
        demand_refs = _evidence_array(
            candidate.get("demand_evidence"),
            f"{path}.demand_evidence",
            errors,
            allow_empty=demand_level == "insufficient-evidence",
        )
        verdict = candidate.get("verdict")
        if verdict not in VERDICTS:
            errors.append(f"{path}.verdict is invalid")
        if verdict == "validated" and demand_level == "insufficient-evidence":
            errors.append(f"{path} cannot validate insufficient demand evidence")

        check_refs: set[str] = set()
        checks = candidate.get("pseudo_gap_checks")
        check_results: list[str] = []
        if not isinstance(checks, list) or not checks:
            errors.append(f"{path}.pseudo_gap_checks must be a non-empty array")
            checks = []
        for check_index, check in enumerate(checks):
            check_path = f"{path}.pseudo_gap_checks[{check_index}]"
            if not isinstance(check, dict):
                errors.append(f"{check_path} must be an object")
                continue
            for field in ("check", "evidence"):
                if not isinstance(check.get(field), str) or not check.get(
                    field, ""
                ).strip():
                    errors.append(f"{check_path}.{field} must be a non-empty string")
            result = check.get("result")
            if result not in CHECK_RESULTS:
                errors.append(f"{check_path}.result is invalid")
            else:
                check_results.append(result)
            check_refs.update(
                _string_list(
                    check.get("source_refs"),
                    f"{check_path}.source_refs",
                    errors,
                    allow_empty=result == "unknown",
                )
            )
        if verdict == "validated" and any(result != "cleared" for result in check_results):
            errors.append(f"{path} validated verdict requires all pseudo-gap checks cleared")
        if verdict == "needs-review" and status != "needs-review":
            errors.append(f"{path} needs-review verdict requires artifact status needs-review")

        candidate_refs = set(
            _string_list(
                candidate.get("source_refs"),
                f"{path}.source_refs",
                errors,
                allow_empty=False,
            )
        )
        if not (coverage_refs | demand_refs | check_refs).issubset(candidate_refs):
            errors.append(f"{path}.source_refs must cover all validation evidence")
        all_nested_refs.update(candidate_refs)

    if upstream_entries is not None:
        if candidate_ids != set(upstream_entries):
            errors.append(
                "candidate_validations entry_id set must exactly match all upstream entries"
            )
        for entry_id, (target, pain) in upstream_entries.items():
            candidate = candidate_by_id.get(entry_id)
            if candidate is None:
                continue
            if candidate.get("target_segment") != target:
                errors.append(f"candidate {entry_id} target_segment changed from upstream")
            if candidate.get("core_pain") != pain:
                errors.append(f"candidate {entry_id} core_pain changed from upstream")

    priority_count = payload.get("priority_count")
    if not _is_int(priority_count) or priority_count < 0:
        errors.append("payload.priority_count must be a non-negative integer")
    priorities = payload.get("priority_directions")
    if not isinstance(priorities, list):
        errors.append("payload.priority_directions must be an array")
        priorities = []
    if len(priorities) > 3:
        errors.append("payload.priority_directions must contain at most three items")
    if _is_int(priority_count) and priority_count != len(priorities):
        errors.append("payload.priority_count must equal len(payload.priority_directions)")
    ranks: list[int] = []
    priority_ids: set[str] = set()
    for index, priority in enumerate(priorities):
        path = f"payload.priority_directions[{index}]"
        if not isinstance(priority, dict):
            errors.append(f"{path} must be an object")
            continue
        required = {
            "rank",
            "entry_id",
            "direction",
            "demand_evidence_level",
            "why_competitors_miss",
            "why_users_need",
            "source_refs",
        }
        absent = sorted(required - priority.keys())
        if absent:
            errors.append(f"{path} missing keys: " + ", ".join(absent))
        rank = priority.get("rank")
        if not _is_int(rank) or rank < 1:
            errors.append(f"{path}.rank must be a positive integer")
        else:
            ranks.append(rank)
        entry_id = priority.get("entry_id")
        if not isinstance(entry_id, str) or not entry_id.strip():
            errors.append(f"{path}.entry_id must be a non-empty string")
        elif entry_id in priority_ids:
            errors.append(f"{path}.entry_id must be unique among priorities")
        else:
            priority_ids.add(entry_id)
        candidate = candidate_by_id.get(entry_id)
        if not candidate or candidate.get("verdict") != "validated":
            errors.append(f"{path}.entry_id must reference a validated candidate")
        level = priority.get("demand_evidence_level")
        if level == "insufficient-evidence" or level not in DEMAND_LEVELS:
            errors.append(f"{path}.demand_evidence_level is not eligible")
        elif candidate and level != candidate.get("demand_evidence_level"):
            errors.append(f"{path}.demand_evidence_level must match candidate")
        for field in ("direction", "why_competitors_miss", "why_users_need"):
            if not isinstance(priority.get(field), str) or not priority.get(
                field, ""
            ).strip():
                errors.append(f"{path}.{field} must be a non-empty string")
        priority_refs = _string_list(
            priority.get("source_refs"), f"{path}.source_refs", errors, allow_empty=False
        )
        all_nested_refs.update(priority_refs)
    if ranks != list(range(1, len(priorities) + 1)):
        errors.append("priority ranks must be contiguous and start at 1")

    if status in {"ready", "needs-review"} and (not matrix or not validations):
        errors.append(f"{status} artifact requires a matrix and candidate validations")
    if status == "needs-input" and (matrix or validations or priorities):
        errors.append("needs-input artifact must not contain asserted analysis")
    if not all_nested_refs.issubset(set(source_refs)):
        errors.append("envelope source_refs must cover every nested source_ref")
    return errors


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--upstream", type=Path)
    args = parser.parse_args()
    try:
        data = _load(args.artifact)
        upstream = _load(args.upstream) if args.upstream else None
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    errors = validate_document(data, upstream)
    if errors:
        for error in errors:
            print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print(f"VALID {ARTIFACT_TYPE}: {data['artifact_id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
