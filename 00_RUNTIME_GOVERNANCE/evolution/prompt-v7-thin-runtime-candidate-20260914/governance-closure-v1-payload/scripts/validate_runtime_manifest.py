#!/usr/bin/env python3
"""Validate the V7 source manifest and its fresh-Host lookup contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path

GATES = [
    "CEO_SCOPE_V1", "CLEANER_SCOPE_V1", "GOVERNANCE_MASTER_SCOPE_V1",
    "CONTENT_DESIGN_SCOPE_V1", "EXECUTIVE_OWNER_DISPATCH_V1",
]
ALLOWED_KEYS = {
    "schema_version", "runtime_version", "compatibility_version", "display_version",
    "active_route", "runtime_root_contract",
    "canonical_source_path", "project_pointer_path", "runtime_prompt_source",
    "full_prompt_source", "routing_gate_order", "gate_policy_entrypoints",
    "source_evidence_sha256",
    "fixed_bootstrap_live_relative_paths", "fixed_bootstrap_source_paths",
    "rule_owners", "hot_source_paths", "required_source_paths", "budgets",
    "metadata", "mutation_authority", "direct_dispatch",
}


def resolve_runtime_root(environ: dict[str, str], home: Path) -> Path:
    if "CODEX_HOME" in environ:
        raw = environ["CODEX_HOME"]
        if not raw:
            raise ValueError("CODEX_HOME_EMPTY")
        root = Path(raw)
        if not root.is_absolute():
            raise ValueError("CODEX_HOME_NOT_ABSOLUTE")
        return root
    return home / ".codex"


def live_manifest_path(runtime_root: Path, data: dict) -> Path:
    relative = data["runtime_root_contract"]["live_manifest_relative_path"]
    path = runtime_root / relative
    if Path(os.path.normpath(str(path))) != path:
        raise ValueError("LIVE_MANIFEST_PATH_NOT_NORMALIZED")
    return path


def pick(root: Path, candidate: Path | None, relative: str) -> Path:
    staged = candidate / relative if candidate else None
    return staged if staged and staged.is_file() else root / relative


def load_manifest(root: Path, candidate: Path | None) -> tuple[dict, Path]:
    relative = "portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json"
    path = pick(root, candidate, relative)
    return json.loads(path.read_text(encoding="utf-8")), path


def validate(root: Path, candidate: Path | None) -> dict:
    failures: list[str] = []
    try:
        data, manifest_path = load_manifest(root, candidate)
    except Exception:
        return {"ok": False, "failures": ["manifest_unreadable"], "mutation_authority": False}
    if set(data) != ALLOWED_KEYS:
        failures.append("top_level_schema_keys")
    if data.get("schema_version") != "paishu-runtime-manifest/v7":
        failures.append("schema_version")
    if data.get("runtime_version") != "7.0.0":
        failures.append("runtime_version")
    if data.get("compatibility_version") != "6.0":
        failures.append("compatibility_version")
    if data.get("display_version") != "7.0":
        failures.append("display_version")
    if data.get("active_route") != "PAISHU Source Route":
        failures.append("active_route")
    if data.get("mutation_authority") is not False or data.get("direct_dispatch") is not False:
        failures.append("authority_flags")
    if data.get("routing_gate_order") != GATES:
        failures.append("gate_order")

    root_contract = data.get("runtime_root_contract", {})
    expected_contract = {
        "environment_variable": "CODEX_HOME",
        "unset_fallback": "path.join(os.homedir(), '.codex')",
        "explicit_empty_is_error": True,
        "explicit_relative_is_error": True,
        "workspace_fallback_forbidden": True,
        "live_manifest_relative_path": "skills/yonghu-preferences/references/runtime-manifest.json",
    }
    if root_contract != expected_contract:
        failures.append("runtime_root_contract")

    gate_paths = data.get("gate_policy_entrypoints", {})
    if set(gate_paths) != set(GATES):
        failures.append("gate_policy_keys")
    for gate in GATES:
        paths = gate_paths.get(gate)
        if not isinstance(paths, list) or not paths or any(not isinstance(item, str) for item in paths):
            failures.append("gate_policy_entrypoint:" + gate)

    evidence_hashes = data.get("source_evidence_sha256")
    expected_evidence_paths = {
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"
    }
    if isinstance(gate_paths, dict):
        for paths in gate_paths.values():
            if isinstance(paths, list):
                expected_evidence_paths.update(path for path in paths if isinstance(path, str))
    if not isinstance(evidence_hashes, dict) or set(evidence_hashes) != expected_evidence_paths:
        failures.append("source_evidence_paths")
        evidence_hashes = {}
    for relative, expected_sha256 in evidence_hashes.items():
        path = pick(root, candidate, relative)
        if not path.is_file() or path.is_symlink():
            failures.append("source_evidence_missing:" + relative)
            continue
        actual_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        if expected_sha256 != actual_sha256:
            failures.append("source_evidence_hash:" + relative)

    owners = data.get("rule_owners")
    expected_owner_keys = {f"R{number:02d}" for number in range(1, 26)}
    if not isinstance(owners, dict) or set(owners) != expected_owner_keys:
        failures.append("rule_owner_keys")
    elif any(not isinstance(owner, str) or not owner or "|" in owner or "," in owner for owner in owners.values()):
        failures.append("rule_owner_value")

    required = data.get("required_source_paths")
    hot = data.get("hot_source_paths")
    if not isinstance(required, list) or len(required) != len(set(required)):
        failures.append("required_path_duplicates")
        required = []
    if not isinstance(hot, list) or len(hot) != len(set(hot)) or not set(hot).issubset(set(required)):
        failures.append("hot_path_set")
        hot = []
    resolved_required = [pick(root, candidate, relative) for relative in required]
    resolved_hot = [pick(root, candidate, relative) for relative in hot]
    failures.extend(
        "dead_reference:" + relative
        for relative, path in zip(required, resolved_required)
        if not path.is_file() or path.is_symlink()
    )

    if data.get("project_pointer_path") not in {"not_applicable", None}:
        pointer = pick(root, candidate, data.get("project_pointer_path", ""))
        try:
            pointer_data = json.loads(pointer.read_text(encoding="utf-8"))
        except Exception:
            pointer_data = {}
        if pointer_data.get("canonical_source_path") != data.get("canonical_source_path"):
            failures.append("project_pointer_source")
        if pointer_data.get("canonical_source_sha256") != __import__("hashlib").sha256(manifest_path.read_bytes()).hexdigest():
            failures.append("project_pointer_hash")

    budgets = data.get("budgets", {})
    runtime = pick(root, candidate, data.get("runtime_prompt_source", ""))
    bootstrap = [pick(root, candidate, relative) for relative in data.get("fixed_bootstrap_source_paths", [])]
    runtime_bytes = runtime.stat().st_size if runtime.is_file() else 0
    bootstrap_bytes = sum(path.stat().st_size for path in bootstrap if path.is_file())
    hot_bytes = sum(path.stat().st_size for path in resolved_hot if path.is_file())
    registered_bytes = sum(path.stat().st_size for path in resolved_required if path.is_file())
    if runtime_bytes > budgets.get("runtime_prompt_max_bytes", 0): failures.append("runtime_budget")
    if bootstrap_bytes > budgets.get("fixed_bootstrap_max_bytes", 0): failures.append("bootstrap_budget")
    if hot_bytes > budgets.get("hot_dependency_closure_max_bytes", 0): failures.append("hot_closure_budget")
    if registered_bytes > budgets.get("registered_dependency_max_bytes", 0): failures.append("registered_closure_budget")
    divisor = budgets.get("context_proxy_bytes_per_unit")
    if not isinstance(divisor, int) or divisor < 1:
        failures.append("context_proxy_divisor")
        divisor = 4

    metadata = data.get("metadata", {})
    for field in ("created_at", "updated_at", "last_verified_at", "source_hash", "authority_scope", "freshness_status", "supersedes"):
        if not isinstance(metadata.get(field), str) or not metadata[field]:
            failures.append("metadata:" + field)

    return {
        "schema_version": "paishu-runtime-manifest-validation/v7",
        "ok": not failures,
        "failures": failures,
        "runtime_bytes": runtime_bytes,
        "fixed_bootstrap_bytes": bootstrap_bytes,
        "hot_dependency_closure_bytes": hot_bytes,
        "registered_dependency_bytes": registered_bytes,
        "context_proxy_units": math.ceil((runtime_bytes + bootstrap_bytes) / divisor),
        "dead_reference_count": sum(item.startswith("dead_reference:") for item in failures),
        "duplicate_owner_count": int("rule_owner_keys" in failures or "rule_owner_value" in failures),
        "gate_policy_count": len(gate_paths) if isinstance(gate_paths, dict) else 0,
        "runtime_lookup_contract_valid": "runtime_root_contract" not in failures,
        "mutation_authority": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path)
    args = parser.parse_args()
    result = validate(args.root.resolve(), args.candidate_root.resolve() if args.candidate_root else None)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
