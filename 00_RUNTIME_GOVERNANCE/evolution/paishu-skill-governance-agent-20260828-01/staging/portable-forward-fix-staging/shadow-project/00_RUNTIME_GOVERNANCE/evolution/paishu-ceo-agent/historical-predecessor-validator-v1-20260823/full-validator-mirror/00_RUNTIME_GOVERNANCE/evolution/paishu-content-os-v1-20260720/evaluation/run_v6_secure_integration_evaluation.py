#!/usr/bin/env python3
"""Preflight code hashes before executing PAISHU Content OS evaluation code."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


SCHEMA = "paishu-content-os/frozen-secure-integration-evaluation-v6"
RESULT_SCHEMA = "paishu-content-os/secure-integration-evaluation-result-v6"
TX_ROOT = Path(__file__).resolve().parents[1]
EVALUATION_ROOT = TX_ROOT / "evaluation"
V5_HARNESS_PATH = EVALUATION_ROOT / "run_v5_integration_evaluation.py"
V5_MANIFEST_PATH = EVALUATION_ROOT / "frozen-integration-evaluation-v5.json"
READINESS_PATH = TX_ROOT / "integration-readiness" / "validate_integration_readiness.py"
RENDERER_PATH = TX_ROOT / "integration-readiness" / "render_integration_stage.py"
STAGE_ROOT = TX_ROOT / "integration-readiness" / "staged-targets-v2"
STAGE_MANIFEST_PATH = STAGE_ROOT / "stage-manifest.json"
PREVIEW_PATH = TX_ROOT / "plans" / "A3-integration-readiness-preview-v1.json"


class SecureEvaluationError(RuntimeError):
    """Raised before evaluated local code runs when a bound artifact drifts."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SecureEvaluationError(message)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise SecureEvaluationError(f"cannot read JSON {path}: {exc}") from exc


