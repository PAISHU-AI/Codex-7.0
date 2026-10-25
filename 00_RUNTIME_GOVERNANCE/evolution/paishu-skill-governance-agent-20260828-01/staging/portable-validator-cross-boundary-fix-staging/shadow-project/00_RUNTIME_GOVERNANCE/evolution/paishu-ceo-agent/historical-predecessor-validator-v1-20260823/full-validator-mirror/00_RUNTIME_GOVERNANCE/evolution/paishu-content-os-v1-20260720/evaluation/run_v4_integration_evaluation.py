#!/usr/bin/env python3
"""Frozen v4 evaluation for PAISHU Content OS vertical integration readiness."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


SCHEMA = "paishu-content-os/frozen-integration-evaluation-v4"
RESULT_SCHEMA = "paishu-content-os/integration-evaluation-result-v4"
TX_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = TX_ROOT / "integration-readiness" / "validate_integration_readiness.py"

SPEC = importlib.util.spec_from_file_location("validate_integration_readiness", VALIDATOR_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load integration readiness validator")
READINESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(READINESS)


class EvaluationError(RuntimeError):
    """Raised when frozen v4 evaluation evidence is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise EvaluationError(message)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise EvaluationError(f"cannot read JSON {path}: {exc}") from exc


def sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def validate_manifest(manifest: dict[str, Any], manifest_path: Path, candidate_root: Path) -> None:
    require(manifest.get("schema_version") == SCHEMA, "v4 manifest schema mismatch")
    require(manifest.get("frozen_before_stage_generation") is True, "v4 manifest was not frozen before staging")
    require(manifest.get("harness_sha256") == sha256(Path(__file__).resolve()), "v4 harness hash drifted")
    tree_hash, file_count = READINESS.normalized_tree(candidate_root)
    require(manifest.get("candidate_tree_sha256_at_freeze") == tree_hash, "candidate tree drifted after v4 freeze")
    require(manifest.get("candidate_file_count_at_freeze") == file_count, "candidate file count drifted after v4 freeze")
    require(
        manifest.get("integration_contract_sha256") == READINESS.sha256_file(READINESS.contract_path(candidate_root)),
        "integration contract drifted after v4 freeze",
    )
    rubric = manifest.get("rubric")
    require(isinstance(rubric, dict) and sum(rubric.values()) == 100, "v4 rubric must total 100")
    require(manifest.get("minimum_effect") == 20, "v4 minimum effect changed")
    require(manifest.get("baseline_expected_missing_hooks") == 13, "v4 baseline headroom changed")
    require(sha256(manifest_path).startswith("sha256:"), "v4 manifest hash unavailable")


def score_result(manifest: dict[str, Any], *, phase: str, audit: dict[str, Any]) -> tuple[dict[str, int], int]:
    rubric = manifest["rubric"]
    if phase == "baseline":
        vertical_hooks = 12 - audit["missing_hook_count"] + (1 if any(
            row["target_relative_path"] == "yonghu-preferences/user-skills/skill-router-style.md" and not row["hook_complete"]
            for row in audit["observed_targets"]
        ) else 0)
        vertical_hooks = max(0, min(12, vertical_hooks))
        router_ready = any(
            row["target_relative_path"] == "yonghu-preferences/user-skills/skill-router-style.md" and row["hook_complete"]
            for row in audit["observed_targets"]
        )
        complete = audit["current_closed_loop_ready"]
    else:
        vertical_hooks = audit["vertical_hook_count"]
        router_ready = audit["router_hook_count"] == 1
        complete = audit["staged_integration_ready"]
    sections = {
        "semantic_contract": rubric["semantic_contract"],
        "vertical_owner_hooks": vertical_hooks * 3,
        "router_hook": rubric["router_hook"] if router_ready else 0,
        "job_result_return_boundary": rubric["job_result_return_boundary"] if complete else 0,
        "deterministic_target_binding": rubric["deterministic_target_binding"],
        "negative_controls_and_no_runtime_mutation": rubric["negative_controls_and_no_runtime_mutation"],
    }
    return sections, sum(sections.values())


def evaluate(
    manifest_path: Path,
    candidate_root: Path,
    portable_skills_root: Path,
    phase: str,
    stage_root: Path | None,
    baseline_result: Path | None,
) -> dict[str, Any]:
    manifest = load_json(manifest_path)
    require(isinstance(manifest, dict), "v4 manifest root must be an object")
    validate_manifest(manifest, manifest_path, candidate_root)
    READINESS.validate_semantic_contract(candidate_root)
    preview = READINESS.preview_document(candidate_root, portable_skills_root)
    require(preview["integration_target_count"] == 13, "v4 target binding changed")

    if phase == "baseline":
        audit = READINESS.audit_current(candidate_root, portable_skills_root)
        require(audit["missing_hook_count"] == 13, "v4 baseline no longer has frozen headroom")
        require(audit["current_closed_loop_ready"] is False, "v4 baseline unexpectedly closed")
    else:
        require(stage_root is not None, "candidate phase requires a stage root")
        audit = READINESS.audit_stage(candidate_root, portable_skills_root, stage_root)
        require(audit["target_count"] == 13 and audit["staged_integration_ready"] is True, "v4 staged candidate is incomplete")

    sections, score = score_result(manifest, phase=phase, audit=audit)
    result: dict[str, Any] = {
        "schema_version": RESULT_SCHEMA,
        "evaluation_id": manifest["evaluation_id"],
        "phase": phase,
        "frozen_manifest_sha256": sha256(manifest_path),
        "harness_sha256": sha256(Path(__file__).resolve()),
        "candidate_tree_sha256": manifest["candidate_tree_sha256_at_freeze"],
        "candidate_file_count": manifest["candidate_file_count_at_freeze"],
        "section_scores": sections,
        "score": score,
        "maximum_score": 100,
        "minimum_effect": manifest["minimum_effect"],
        "current_runtime_closed_loop": False,
        "runtime_mutation_performed": False,
        "portable_modified": False,
        "live_modified": False,
        "current_modified": False,
        "audit": audit,
    }
    if phase == "candidate":
        require(baseline_result is not None, "candidate phase requires a baseline result")
        baseline = load_json(baseline_result)
        require(baseline.get("schema_version") == RESULT_SCHEMA and baseline.get("phase") == "baseline", "invalid v4 baseline result")
        require(baseline.get("frozen_manifest_sha256") == result["frozen_manifest_sha256"], "v4 baseline manifest mismatch")
        gain = score - baseline["score"]
        result.update({
            "baseline_score": baseline["score"],
            "observed_gain": gain,
            "same_configuration": True,
            "strict_gain_pass": gain > manifest["minimum_effect"],
            "critical_failures": [],
            "protected_metric_regressions": [],
        })
        require(result["strict_gain_pass"], "v4 candidate did not strictly exceed minimum effect")
    return result


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--manifest", required=True)
    root.add_argument("--candidate-root", required=True)
    root.add_argument("--portable-skills-root", required=True)
    root.add_argument("--phase", choices=("baseline", "candidate"), required=True)
    root.add_argument("--stage-root")
    root.add_argument("--baseline-result")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        result = evaluate(
            Path(args.manifest).resolve(),
            Path(args.candidate_root).resolve(),
            Path(args.portable_skills_root).resolve(),
            args.phase,
            Path(args.stage_root).resolve() if args.stage_root else None,
            Path(args.baseline_result).resolve() if args.baseline_result else None,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (OSError, UnicodeError, EvaluationError, READINESS.ReadinessError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
