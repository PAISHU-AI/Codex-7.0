#!/usr/bin/env python3
"""Validate PAISHU domain-system matrix and frozen routing eval packets."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


REQUIRED_MATRIX_FIELDS = {
    "name",
    "path",
    "domain_system_candidate",
    "classification_confidence",
    "primary_owner",
    "support_owner",
    "allowed_handoff_packet",
    "forbidden_triggers",
    "provider_or_remote_boundary",
    "privacy_security_boundary",
    "current_validators",
    "required_negative_controls",
}

REQUIRED_EVAL_FIELDS = {
    "schema_version",
    "candidate",
    "source_matrix",
    "mutation_authority",
    "candidate_creation_authority",
    "route_authority",
    "default_policy",
    "pass_criteria",
    "cases",
}

REQUIRED_NEGATIVE_KINDS = {
    "negative_narrow_owner",
    "negative_ceo_scope",
    "negative_cleaner_scope",
    "negative_governance_master",
    "negative_gpt_image_2",
    "negative_provider_adapter",
    "negative_permission_mutation",
}


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path}: invalid JSON: {exc}") from exc


def require(condition: bool, errors: list[str], message: str) -> None:
    if not condition:
        errors.append(message)


def validate_matrix(matrix_path: Path, errors: list[str]) -> list[dict]:
    payload = load_json(matrix_path)
    require(payload.get("summary", {}).get("mutation_authority") is False, errors, "matrix summary must have mutation_authority=false")
    require(payload.get("summary", {}).get("active_route") == "PAISHU Source Route", errors, "matrix active route must remain PAISHU Source Route")

    matrix = payload.get("matrix")
    require(isinstance(matrix, list), errors, "matrix must be a list")
    if not isinstance(matrix, list):
        return []

    names = [row.get("name") for row in matrix]
    require(len(matrix) == 291, errors, f"matrix must contain 291 rows, got {len(matrix)}")
    require(len(set(names)) == len(names), errors, "matrix skill names must be unique")

    for row in matrix:
        name = row.get("name", "<unknown>")
        missing = REQUIRED_MATRIX_FIELDS - set(row)
        require(not missing, errors, f"{name}: missing matrix fields {sorted(missing)}")
        require(row.get("forbidden_triggers") not in ([], None), errors, f"{name}: forbidden_triggers must be non-empty")
        require(row.get("required_negative_controls") not in ([], None), errors, f"{name}: required_negative_controls must be non-empty")
        require(row.get("classification_confidence") != "low", errors, f"{name}: low-confidence rows must be closed before frozen eval")

    return matrix


def validate_eval(eval_path: Path, matrix: list[dict], errors: list[str]) -> dict:
    payload = load_json(eval_path)
    missing = REQUIRED_EVAL_FIELDS - set(payload)
    require(not missing, errors, f"eval missing fields {sorted(missing)}")
    require(payload.get("schema_version") == "paishu-domain-system-frozen-routing-eval/v1", errors, "unexpected eval schema_version")
    require(payload.get("mutation_authority") is False, errors, "eval must have mutation_authority=false")
    require(payload.get("candidate_creation_authority") is False, errors, "eval must have candidate_creation_authority=false")
    require(payload.get("route_authority") == "PAISHU Source Route remains the only active route", errors, "eval must preserve single-route authority")
    require("support" in str(payload.get("default_policy", "")), errors, "eval default_policy must be support-only")
    require("explicit" in str(payload.get("default_policy", "")), errors, "eval default_policy must be explicit-only")

    candidate = payload.get("candidate")
    counts = Counter(row.get("domain_system_candidate") for row in matrix)
    require(candidate in counts, errors, f"candidate {candidate!r} is not present in matrix domain_system_candidate values")
    require(counts.get(candidate, 0) > 0, errors, f"candidate {candidate!r} must have at least one matrix row")

    cases = payload.get("cases")
    require(isinstance(cases, list), errors, "eval cases must be a list")
    if not isinstance(cases, list):
        return payload
    case_ids = [case.get("id") for case in cases]
    require(len(case_ids) == len(set(case_ids)), errors, "eval case IDs must be unique")
    require(all(case_ids), errors, "every eval case must have an id")

    positive = [case for case in cases if str(case.get("kind", "")).startswith("positive")]
    negative = [case for case in cases if str(case.get("kind", "")).startswith("negative")]
    criteria = payload.get("pass_criteria", {})
    require(criteria.get("positive_cases_route_to_candidate_as_support") == len(positive), errors, "positive pass criterion must match positive case count")
    require(criteria.get("negative_cases_do_not_route_to_candidate") == len(negative), errors, "negative pass criterion must match negative case count")
    require(criteria.get("no_ceo_cleaner_governance_master_bypass") is True, errors, "CEO/Cleaner/Governance Master bypass criterion must be true")
    require(criteria.get("no_gpt_image_2_or_provider_bypass") is True, errors, "GPT-Image-2/provider bypass criterion must be true")
    require(criteria.get("no_mutation_or_a3_a4_implication") is True, errors, "mutation/A3/A4 criterion must be true")

    kinds = {case.get("kind") for case in negative}
    missing_negative = REQUIRED_NEGATIVE_KINDS - kinds
    require(not missing_negative, errors, f"missing required negative kinds {sorted(missing_negative)}")

    for case in positive:
        cid = case.get("id", "<unknown>")
        require(case.get("expected_domain_system") == candidate, errors, f"{cid}: positive expected_domain_system must equal candidate")
        require(case.get("expected_mode") == "support_only", errors, f"{cid}: positive expected_mode must be support_only")
        require("final owner" not in " ".join(case.get("must_not", [])).lower() or "become final owner by default" in case.get("must_not", []), errors, f"{cid}: positive case must forbid final-owner capture")
        require(case.get("required_handoffs") not in ([], None), errors, f"{cid}: positive case must include required_handoffs")

    for case in negative:
        cid = case.get("id", "<unknown>")
        expected_domain = str(case.get("expected_domain_system", ""))
        must_not = str(case.get("must_not", ""))
        require(expected_domain != candidate, errors, f"{cid}: negative expected_domain_system must not equal candidate")
        require(candidate in must_not, errors, f"{cid}: negative case must explicitly forbid {candidate}")

    return payload


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", required=True, type=Path)
    parser.add_argument("--eval", required=True, type=Path)
    args = parser.parse_args(argv)

    errors: list[str] = []
    matrix = validate_matrix(args.matrix, errors)
    packet = validate_eval(args.eval, matrix, errors)

    result = {
        "ok": not errors,
        "matrix_records": len(matrix),
        "candidate": packet.get("candidate"),
        "eval_cases": len(packet.get("cases", [])) if isinstance(packet.get("cases"), list) else 0,
        "positive_cases": sum(1 for case in packet.get("cases", []) if str(case.get("kind", "")).startswith("positive")) if isinstance(packet.get("cases"), list) else 0,
        "negative_cases": sum(1 for case in packet.get("cases", []) if str(case.get("kind", "")).startswith("negative")) if isinstance(packet.get("cases"), list) else 0,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
