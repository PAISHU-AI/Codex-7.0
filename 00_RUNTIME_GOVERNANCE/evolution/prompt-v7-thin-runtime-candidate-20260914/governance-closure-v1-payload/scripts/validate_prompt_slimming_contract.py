#!/usr/bin/env python3
"""Validate V6/V7 prompt budgets and the V7 manifest contract."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def pick(root: Path, candidate: Path | None, relative: str) -> Path:
    staged = candidate / relative if candidate else None
    return staged if staged and staged.is_file() else root / relative


def validate(root: Path, candidate: Path | None = None) -> dict:
    failures: list[str] = []
    contract_path = pick(root, candidate, "00_RUNTIME_GOVERNANCE/state/prompt-slimming-contract.json")
    version_path = pick(root, candidate, "00_RUNTIME_GOVERNANCE/state/runtime-version.json")
    try:
        contract = json.loads(contract_path.read_text(encoding="utf-8"))
        version = json.loads(version_path.read_text(encoding="utf-8"))
    except Exception:
        return {"ok": False, "failures": ["contract_unreadable"], "mutation_authority": False}
    if contract.get("schema") not in {"paishu-prompt-slimming-contract/v1", "paishu-prompt-slimming-contract/v2"}:
        failures.append("contract_schema")
    if contract.get("mutation_authority") is not False or contract.get("direct_dispatch") is not False:
        failures.append("authority_flags")
    evidence_contract = contract.get("prompt_evidence_contract", {})
    expected_evidence = {
        "authority": "canonical-runtime-manifest",
        "role_registry": "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md",
        "policy_hash_field": "source_evidence_sha256",
        "behavior_validator": "scripts/validate_runtime_routing_controls.py",
        "long_prompt_marker_checks_for_v7": False,
        "v6_compatibility_mode_retained": True,
    }
    if str(version.get("runtime_version", "")).startswith("7.") and evidence_contract != expected_evidence:
        failures.append("prompt_evidence_contract")
    active = version.get("active_prompt_files", {})
    root_prompt = "skill_system/codex-v5/"
    checks = []
    for key in ("runtime", "full"):
        path = pick(root, candidate, root_prompt + str(active.get(key, "")))
        limit = contract.get("max_bytes", {}).get(key)
        size = path.stat().st_size if path.is_file() else None
        passed = isinstance(size, int) and isinstance(limit, int) and size <= limit
        if not passed: failures.append(key + "_budget")
        checks.append({"name": key, "bytes": size, "limit": limit, "status": "PASS" if passed else "FAIL"})
    manifest_result = None
    if str(version.get("runtime_version", "")).startswith("7."):
        validator = pick(root, candidate, "scripts/validate_runtime_manifest.py")
        spec = importlib.util.spec_from_file_location("v7_manifest", validator)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        manifest_result = module.validate(root, candidate)
        if not manifest_result["ok"]: failures.append("runtime_manifest")
    return {
        "schema_version": "paishu-prompt-slimming-validation/v2",
        "ok": not failures,
        "failures": failures,
        "prompt_checks": checks,
        "runtime_manifest_validation": manifest_result,
        "mutation_authority": False,
        "direct_dispatch": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=PROJECT)
    parser.add_argument("--candidate-root", type=Path)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    result = validate(args.root.resolve(), args.candidate_root.resolve() if args.candidate_root else None)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
