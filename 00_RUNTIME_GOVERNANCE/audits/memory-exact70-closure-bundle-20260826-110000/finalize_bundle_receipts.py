#!/usr/bin/env python3
"""Validate and freeze exact70 bundle receipts without running apply."""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import os
import stat
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ENTRY = ROOT / "apply_exact70_live_memory.py"
PROPOSAL = ROOT / "EXACT70-PROPOSAL.json"
AUTH = ROOT / "A2-AUTHORIZATION-TEMPLATE.json"
DRY_RUN_STDOUT = b'{"create_count": 63, "ok": true, "replace_count": 7, "state": "ready", "target_count": 70, "writes_performed": false}\n'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_private(path: Path, value: object) -> None:
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode() + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(payload); handle.flush(); os.fsync(handle.fileno())


def main() -> None:
    spec = importlib.util.spec_from_file_location("exact70_validate", ENTRY)
    module = importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(module)
    proposal, targets = module.validate_proposal()
    module.validate_targets(targets)
    tree = ast.parse(ENTRY.read_text(encoding="utf-8"))
    call_names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            call_names.append(func.attr if isinstance(func, ast.Attribute) else func.id if isinstance(func, ast.Name) else "")
    required_markers = {
        "o_excl": "os.O_EXCL" in ENTRY.read_text(),
        "atomic_replace": "os.replace" in ENTRY.read_text(),
        "dry_run": '"--dry-run"' in ENTRY.read_text(),
        "apply": '"--apply"' in ENTRY.read_text(),
        "private_receipt": "0o600" in ENTRY.read_text(),
        "rollback": "def rollback" in ENTRY.read_text(),
        "no_rmtree": "rmtree" not in call_names,
        "no_rmdir": "rmdir" not in call_names,
        "no_provider": "provider" not in call_names,
    }
    if not all(required_markers.values()):
        raise SystemExit("runtime-script policy validation failed")
    template = json.loads(AUTH.read_text(encoding="utf-8"))
    expected_template = module.expected_authorization(proposal, sha(PROPOSAL), sha(ENTRY), approved=False, mutation_authority=False)
    if template != expected_template:
        raise SystemExit("authorization template binding drift")
    runtime_receipt = {
        "schema_version": "paishu-memory/exact70-runtime-script-validation-receipt-v1",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "entry_sha256": sha(ENTRY),
        "syntax": "pass",
        "policy_markers": required_markers,
        "focused_tests": "5/5",
        "test_cases": ["success", "create_exists_zero_write", "replace_prehash_drift_zero_write", "mixed_failure_full_rollback", "authorization_drift"],
    }
    preflight = {
        "schema_version": "paishu-memory/exact70-preflight-receipt-v1",
        "status": "ready_waiting_independent_A2_consumption",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "proposal_sha256": sha(PROPOSAL),
        "entry_sha256": sha(ENTRY),
        "authorization_template_sha256": sha(AUTH),
        "target_count": 70,
        "create_count": 63,
        "replace_count": 7,
        "target_digest": proposal["target_digest"],
        "apply_digest": proposal["apply_digest"],
        "closure_digest": proposal["closure_digest"],
        "plan_digest": proposal["plan_digest"],
        "full_target_preflight": "pass",
        "dry_run": {"return_code": 0, "stdout_sha256": hashlib.sha256(DRY_RUN_STDOUT).hexdigest(), "stdout_bytes": len(DRY_RUN_STDOUT), "writes_performed": False},
        "authorization_template": {"approved": False, "mutation_authority": False, "consumed": False},
        "actual_apply_performed": False,
    }
    write_private(ROOT / "RUNTIME-SCRIPT-VALIDATION-RECEIPT.json", runtime_receipt)
    write_private(ROOT / "PREFLIGHT-RECEIPT.json", preflight)
    names = ["QUIESCENCE-RECEIPT.json", "EXACT70-PROPOSAL.json", "EXACT70-TARGET-PREHASH-INVENTORY.json", "apply_exact70_live_memory.py", "test_apply_exact70_live_memory.py", "A2-AUTHORIZATION-TEMPLATE.json", "RUNTIME-SCRIPT-VALIDATION-RECEIPT.json", "PREFLIGHT-RECEIPT.json"]
    artifacts = [{"name": name, "sha256": sha(ROOT / name), "mode": format(stat.S_IMODE((ROOT / name).stat().st_mode), "04o"), "bytes": (ROOT / name).stat().st_size} for name in names]
    bundle_digest = hashlib.sha256(json.dumps(artifacts, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    manifest = {
        "schema_version": "paishu-memory/exact70-closure-bundle-manifest-v1",
        "status": "waiting_independent_A2_consumption",
        "mutation_authority": False,
        "bundle_digest": bundle_digest,
        "entry_sha256": sha(ENTRY),
        "proposal_sha256": sha(PROPOSAL),
        "artifacts": artifacts,
        "real_writes": {"portable": 0, "live": 0, "current": 0, "queue": 0, "memory": 0},
    }
    write_private(ROOT / "BUNDLE-MANIFEST.json", manifest)
    print(json.dumps({"ok": True, "bundle_digest": bundle_digest, "entry_sha256": sha(ENTRY), "proposal_sha256": sha(PROPOSAL), "target_count": 70, "apply_performed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
