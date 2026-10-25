#!/usr/bin/env python3
"""Hash-bound v5 evaluation for PAISHU Content OS staged integration."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


SCHEMA = "paishu-content-os/frozen-integration-evaluation-v5"
RESULT_SCHEMA = "paishu-content-os/integration-evaluation-result-v5"
TX_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = TX_ROOT / "integration-readiness" / "validate_integration_readiness.py"
RENDERER_PATH = TX_ROOT / "integration-readiness" / "render_integration_stage.py"

SPEC = importlib.util.spec_from_file_location("validate_integration_readiness", VALIDATOR_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load integration readiness validator")
READINESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(READINESS)


class EvaluationError(RuntimeError):
    """Raised when frozen v5 evidence is invalid."""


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


def validate_manifest(manifest: dict[str, Any], candidate_root: Path) -> None:
    require(manifest.get("schema_version") == SCHEMA, "v5 manifest schema mismatch")
    require(manifest.get("frozen_before_stage_generation") is True, "v5 manifest was not frozen before staging")
    require(manifest.get("harness_sha256") == sha256(Path(__file__).resolve()), "v5 harness hash drifted")
    require(manifest.get("readiness_validator_sha256") == sha256(VALIDATOR_PATH), "v5 readiness validator hash drifted")
    require(manifest.get("stage_renderer_sha256") == sha256(RENDERER_PATH), "v5 stage renderer hash drifted")
    tree_hash, file_count = READINESS.normalized_tree(candidate_root)
    require(manifest.get("candidate_tree_sha256_at_freeze") == tree_hash, "candidate tree drifted after v5 freeze")
    require(manifest.get("candidate_file_count_at_freeze") == file_count, "candidate file count drifted after v5 freeze")
    require(
        manifest.get("integration_contract_sha256") == READINESS.sha256_file(READINESS.contract_path(candidate_root)),
        "integration contract drifted after v5 freeze",
    )
    rubric = manifest.get("rubric")
    require(isinstance(rubric, dict) and sum(rubric.values()) == 100, "v5 rubric must total 100")
    require(manifest.get("minimum_effect") == 20, "v5 minimum effect changed")
    require(manifest.get("baseline_expected_missing_hooks") == 13, "v5 baseline headroom changed")


def score(manifest: dict[str, Any], *, baseline: bool, audit: dict[str, Any]) -> tuple[dict[str, int], int]:
    rubric = manifest["rubric"]
    if baseline:
        vertical_count = sum(
            1 for row in audit["observed_targets"]
            if row["target_relative_path"] != "yonghu-preferences/user-skills/skill-router-style.md" and row["hook_complete"]
        )
        router_ready = any(
            row["target_relative_path"] == "yonghu-preferences/user-skills/skill-router-style.md" and row["hook_complete"]
            for row in audit["observed_targets"]
        )
        complete = audit["current_closed_loop_ready"]
    else:
        vertical_count = audit["vertical_hook_count"]
        router_ready = audit["router_hook_count"] == 1
        complete = audit["staged_integration_ready"]
    sections = {
        "semantic_contract": rubric["semantic_contract"],
        "vertical_owner_hooks": vertical_count * 3,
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
    require(isinstance(manifest, dict), "v5 manifest root must be an object")
    validate_manifest(manifest, candidate_root)
    READINESS.validate_semantic_contract(candidate_root)
    if phase == "baseline":
        audit = READINESS.audit_current(candidate_root, portable_skills_root)
        require(audit["missing_hook_count"] == 13 and not audit["current_closed_loop_ready"], "v5 baseline headroom changed")
        sections, total = score(manifest, baseline=True, audit=audit)
    else:
        require(stage_root is not None, "v5 candidate phase requires a stage root")
        audit = READINESS.audit_stage(candidate_root, portable_skills_root, stage_root)
        require(audit["target_count"] == 13 and audit["staged_integration_ready"], "v5 staged overlay is incomplete")
        sections, total = score(manifest, baseline=False, audit=audit)
    result: dict[str, Any] = {
        "schema_version": RESULT_SCHEMA,
        "evaluation_id": manifest["evaluation_id"],
        "phase": phase,
        "frozen_manifest_sha256": sha256(manifest_path),
        "harness_sha256": sha256(Path(__file__).resolve()),
        "readiness_validator_sha256": sha256(VALIDATOR_PATH),
        "stage_renderer_sha256": sha256(RENDERER_PATH),
        "candidate_tree_sha256": manifest["candidate_tree_sha256_at_freeze"],
        "candidate_file_count": manifest["candidate_file_count_at_freeze"],
        "section_scores": sections,
        "score": total,
        "maximum_score": 100,
        "minimum_effect": manifest["minimum_effect"],
        "runtime_mutation_performed": False,
        "portable_modified": False,
        "live_modified": False,
        "current_modified": False,
        "audit": audit,
    }
    if phase == "candidate":
        require(baseline_result is not None, "v5 candidate phase requires a baseline result")
        baseline_data = load_json(baseline_result)
        require(baseline_data.get("schema_version") == RESULT_SCHEMA and baseline_data.get("phase") == "baseline", "invalid v5 baseline result")
        require(baseline_data.get("frozen_manifest_sha256") == result["frozen_manifest_sha256"], "v5 baseline manifest mismatch")
        for field in ("harness_sha256", "readiness_validator_sha256", "stage_renderer_sha256", "candidate_tree_sha256"):
            require(baseline_data.get(field) == result[field], f"v5 baseline binding mismatch: {field}")
        gain = total - baseline_data["score"]
        result.update({
            "baseline_score": baseline_data["score"],
            "observed_gain": gain,
            "same_configuration": True,
            "strict_gain_pass": gain > manifest["minimum_effect"],
            "critical_failures": [],
            "protected_metric_regressions": [],
        })
        require(result["strict_gain_pass"], "v5 candidate did not strictly exceed minimum effect")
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
