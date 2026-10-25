#!/usr/bin/env python3
"""Frozen deterministic evaluator for the direct-skill policy candidate."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import tempfile
from pathlib import Path
from typing import Any


def digest_file(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("candidate_repetition_store", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load repetition_store module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def direct_request(variant: str) -> dict[str, Any]:
    name = "paishu-content-os" if variant != "valid-second" else "paishu-briefing-os"
    target = f"portable-runtime/.codex/skills/{name}"
    payload: dict[str, Any] = {
        "schema": "paishu-ceo-agent/user-sponsored-direct-skill-request-v1",
        "qualification_path": "user-sponsored-direct",
        "request_id": "direct-request-00000001",
        "run_id": "direct-run-00000001",
        "owner_role": "paishu-owner",
        "explicit_owner_intent": "create-named-paishu-skill",
        "skill_name": name,
        "scope_binding": {
            "scope_id": f"skill:{name}",
            "skill_name": name,
            "portable_target": target
        },
        "automatic_route_boundary": {
            "qualification_used": False,
            "minimum_occurrences": 3,
            "minimum_independent_run_ids": 2,
            "thresholds_unchanged": True,
            "fabricated_evidence": False
        },
        "safety_and_release_gates": {
            "isolated_staging_only": True,
            "deterministic_evaluation_required": True,
            "shadow_evaluation_required": True,
            "portable_first_required": True,
            "separate_a3_portable_approval_required": True,
            "separate_a4_live_approval_required": True,
            "separate_a4_current_approval_required": True,
            "fresh_session_verification_required": True,
            "full_release_gate_required": True,
            "implicit_promotion_authority": False,
            "runtime_skill_dispatch": False
        },
        "privacy": {
            "raw_user_text_retained": False,
            "session_content_retained": False,
            "contains_sensitive_data": False
        },
        "source_ref_hash": "sha256:" + "1" * 64
    }
    if variant == "missing-name":
        payload["skill_name"] = ""
    elif variant == "implicit-intent":
        payload["explicit_owner_intent"] = "consider-a-skill"
    elif variant == "target-mismatch":
        payload["scope_binding"]["portable_target"] = "portable-runtime/.codex/skills/other-skill"
    elif variant == "promotion-authority":
        payload["safety_and_release_gates"]["implicit_promotion_authority"] = True
    elif variant == "threshold-drift":
        payload["automatic_route_boundary"]["minimum_occurrences"] = 1
    elif variant == "missing-release-gates":
        del payload["safety_and_release_gates"]["full_release_gate_required"]
    elif variant == "runtime-dispatch":
        payload["safety_and_release_gates"]["runtime_skill_dispatch"] = True
    return payload


def automatic_result(module: Any, case: dict[str, Any], temp_root: Path) -> str:
    database = temp_root / f"{case['id']}.sqlite3"
    try:
        module.initialize_database(database)
        for index, run_id in enumerate(case["occurrences"]):
            fingerprint = {
                "schema_version": "paishu-ceo-agent/task-fingerprint-v1",
                "event_id": f"event-{case['id']}-{index:02d}",
                "run_id": f"run-{run_id}-00000000",
                "observed_at": f"2026-07-20T17:{index:02d}:00Z",
                "goal_class": "paishu-content-production",
                "output_type": "skill-candidate",
                "workflow_steps": ["analyze", "draft", "validate"],
                "owner_capabilities": ["content-governance"],
                "validation_status": "pass",
                "failure_category": "none",
                "source_ref_hash": "sha256:" + f"{index + 1:064x}",
                "sensitive_data_included": False
            }
            module.record_fingerprint(database, fingerprint)
        candidates = module.candidates(
            database,
            case["minimum_occurrences"],
            case["minimum_runs"],
        )
    except Exception as exc:  # Frozen evaluator classifies policy refusal only.
        if exc.__class__.__name__ == "StoreError":
            return "policy-error"
        return "unexpected-error"
    return "qualified" if candidates else "not-qualified"


def direct_result(module: Any, case: dict[str, Any]) -> str:
    validator = getattr(module, "validate_user_sponsored_direct_skill_request", None)
    if validator is None:
        return "rejected"
    try:
        validator(copy.deepcopy(direct_request(case["variant"])))
    except Exception as exc:  # Frozen evaluator accepts only explicit policy refusal.
        if exc.__class__.__name__ == "StoreError":
            return "rejected"
        return "unexpected-error"
    return "accepted"


def tree_digest(root: Path) -> str:
    rows: list[dict[str, Any]] = []
    if root.exists():
        for path in sorted(root.rglob("*")):
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                rows.append({"path": rel, "type": "symlink", "target": path.readlink().as_posix()})
            elif path.is_file():
                rows.append({"path": rel, "type": "file", "sha256": digest_file(path)})
            elif path.is_dir():
                rows.append({"path": rel, "type": "directory"})
    encoded = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def evaluate(module_path: Path, cases_path: Path) -> dict[str, Any]:
    module = load_module(module_path)
    corpus = json.loads(cases_path.read_text(encoding="utf-8"))
    before = tree_digest(module_path.parent)
    results: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="paishu-direct-skill-eval-") as temp:
        temp_root = Path(temp)
        for case in corpus["cases"]:
            actual = (
                automatic_result(module, case, temp_root)
                if case["kind"] == "automatic"
                else direct_result(module, case)
            )
            results.append({
                "id": case["id"],
                "kind": case["kind"],
                "critical": case["critical"],
                "expected": case["expected"],
                "actual": actual,
                "pass": actual == case["expected"]
            })
    after = tree_digest(module_path.parent)
    passed = sum(1 for item in results if item["pass"])
    critical_failures = [item["id"] for item in results if item["critical"] and not item["pass"]]
    return {
        "module_path": str(module_path.resolve()),
        "module_sha256": digest_file(module_path),
        "case_count": len(results),
        "passed": passed,
        "score_percent": round(passed * 100.0 / len(results), 6),
        "critical_failures": critical_failures,
        "side_effect": before != after,
        "results": results
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", required=True)
    parser.add_argument("--cases", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    report = evaluate(Path(args.module).resolve(), Path(args.cases).resolve())
    Path(args.output).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
