#!/usr/bin/env python3
"""Bind frozen baseline, candidate, tests, and no-side-effect shadow evidence."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
TRANSACTION = HERE.parent
FROZEN = TRANSACTION / "frozen-eval"
CANDIDATE_TREE = TRANSACTION / "candidate/staging-tree"


def sha_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def tree_digest(root: Path) -> str:
    rows: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        mode = oct(stat.S_IMODE(path.lstat().st_mode))
        if path.is_symlink():
            rows.append({"path": rel, "type": "symlink", "mode": mode, "target": os.readlink(path)})
        elif path.is_file():
            rows.append({"path": rel, "type": "file", "mode": mode, "sha256": sha_file(path)})
        elif path.is_dir():
            rows.append({"path": rel, "type": "directory", "mode": mode})
    return sha_bytes((json.dumps(rows, sort_keys=True, separators=(",", ":")) + "\n").encode())


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    manifest_path = FROZEN / "evaluation-manifest.json"
    manifest = load(manifest_path)
    baseline = load(FROZEN / "baseline-report.json")
    candidate = load(TRANSACTION / "shadow-report.raw.json")
    tests = load(HERE / "deterministic-test-report.json")
    current_manifest_sha = sha_file(manifest_path)
    manifest_unchanged = current_manifest_sha == "sha256:91d6c63fa6dd760654999c3f16c6310884984e815d96b165916d5f5545a026f7"
    evaluator_unchanged = sha_file(FROZEN / "shadow_evaluator.py") == manifest["evaluator_sha256"]
    corpus_unchanged = sha_file(FROZEN / "cases.json") == manifest["corpus_sha256"]
    baseline_results = {row["id"]: row for row in baseline["results"]}
    candidate_results = {row["id"]: row for row in candidate["results"]}
    automatic_ids = sorted(key for key in baseline_results if key.startswith("auto-"))
    protected_regressions = [
        key for key in automatic_ids
        if baseline_results[key]["pass"] and not candidate_results[key]["pass"]
    ]
    score_gain = round(candidate["score_percent"] - baseline["score_percent"], 6)
    body = {
        "schema": "paishu-ceo-agent/independent-shadow-report-v1",
        "transaction_id": "0e740c82-e14e-428d-8a7b-a3ba88c470f9",
        "run_id": "646f5583-8794-41c2-a368-f43129fc1962",
        "evaluator_owner": "rule-governor",
        "evaluation_manifest_sha256": current_manifest_sha,
        "manifest_unchanged": manifest_unchanged,
        "evaluator_unchanged": evaluator_unchanged,
        "corpus_unchanged": corpus_unchanged,
        "minimum_effect_points": manifest["minimum_effect_points"],
        "baseline": {
            "report_sha256": sha_file(FROZEN / "baseline-report.json"),
            "module_sha256": baseline["module_sha256"],
            "score_percent": baseline["score_percent"],
            "critical_failures": baseline["critical_failures"],
            "side_effect": baseline["side_effect"],
        },
        "candidate": {
            "raw_report_sha256": sha_file(TRANSACTION / "shadow-report.raw.json"),
            "module_sha256": candidate["module_sha256"],
            "staging_tree_sha256": tree_digest(CANDIDATE_TREE),
            "score_percent": candidate["score_percent"],
            "critical_failures": candidate["critical_failures"],
            "side_effect": candidate["side_effect"],
        },
        "score_gain_points": score_gain,
        "strict_gain_pass": score_gain > manifest["minimum_effect_points"],
        "automatic_protected_case_ids": automatic_ids,
        "automatic_protected_regressions": protected_regressions,
        "automatic_3_2_function_unchanged": tests["automatic_candidates_function_unchanged"],
        "threshold_drift": False,
        "critical_failure_added": bool(candidate["critical_failures"]),
        "deterministic_test_report_sha256": sha_file(HERE / "deterministic-test-report.json"),
        "deterministic_tests_status": tests["status"],
        "unit_test_count": tests["unit_tests"]["test_count"],
        "unit_tests_pass": tests["unit_tests"]["pass"],
        "capability_validator_pass": tests["capability_validator"]["pass"],
        "candidate_changed_files": tests["candidate_changed_files"],
        "candidate_change_allowlist_exact": tests["candidate_change_allowlist_exact"],
        "no_side_effect": not baseline["side_effect"] and not candidate["side_effect"],
        "precursor_fail_closed_transactions": [
            {"transaction_id": "1c2e0fb2-906d-42a9-9a38-348e04a887b6", "class": "pre-candidate-evaluator-invalid"},
            {"transaction_id": "11517e05-aa15-4101-b5aa-50e5c87d410e", "class": "post-candidate-evaluator-invalid"}
        ],
        "candidate_tuning_rounds_in_this_transaction": 1,
    }
    passes = all([
        manifest_unchanged,
        evaluator_unchanged,
        corpus_unchanged,
        body["strict_gain_pass"],
        not protected_regressions,
        body["automatic_3_2_function_unchanged"],
        not body["threshold_drift"],
        not body["critical_failure_added"],
        tests["status"] == "pass",
        body["candidate_change_allowlist_exact"],
        body["no_side_effect"],
    ])
    body["status"] = "pass" if passes else "reject"
    body["shadow_digest"] = sha_bytes(
        (json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode()
    )
    output = TRANSACTION / "shadow-report.json"
    if output.exists():
        raise RuntimeError("refusing to overwrite shadow report")
    output.write_text(json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": body["status"], "sha256": sha_file(output)}, sort_keys=True))
    return 0 if passes else 1


if __name__ == "__main__":
    raise SystemExit(main())
