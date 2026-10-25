#!/usr/bin/env python3
"""Build an exact three-target A2 Live sync plan without applying it."""

from __future__ import annotations

import hashlib
import json
import shutil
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
    ("paishu-srt-whiteboard-animation", "tree-create"),
    ("37-skill-distillation-pro", "tree-replace"),
    ("yonghu-preferences/user-skills/installed-professional-skills-index.md", "file-replace"),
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
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            rel = path.relative_to(root).as_posix()
            rows.append((rel, f"{sha(path)}  ./{rel}\n"))
    return "sha256:" + sha_bytes("".join(row for _, row in sorted(rows)).encode())


def inventory(root: Path) -> list[dict[str, object]]:
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts and p.suffix not in {".pyc", ".pyo"}):
        rows.append({"path": path.relative_to(root).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size, "mode": f"0o{stat.S_IMODE(path.stat().st_mode):03o}"})
    return rows


def copy_tree(source: Path, target: Path) -> None:
    if target.exists():
        raise RuntimeError(f"refusing overwrite: {target}")
    shutil.copytree(source, target, symlinks=False)
    if any(path.is_symlink() for path in target.rglob("*")):
        raise RuntimeError("symlink copied")


def copy_file(source: Path, target: Path) -> None:
    if target.exists():
        raise RuntimeError(f"refusing overwrite: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def main() -> None:
    candidates = ROOT / "candidates"
    preimages = ROOT / "preimages"
    if candidates.exists() or preimages.exists() or (ROOT / "live-sync-plan.json").exists():
        raise RuntimeError("Live plan staging already exists")
    copy_tree(PORTABLE / "paishu-srt-whiteboard-animation", candidates / "paishu-srt-whiteboard-animation")
    copy_tree(PORTABLE / "37-skill-distillation-pro", candidates / "37-skill-distillation-pro")
    copy_file(PORTABLE / TARGETS[2][0], candidates / TARGETS[2][0])
    copy_tree(LIVE / "37-skill-distillation-pro", preimages / "37-skill-distillation-pro")
    copy_file(LIVE / TARGETS[2][0], preimages / TARGETS[2][0])

    pre_records = [
        {"kind": "absent", "target": TARGETS[0][0], "absolute_target": str(LIVE / TARGETS[0][0]), "preimage": None},
        {"kind": "tree", "target": TARGETS[1][0], "absolute_target": str(LIVE / TARGETS[1][0]), "preimage": "preimages/37-skill-distillation-pro", "tree_sha256": tree_hash(preimages / "37-skill-distillation-pro"), "files": inventory(preimages / "37-skill-distillation-pro")},
        {"kind": "file", "target": TARGETS[2][0], "absolute_target": str(LIVE / TARGETS[2][0]), "preimage": f"preimages/{TARGETS[2][0]}", "sha256": sha(preimages / TARGETS[2][0]), "bytes": (preimages / TARGETS[2][0]).stat().st_size, "mode": "0o644"},
    ]
    pre_manifest = {"schema": "paishu-live-sync-preimages/v1", "live_root": str(LIVE), "mutation_authority": False, "record_count": 3, "records": pre_records}
    pre_manifest_path = preimages / "preimages-manifest.json"
    pre_manifest_path.write_text(json.dumps(pre_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    evidence = {"schema": "paishu-live-sync-portable-source-evidence/v1", "mutation_authority": False, "portable": {"whiteboard_tree_sha256": tree_hash(PORTABLE / TARGETS[0][0]), "distillation_tree_sha256": tree_hash(PORTABLE / TARGETS[1][0]), "index_sha256": sha(PORTABLE / TARGETS[2][0])}}
    evidence_path = ROOT / "PORTABLE-POSTSTATE-EVIDENCE.json"
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    bindings = [
        {"kind": "skill-tree", "name": "paishu-srt-whiteboard-animation", "source": "candidates/paishu-srt-whiteboard-animation", "target": TARGETS[0][0], "absolute_target": str(LIVE / TARGETS[0][0]), "operation": "create-exact-tree", "precondition": "absent", "pre_tree_sha256": None, "post_tree_sha256": tree_hash(candidates / TARGETS[0][0]), "post_inventory": inventory(candidates / TARGETS[0][0]), "preimage": None, "mutation_authority": False},
        {"kind": "skill-tree", "name": "skill-distillation-pro", "source": "candidates/37-skill-distillation-pro", "target": TARGETS[1][0], "absolute_target": str(LIVE / TARGETS[1][0]), "operation": "replace-exact-tree", "pre_tree_sha256": tree_hash(LIVE / TARGETS[1][0]), "post_tree_sha256": tree_hash(candidates / TARGETS[1][0]), "pre_inventory": inventory(LIVE / TARGETS[1][0]), "post_inventory": inventory(candidates / TARGETS[1][0]), "preimage": "preimages/37-skill-distillation-pro", "preimage_tree_sha256": tree_hash(preimages / TARGETS[1][0]), "mutation_authority": False},
        {"kind": "derived-file", "name": "installed-professional-skills-index", "source": f"candidates/{TARGETS[2][0]}", "target": TARGETS[2][0], "absolute_target": str(LIVE / TARGETS[2][0]), "operation": "atomic-replace", "pre_sha256": sha(LIVE / TARGETS[2][0]), "post_sha256": sha(candidates / TARGETS[2][0]), "preimage": f"preimages/{TARGETS[2][0]}", "preimage_sha256": sha(preimages / TARGETS[2][0]), "bytes": (candidates / TARGETS[2][0]).stat().st_size, "mode": "0o644", "mutation_authority": False},
    ]
    workspace = str(PROJECT)
    plan_path_abs = str(ROOT / "live-sync-plan.json")
    live_root = str(LIVE)
    validation_assets = []
    for path in [ROOT / "validate_live_plan.py", ROOT / "validate_live_poststate.py", ROOT / "validate_residual_audit.py", HANDLER, PROJECT / "scripts/audit_portable_runtime.py", QUICK, PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/whiteboard/tests/test_candidate.py", PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/tests/test_candidate_contract.py"]:
        validation_assets.append({"path": str(path), "path_scope": "absolute", "sha256": sha(path)})
    plan = {
        "schema": "paishu-live-skill-sync-plan/v1", "plan_id": "external-skill-intake-20260826-live-sync-a2", "status": "WAITING_CQO_REVIEW_AND_A2_AUTHORIZATION", "created_at": "2026-08-27T00:00:00+08:00", "mutation_authority": False, "authorized_now": False, "platform_permission_confirmed": False, "apply_performed": False,
        "workspace_root": workspace, "live_root": live_root, "scope": {"included": [str(LIVE / target[0]) for target in TARGETS], "excluded": ["all other Live paths", "project manifests", "Current", "provider", "cleanup", "Berkshire"]},
        "source_evidence": {"portable_poststate": {"path": "PORTABLE-POSTSTATE-EVIDENCE.json", "sha256": sha(evidence_path)}},
        "handler": {"path": "handler/live_sync_handler.py", "sha256": sha(HANDLER), "authorization_schema": "handler/authorization.schema.json", "authorization_schema_sha256": sha(AUTH_SCHEMA), "mutation_authority": False},
        "preimages": {"manifest": "preimages/preimages-manifest.json", "manifest_sha256": sha(pre_manifest_path), "record_count": 3, "mutation_authority": False},
        "logical_target_count": 3, "target_set_sha256": sha_bytes(canonical(bindings)), "targets": bindings, "validation_assets": validation_assets,
        "authorization_boundary": {"user_a2_required": True, "platform_permission_required": True, "independent_gates": True, "authorization_artifact_created": False},
        "check_argv": [
            ["python3", "-B", str(ROOT / "validate_live_plan.py"), "--check", "--plan", plan_path_abs, "--workspace-root", workspace],
            ["python3", "-B", str(HANDLER), "--check", "--plan", plan_path_abs, "--live-root", live_root],
            ["/opt/anaconda3/bin/python3", str(QUICK), str(candidates / TARGETS[0][0])],
            ["/opt/anaconda3/bin/python3", str(QUICK), str(candidates / TARGETS[1][0])]
        ],
        "postgate_argv": [
            {"argv": ["python3", "-B", str(ROOT / "validate_live_poststate.py"), "--check", "--plan", plan_path_abs, "--workspace-root", workspace], "timeout_seconds": 120},
            {"argv": ["/opt/anaconda3/bin/python3", str(QUICK), str(LIVE / TARGETS[0][0])], "timeout_seconds": 120},
            {"argv": ["/opt/anaconda3/bin/python3", str(QUICK), str(LIVE / TARGETS[1][0])], "timeout_seconds": 120},
            {"argv": ["python3", "-B", "-m", "unittest", "discover", "-s", str(PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/whiteboard/tests"), "-p", "test_*.py", "-v"], "timeout_seconds": 120},
            {"argv": ["python3", "-B", "-m", "unittest", "discover", "-s", str(PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/tests"), "-p", "test_*.py", "-v"], "timeout_seconds": 120},
            {"argv": ["python3", "-B", str(ROOT / "validate_residual_audit.py"), "--check", "--workspace-root", workspace], "timeout_seconds": 300}
        ],
        "fresh_session_discovery": {"status": "separate_after_live_apply", "required": True, "included_in_this_plan": False},
        "stop_conditions": ["any plan/handler/source/preimage/target/validation-asset drift", "non-allowlisted Live target", "symlink or mode mismatch", "user A2 missing", "platform permission missing", "postgate failure or timeout", "Current/provider/cleanup target detected"],
        "rollback": "Restore frozen Live Distillation tree and index bytes; remove only the newly created Whiteboard tree; never touch any other Live path or Current."
    }
    plan["plan_sha256"] = sha_bytes(canonical(plan))
    plan_path = ROOT / "live-sync-plan.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"plan_sha256": plan["plan_sha256"], "plan_file_sha256": sha(plan_path), "target_set_sha256": plan["target_set_sha256"], "handler_sha256": plan["handler"]["sha256"], "preimages_sha256": plan["preimages"]["manifest_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
