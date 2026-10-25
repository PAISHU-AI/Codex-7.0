#!/usr/bin/env python3
"""Freeze the no-write v2 successor plan from current Portable and Live evidence."""

from __future__ import annotations

import hashlib
import json
import stat
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
LIVE = Path("/Users/hinchamtsang/.codex/skills")
HANDLER = ROOT / "handler/live_sync_handler.py"
AUTH_SCHEMA = ROOT / "handler/authorization.schema.json"
QUICK = Path("/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py")
TARGETS = (
    "paishu-srt-whiteboard-animation",
    "37-skill-distillation-pro",
    "yonghu-preferences/user-skills/installed-professional-skills-index.md",
)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def tree_hash(root: Path) -> str:
    rows = []
    for path in root.rglob("*"):
        if path.is_symlink():
            raise RuntimeError(f"symlink rejected: {path}")
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            rel = path.relative_to(root).as_posix()
            rows.append((rel, f"{sha(path)}  ./{rel}\n"))
    return "sha256:" + sha_bytes("".join(line for _, line in sorted(rows)).encode())


def inventory(root: Path) -> list[dict[str, object]]:
    rows = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise RuntimeError(f"symlink rejected: {path}")
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            rows.append({"path": path.relative_to(root).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size, "mode": f"0o{stat.S_IMODE(path.stat().st_mode):03o}"})
    return rows


def assert_same_file(left: Path, right: Path) -> None:
    if sha(left) != sha(right) or stat.S_IMODE(left.stat().st_mode) != stat.S_IMODE(right.stat().st_mode):
        raise RuntimeError(f"frozen/current file mismatch: {left} {right}")


