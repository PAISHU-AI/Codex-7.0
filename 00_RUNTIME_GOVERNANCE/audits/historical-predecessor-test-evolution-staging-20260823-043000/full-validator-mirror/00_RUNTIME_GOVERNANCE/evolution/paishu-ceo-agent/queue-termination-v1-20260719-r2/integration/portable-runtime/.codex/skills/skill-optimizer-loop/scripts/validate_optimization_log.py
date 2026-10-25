#!/usr/bin/env python3
"""Validate Skill Optimizer Loop v1.2 JSON logs with no third-party dependencies."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any


SHA256 = re.compile(r"^[0-9a-f]{64}$")
OPS = {"add", "delete", "replace"}
VERDICTS = {"accept", "reject"}
STOP_CONDITIONS = {"budget_exhausted", "dry_rounds", "sub_noise_gain", "user_stop"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a Skill Optimizer Loop JSON log.")
    parser.add_argument("log", type=Path, help="Path to optimization-log.json")
    return parser.parse_args()


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def require_mapping(value: Any, path: str, errors: list[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        errors.append(f"{path}: expected object")
        return {}
    return value


def require_list(value: Any, path: str, errors: list[str]) -> list[Any]:
    if not isinstance(value, list):
        errors.append(f"{path}: expected array")
        return []
    return value


def require_text(mapping: dict[str, Any], key: str, path: str, errors: list[str]) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{path}.{key}: expected non-empty string")
        return ""
    return value


def require_sha(mapping: dict[str, Any], key: str, path: str, errors: list[str]) -> str:
    value = require_text(mapping, key, path, errors)
    if value and not SHA256.fullmatch(value):
        errors.append(f"{path}.{key}: expected lowercase SHA-256")
    return value


def validate(data: Any) -> list[str]:
    errors: list[str] = []
    root = require_mapping(data, "$", errors)
    if root.get("schema_version") != "1.2":
        errors.append("$.schema_version: expected '1.2'")

    run = require_mapping(root.get("run"), "$.run", errors)
    require_text(run, "doc_name", "$.run", errors)
    require_text(run, "scoring_criterion", "$.run", errors)
    if run.get("metric_direction") != "higher_is_better":
        errors.append("$.run.metric_direction: expected 'higher_is_better'")
    minimum_effect = run.get("minimum_effect")
    if not is_number(minimum_effect) or minimum_effect <= 0:
        errors.append("$.run.minimum_effect: expected number > 0")
        minimum_effect = float("inf")
    for key in ("train_size", "heldout_size", "test_slice_size", "round_budget"):
        value = run.get(key)
        lower = 0 if key == "test_slice_size" else 1
        if not isinstance(value, int) or isinstance(value, bool) or value < lower:
            errors.append(f"$.run.{key}: expected integer >= {lower}")
    require_sha(run, "source_doc_sha256", "$.run", errors)

    manifest = require_mapping(run.get("evaluation_manifest"), "$.run.evaluation_manifest", errors)
    require_sha(manifest, "task_manifest_sha256", "$.run.evaluation_manifest", errors)
    require_sha(manifest, "model_config_sha256", "$.run.evaluation_manifest", errors)
    require_text(manifest, "evaluator_version", "$.run.evaluation_manifest", errors)
    require_text(manifest, "harness_version", "$.run.evaluation_manifest", errors)
    seeds = require_list(manifest.get("seeds"), "$.run.evaluation_manifest.seeds", errors)
    if not seeds or any(not isinstance(seed, int) or isinstance(seed, bool) for seed in seeds):
        errors.append("$.run.evaluation_manifest.seeds: expected non-empty integer array")
    require_mapping(manifest.get("protected_metrics"), "$.run.evaluation_manifest.protected_metrics", errors)
    critical_ids = require_list(
        manifest.get("critical_task_ids"), "$.run.evaluation_manifest.critical_task_ids", errors
    )
    if any(not isinstance(item, str) or not item for item in critical_ids):
        errors.append("$.run.evaluation_manifest.critical_task_ids: expected string array")

    rounds = require_list(root.get("rounds"), "$.rounds", errors)
    accepted = 0
    rejected = 0
    previous_candidate = run.get("source_doc_sha256")
    for index, raw_round in enumerate(rounds):
        path = f"$.rounds[{index}]"
        item = require_mapping(raw_round, path, errors)
        if item.get("round") != index + 1:
            errors.append(f"{path}.round: expected {index + 1}")
        source_hash = require_sha(item, "source_doc_sha256", path, errors)
        candidate_hash = require_sha(item, "candidate_doc_sha256", path, errors)
        require_text(item, "candidate_artifact", path, errors)
        if source_hash and candidate_hash and source_hash == candidate_hash:
            errors.append(f"{path}: source and candidate hashes must differ")
        if source_hash and previous_candidate and source_hash != previous_candidate:
            errors.append(f"{path}.source_doc_sha256: does not match current accepted checkpoint")

        edits = require_list(item.get("edits"), f"{path}.edits", errors)
        if not 1 <= len(edits) <= 4:
            errors.append(f"{path}.edits: expected 1..4 edits")
        edit_ids: set[str] = set()
        for edit_index, raw_edit in enumerate(edits):
            edit_path = f"{path}.edits[{edit_index}]"
            edit = require_mapping(raw_edit, edit_path, errors)
            edit_id = require_text(edit, "id", edit_path, errors)
            if edit_id in edit_ids:
                errors.append(f"{edit_path}.id: duplicate edit id")
            edit_ids.add(edit_id)
            if edit.get("op") not in OPS:
                errors.append(f"{edit_path}.op: expected one of {sorted(OPS)}")
            for key in ("rule", "targets_symptom", "expected_effect"):
                require_text(edit, key, edit_path, errors)

        before = item.get("heldout_before")
        after = item.get("heldout_after")
        gain = item.get("measured_gain")
        if not all(is_number(value) for value in (before, after, gain)):
            errors.append(f"{path}: heldout scores and measured_gain must be finite numbers")
        elif not math.isclose(gain, after - before, rel_tol=1e-9, abs_tol=1e-9):
            errors.append(f"{path}.measured_gain: must equal heldout_after - heldout_before")

        verdict = item.get("verdict")
        if verdict not in VERDICTS:
            errors.append(f"{path}.verdict: expected accept or reject")
        require_text(item, "reason", path, errors)
        regressions = require_list(
            item.get("protected_metric_regressions"), f"{path}.protected_metric_regressions", errors
        )
        critical_failures = require_list(
            item.get("new_critical_failures"), f"{path}.new_critical_failures", errors
        )
        reuse = item.get("heldout_reuse_count")
        if not isinstance(reuse, int) or isinstance(reuse, bool) or reuse < 1:
            errors.append(f"{path}.heldout_reuse_count: expected integer >= 1")
        if isinstance(reuse, int) and reuse > 3 and item.get("rotation_recorded") is not True:
            errors.append(f"{path}.rotation_recorded: required when heldout_reuse_count > 3")

        if verdict == "accept":
            accepted += 1
            if not is_number(gain) or gain <= minimum_effect:
                errors.append(f"{path}: accepted gain must be strictly greater than minimum_effect")
            if regressions:
                errors.append(f"{path}: accepted round has protected metric regressions")
            if critical_failures:
                errors.append(f"{path}: accepted round has new critical failures")
            previous_candidate = candidate_hash
        elif verdict == "reject":
            rejected += 1

    require_list(root.get("rejected_edit_log"), "$.rejected_edit_log", errors)
    require_list(root.get("epochs"), "$.epochs", errors)
    final = require_mapping(root.get("final"), "$.final", errors)
    final_hash = require_sha(final, "final_doc_sha256", "$.final", errors)
    if final_hash and previous_candidate and final_hash != previous_candidate:
        errors.append("$.final.final_doc_sha256: does not match final accepted checkpoint")
    if final.get("total_accepted") != accepted:
        errors.append(f"$.final.total_accepted: expected {accepted}")
    if final.get("total_rejected") != rejected:
        errors.append(f"$.final.total_rejected: expected {rejected}")
    if final.get("stop_condition") not in STOP_CONDITIONS:
        errors.append(f"$.final.stop_condition: expected one of {sorted(STOP_CONDITIONS)}")
    estimate = final.get("doc_token_estimate")
    if not isinstance(estimate, int) or isinstance(estimate, bool) or estimate < 1:
        errors.append("$.final.doc_token_estimate: expected integer >= 1")
    test_score = final.get("test_slice_score")
    if test_score is not None and not is_number(test_score):
        errors.append("$.final.test_slice_score: expected number or null")
    if run.get("test_slice_size", 0) > 0 and test_score is None:
        errors.append("$.final.test_slice_score: required when test_slice_size > 0")
    return errors


def main() -> int:
    args = parse_args()
    try:
        data = json.loads(args.log.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, indent=2))
        return 1
    errors = validate(data)
    print(json.dumps({"ok": not errors, "errors": errors}, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