def sha256_file(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def preflight(manifest_path: Path) -> dict[str, Any]:
    manifest = load_json(manifest_path)
    require(isinstance(manifest, dict), "v6 manifest root must be an object")
    require(manifest.get("schema_version") == SCHEMA, "v6 manifest schema mismatch")
    require(manifest.get("frozen_before_v6_evaluation") is True, "v6 manifest was not frozen before evaluation")
    require(manifest.get("stage_frozen_before_v6_evaluation") is True, "v6 stage was not frozen before evaluation")
    bindings = manifest.get("preimport_bindings")
    require(isinstance(bindings, dict), "v6 pre-import bindings are missing")
    expected = {
        "v6_harness_sha256": sha256_file(Path(__file__).resolve()),
        "v5_harness_sha256": sha256_file(V5_HARNESS_PATH),
        "v5_manifest_sha256": sha256_file(V5_MANIFEST_PATH),
        "readiness_validator_sha256": sha256_file(READINESS_PATH),
        "stage_renderer_sha256": sha256_file(RENDERER_PATH),
        "stage_manifest_sha256": sha256_file(STAGE_MANIFEST_PATH),
        "integration_preview_sha256": sha256_file(PREVIEW_PATH),
    }
    for field, observed in expected.items():
        require(bindings.get(field) == observed, f"v6 pre-import binding drifted: {field}")
    require(manifest.get("minimum_effect") == 20, "v6 minimum effect changed")
    require(manifest.get("historical_v5_status") == "non-qualifying-preimport-hash-check-gap", "v5 status changed")
    return manifest


def load_checked_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    require(spec is not None and spec.loader is not None, f"cannot load checked module: {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_new_json(path: Path, payload: dict[str, Any]) -> None:
    resolved_root = EVALUATION_ROOT.resolve()
    require(not path.exists() and not path.is_symlink(), "v6 output already exists or is linked")
    require(path.parent.resolve() == resolved_root, "v6 output must be a direct evaluation artifact")
    data = (json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    except Exception:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise


def evaluate(manifest_path: Path, candidate_root: Path, portable_skills_root: Path) -> dict[str, Any]:
    manifest = preflight(manifest_path)

    # No local evaluated module is loaded until every executable dependency is byte-checked.
    v5 = load_checked_module("paishu_content_os_v5", V5_HARNESS_PATH)
    readiness = v5.READINESS
    v5_manifest = load_json(V5_MANIFEST_PATH)
    v5.validate_manifest(v5_manifest, candidate_root)

    tree_hash, file_count = readiness.normalized_tree(candidate_root)
    candidate_binding = manifest.get("candidate_binding", {})
    require(candidate_binding.get("tree_sha256") == tree_hash, "v6 candidate tree drifted")
    require(candidate_binding.get("file_count") == file_count, "v6 candidate file count drifted")
    require(
        candidate_binding.get("integration_contract_sha256")
        == readiness.sha256_file(readiness.contract_path(candidate_root)),
        "v6 integration contract drifted",
    )

    baseline = v5.evaluate(
        V5_MANIFEST_PATH,
        candidate_root,
        portable_skills_root,
        "baseline",
        None,
        None,
    )
    with tempfile.TemporaryDirectory(prefix="paishu-content-os-v6-") as temp_root:
        baseline_path = Path(temp_root) / "baseline-v5.json"
        baseline_path.write_text(json.dumps(baseline, ensure_ascii=False), encoding="utf-8")
        candidate = v5.evaluate(
            V5_MANIFEST_PATH,
            candidate_root,
            portable_skills_root,
            "candidate",
            STAGE_ROOT,
            baseline_path,
        )

    require(candidate["same_configuration"] is True, "v6 comparison is not same-configuration")
    require(candidate["observed_gain"] > manifest["minimum_effect"], "v6 gain does not exceed the frozen minimum")
    require(candidate["critical_failures"] == [], "v6 candidate has critical failures")
    require(candidate["protected_metric_regressions"] == [], "v6 candidate has protected regressions")
    return {
        "schema_version": RESULT_SCHEMA,
        "evaluation_id": manifest["evaluation_id"],
        "v6_manifest_sha256": sha256_file(manifest_path),
        "preimport_bindings": manifest["preimport_bindings"],
        "candidate_binding": candidate_binding,
        "baseline": {
            "surface": "current canonical Portable",
            "score": baseline["score"],
            "maximum_score": baseline["maximum_score"],
            "missing_hook_count": baseline["audit"]["missing_hook_count"],
            "current_runtime_closed_loop": baseline["audit"]["current_closed_loop_ready"],
        },
        "candidate": {
            "surface": "integration-readiness/staged-targets-v2",
            "score": candidate["score"],
            "maximum_score": candidate["maximum_score"],
            "target_count": candidate["audit"]["target_count"],
            "vertical_hook_count": candidate["audit"]["vertical_hook_count"],
            "router_hook_count": candidate["audit"]["router_hook_count"],
            "staged_integration_ready": candidate["audit"]["staged_integration_ready"],
        },
        "minimum_effect": manifest["minimum_effect"],
        "observed_gain": candidate["observed_gain"],
        "same_configuration": candidate["same_configuration"],
        "strict_gain_pass": candidate["strict_gain_pass"],
        "critical_failures": candidate["critical_failures"],
        "protected_metric_regressions": candidate["protected_metric_regressions"],
        "current_runtime_closed_loop": False,
        "a2_staged_integration_ready": True,
        "promotion_qualified": False,
        "historical_v4_status": "non-qualifying-unbound-validator-and-renderer",
        "historical_v5_status": manifest["historical_v5_status"],
        "promotion_blockers": manifest["promotion_blockers"],
        "portable_modified": False,
        "live_modified": False,
        "current_modified": False,
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--manifest", required=True)
    root.add_argument("--candidate-root", required=True)
    root.add_argument("--portable-skills-root", required=True)
    root.add_argument("--output", required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        result = evaluate(
            Path(args.manifest).resolve(),
            Path(args.candidate_root).resolve(),
            Path(args.portable_skills_root).resolve(),
        )
        write_new_json(Path(args.output).resolve(), result)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (OSError, UnicodeError, RuntimeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