def main() -> None:
    plan_path = ROOT / "live-sync-plan-v2.json"
    metadata_path = ROOT / "handler/handler-metadata.json"
    if plan_path.exists() or metadata_path.exists():
        raise RuntimeError("successor plan already frozen")
    candidates = ROOT / "candidates"
    preimages = ROOT / "preimages"
    if (LIVE / TARGETS[0]).exists() or (LIVE / TARGETS[0]).is_symlink():
        raise RuntimeError("whiteboard Live target is no longer absent")
    if tree_hash(candidates / TARGETS[0]) != tree_hash(PORTABLE / TARGETS[0]):
        raise RuntimeError("whiteboard candidate no longer matches Portable")
    if tree_hash(candidates / TARGETS[1]) != tree_hash(PORTABLE / TARGETS[1]):
        raise RuntimeError("distillation candidate no longer matches Portable")
    assert_same_file(candidates / TARGETS[2], PORTABLE / TARGETS[2])
    if tree_hash(preimages / TARGETS[1]) != tree_hash(LIVE / TARGETS[1]):
        raise RuntimeError("frozen Distillation preimage no longer matches Live")
    assert_same_file(preimages / TARGETS[2], LIVE / TARGETS[2])

    pre_records = [
        {"kind": "absent", "target": TARGETS[0], "absolute_target": str(LIVE / TARGETS[0]), "preimage": None},
        {"kind": "tree", "target": TARGETS[1], "absolute_target": str(LIVE / TARGETS[1]), "preimage": f"preimages/{TARGETS[1]}", "tree_sha256": tree_hash(preimages / TARGETS[1]), "files": inventory(preimages / TARGETS[1])},
        {"kind": "file", "target": TARGETS[2], "absolute_target": str(LIVE / TARGETS[2]), "preimage": f"preimages/{TARGETS[2]}", "sha256": sha(preimages / TARGETS[2]), "bytes": (preimages / TARGETS[2]).stat().st_size, "mode": "0o644"},
    ]
    pre_manifest = {"schema": "paishu-live-sync-preimages/v1", "live_root": str(LIVE), "mutation_authority": False, "record_count": 3, "records": pre_records}
    pre_manifest_path = preimages / "preimages-manifest.json"
    pre_manifest_path.write_text(json.dumps(pre_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    evidence = {"schema": "paishu-live-sync-portable-source-evidence/v2", "mutation_authority": False, "portable": {"whiteboard_tree_sha256": tree_hash(PORTABLE / TARGETS[0]), "distillation_tree_sha256": tree_hash(PORTABLE / TARGETS[1]), "index_sha256": sha(PORTABLE / TARGETS[2])}}
    evidence_path = ROOT / "PORTABLE-POSTSTATE-EVIDENCE.json"
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    bindings = [
        {"kind": "skill-tree", "name": "paishu-srt-whiteboard-animation", "source": f"candidates/{TARGETS[0]}", "target": TARGETS[0], "absolute_target": str(LIVE / TARGETS[0]), "operation": "create-exact-tree", "precondition": "absent", "pre_tree_sha256": None, "post_tree_sha256": tree_hash(candidates / TARGETS[0]), "post_inventory": inventory(candidates / TARGETS[0]), "preimage": None, "mutation_authority": False},
        {"kind": "skill-tree", "name": "skill-distillation-pro", "source": f"candidates/{TARGETS[1]}", "target": TARGETS[1], "absolute_target": str(LIVE / TARGETS[1]), "operation": "replace-exact-tree", "pre_tree_sha256": tree_hash(LIVE / TARGETS[1]), "post_tree_sha256": tree_hash(candidates / TARGETS[1]), "pre_inventory": inventory(LIVE / TARGETS[1]), "post_inventory": inventory(candidates / TARGETS[1]), "preimage": f"preimages/{TARGETS[1]}", "preimage_tree_sha256": tree_hash(preimages / TARGETS[1]), "mutation_authority": False},
        {"kind": "derived-file", "name": "installed-professional-skills-index", "source": f"candidates/{TARGETS[2]}", "target": TARGETS[2], "absolute_target": str(LIVE / TARGETS[2]), "operation": "atomic-replace", "pre_sha256": sha(LIVE / TARGETS[2]), "post_sha256": sha(candidates / TARGETS[2]), "preimage": f"preimages/{TARGETS[2]}", "preimage_sha256": sha(preimages / TARGETS[2]), "bytes": (candidates / TARGETS[2]).stat().st_size, "mode": "0o644", "mutation_authority": False},
    ]
    workspace = str(PROJECT)
    validation_paths = [ROOT / "validate_live_plan.py", ROOT / "validate_live_poststate.py", ROOT / "validate_residual_audit.py", HANDLER, PROJECT / "scripts/audit_portable_runtime.py", QUICK, PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/whiteboard/tests/test_candidate.py", PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/tests/test_candidate_contract.py"]
    validation_assets = [{"path": str(path), "path_scope": "absolute", "sha256": sha(path)} for path in validation_paths]
    plan = {
        "schema": "paishu-live-skill-sync-plan/v2",
        "plan_id": "external-skill-intake-20260826-live-sync-a2-successor-v2",
        "predecessor": {"plan_sha256": "80697e0a64150f5f5868746c2ac493b22ca31c8a8d7b1648248d4033b9c32bf2", "attempt_receipt": "PREDECESSOR-APPLY-ATTEMPT.json", "attempt_receipt_sha256": sha(ROOT / "PREDECESSOR-APPLY-ATTEMPT.json"), "authorization_transferable": False},
        "status": "WAITING_INDEPENDENT_REVIEW_AND_NEW_A2_AUTHORIZATION",
        "created_at": "2026-08-27T03:00:00+08:00",
        "mutation_authority": False,
        "authorized_now": False,
        "platform_permission_confirmed": False,
        "apply_performed": False,
        "workspace_root": workspace,
        "live_root": str(LIVE),
        "scope": {"included": [str(LIVE / target) for target in TARGETS], "excluded": ["all other Live paths", "project manifests", "Current", "provider", "cleanup", "Berkshire"]},
        "source_evidence": {"portable_poststate": {"path": "PORTABLE-POSTSTATE-EVIDENCE.json", "sha256": sha(evidence_path)}, "predecessor_attempt": {"path": "PREDECESSOR-APPLY-ATTEMPT.json", "sha256": sha(ROOT / "PREDECESSOR-APPLY-ATTEMPT.json")}},
        "handler": {"path": "handler/live_sync_handler.py", "sha256": sha(HANDLER), "authorization_schema": "handler/authorization.schema.json", "authorization_schema_sha256": sha(AUTH_SCHEMA), "mutation_authority": False},
        "preimages": {"manifest": "preimages/preimages-manifest.json", "manifest_sha256": sha(pre_manifest_path), "record_count": 3, "mutation_authority": False},
        "logical_target_count": 3,
        "target_set_sha256": sha_bytes(canonical(bindings)),
        "targets": bindings,
        "validation_assets": validation_assets,
        "authorization_boundary": {"user_a2_required": True, "platform_permission_required": True, "independent_gates": True, "authorization_artifact_created": False, "predecessor_authorization_transferable": False},
        "check_argv": [
            ["python3", "-B", str(ROOT / "validate_live_plan.py"), "--check", "--plan", str(plan_path), "--workspace-root", workspace],
            ["python3", "-B", str(HANDLER), "--check", "--plan", str(plan_path), "--live-root", str(LIVE)],
            ["/opt/anaconda3/bin/python3", str(QUICK), str(candidates / TARGETS[0])],
            ["/opt/anaconda3/bin/python3", str(QUICK), str(candidates / TARGETS[1])],
        ],
        "postgate_argv_precleanup": [
            {"argv": ["python3", "-B", str(ROOT / "validate_live_poststate.py"), "--check", "--plan", str(plan_path), "--workspace-root", workspace], "timeout_seconds": 120},
            {"argv": ["/opt/anaconda3/bin/python3", str(QUICK), str(LIVE / TARGETS[0])], "timeout_seconds": 120},
            {"argv": ["/opt/anaconda3/bin/python3", str(QUICK), str(LIVE / TARGETS[1])], "timeout_seconds": 120},
            {"argv": ["python3", "-B", "-m", "unittest", "discover", "-s", str(PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/whiteboard/tests"), "-p", "test_*.py", "-v"], "timeout_seconds": 120},
            {"argv": ["python3", "-B", "-m", "unittest", "discover", "-s", str(PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/tests"), "-p", "test_*.py", "-v"], "timeout_seconds": 120},
        ],
        "postgate_argv_after_cleanup": [
            {"argv": ["python3", "-B", str(ROOT / "validate_residual_audit.py"), "--check", "--workspace-root", workspace], "timeout_seconds": 300}
        ],
        "fresh_session_discovery": {"status": "separate_after_live_apply", "required": True, "included_in_this_plan": False},
        "stop_conditions": ["any plan/handler/source/preimage/target/validation-asset drift", "non-allowlisted Live target", "symlink or mode mismatch", "user A2 missing", "platform permission missing", "postgate failure or timeout", "Current/provider/cleanup target detected"],
        "rollback": "Restore frozen Live Distillation tree and index bytes; remove only the newly created Whiteboard tree; after-cleanup failure reconstructs rollback material from frozen preimages; never touch any other Live path or Current.",
    }
    plan["plan_sha256"] = sha_bytes(canonical(plan))
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    metadata = {"schema": "paishu-live-skill-sync-handler/v2", "status": "check_only_delivered", "default_mode": "check", "handler_sha256": sha(HANDLER), "tests_sha256": sha(ROOT / "handler/tests/test_live_sync_handler.py"), "authorization_schema_sha256": sha(AUTH_SCHEMA), "last_checked_plan_file_sha256": sha(plan_path), "last_checked_plan_sha256": plan["plan_sha256"], "last_checked_target_set_sha256": plan["target_set_sha256"], "last_checked_preimages_manifest_sha256": plan["preimages"]["manifest_sha256"], "last_check_status": "pending", "authorization_artifact_created": False, "apply_performed": False, "live_target_count": 3, "current_target_count": 0, "mutation_authority": False}
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"plan_file_sha256": sha(plan_path), "plan_sha256": plan["plan_sha256"], "target_set_sha256": plan["target_set_sha256"], "handler_sha256": plan["handler"]["sha256"], "preimages_manifest_sha256": plan["preimages"]["manifest_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
