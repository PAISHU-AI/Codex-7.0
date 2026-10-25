#!/usr/bin/env python3
"""Apply one separately authorized exact replacement with rollback."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


PLAN_SCHEMA = "uals-successor/exact-replacement-plan-v1"
AUTH_SCHEMA = "uals-successor/exact-replacement-authorization-v1"
RECEIPT_SCHEMA = "uals-successor/exact-replacement-receipt-v1"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree(root: Path) -> tuple[dict[str, str], str]:
    if not root.is_dir() or root.is_symlink():
        raise ValueError("tree root must be a non-symlink directory")
    files: dict[str, str] = {}
    hasher = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("symlinks are forbidden")
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(root).as_posix()
        relative_bytes = relative.encode("utf-8")
        content = path.read_bytes()
        hasher.update(len(relative_bytes).to_bytes(8, "big"))
        hasher.update(relative_bytes)
        hasher.update(len(content).to_bytes(8, "big"))
        hasher.update(content)
        files[relative] = hashlib.sha256(content).hexdigest()
    return files, hasher.hexdigest()


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("JSON packet must be an object")
    return value


def validate_authorization(path: Path, plan: dict, plan_hash: str, handler_hash: str) -> None:
    if path.is_symlink() or stat.S_IMODE(path.stat().st_mode) != 0o600:
        raise ValueError("authorization must be a non-symlink mode-0600 file")
    auth = load_json(path)
    expected = {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "action_class": "A1",
        "plan_sha256": plan_hash,
        "handler_sha256": handler_hash,
        "exact_target": plan["target"]["relative_path"],
        "target_set_sha256": plan["target_set_sha256"],
        "current_pre_tree_sha256": plan["target"]["current_pre_tree_sha256"],
        "candidate_post_tree_sha256": plan["candidate"]["tree_sha256"],
        "scope_expansion": False,
        "portable_authorized": False,
        "live_authorized": False,
        "current_authorized": False,
        "provider_authorized": False,
        "cleanup_authorized": False,
    }
    for key, value in expected.items():
        if auth.get(key) != value:
            raise ValueError(f"authorization binding mismatch: {key}")
    if auth.get("approver") != "user":
        raise ValueError("authorization approver mismatch")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--authorization", required=True, type=Path)
    args = parser.parse_args()

    plan = load_json(args.plan)
    if plan.get("schema_version") != PLAN_SCHEMA:
        raise ValueError("plan schema mismatch")
    if plan.get("mutation_authority") is not False or plan.get("apply_performed") is not False:
        raise ValueError("plan must remain non-applying")

    plan_hash = sha256_file(args.plan)
    handler_hash = sha256_file(Path(__file__))
    if plan.get("handler", {}).get("sha256") != handler_hash:
        raise ValueError("handler hash drift")
    validate_authorization(args.authorization, plan, plan_hash, handler_hash)

    project = Path(plan["project_root_realpath"]).resolve(strict=True)
    target = project / plan["target"]["relative_path"]
    if target.resolve(strict=True) != Path(plan["target"]["realpath"]):
        raise ValueError("target identity drift")
    if target.parent.resolve(strict=True) != (project / "services").resolve(strict=True) or target.parent.is_symlink():
        raise ValueError("target parent identity drift")

    candidate = Path(plan["candidate"]["source_realpath"]).resolve(strict=True)
    candidate_inventory_path = Path(plan["candidate"]["inventory_realpath"]).resolve(strict=True)
    candidate_inventory = load_json(candidate_inventory_path)
    if sha256_file(candidate_inventory_path) != plan["candidate"]["inventory_sha256"]:
        raise ValueError("candidate inventory hash drift")
    candidate_files, candidate_tree = tree(candidate)
    if candidate_tree != plan["candidate"]["tree_sha256"] or candidate_files != candidate_inventory.get("files"):
        raise ValueError("candidate bytes drift")

    current_inventory_path = Path(plan["target"]["current_inventory_realpath"]).resolve(strict=True)
    current_inventory = load_json(current_inventory_path)
    if sha256_file(current_inventory_path) != plan["target"]["current_inventory_sha256"]:
        raise ValueError("current inventory receipt drift")
    current_files, current_tree = tree(target)
    if current_tree != plan["target"]["current_pre_tree_sha256"] or current_files != current_inventory.get("files"):
        raise ValueError("formal target precondition drift")

    preimage = Path(plan["rollback"]["preimage_realpath"]).resolve(strict=True)
    preimage_files, preimage_tree = tree(preimage)
    if preimage_tree != current_tree or preimage_files != current_files:
        raise ValueError("rollback preimage drift")

    temp_root = Path(tempfile.mkdtemp(prefix=".uals-portability-replace-", dir=target.parent))
    staged = temp_root / "candidate"
    displaced = temp_root / "preimage"
    target_replaced = False
    try:
        shutil.copytree(candidate, staged, symlinks=False)
        staged_files, staged_tree = tree(staged)
        if staged_tree != candidate_tree or staged_files != candidate_files:
            raise ValueError("staged candidate mismatch")

        os.replace(target, displaced)
        os.replace(staged, target)
        target_replaced = True
        post_files, post_tree = tree(target)
        if post_tree != candidate_tree or post_files != candidate_files:
            raise ValueError("replacement post-tree mismatch")

        verify = subprocess.run(
            [sys.executable, "-B", str(target / "verify.py")],
            cwd=target,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(target)},
            text=True,
            capture_output=True,
            check=False,
        )
        verify_payload = json.loads(verify.stdout) if verify.stdout else {}
        if verify.returncode != 0 or verify_payload.get("status") != "pass" or verify_payload.get("writes_performed") is not False:
            raise ValueError("formal verification entrypoint failed")
        after_verify_files, after_verify_tree = tree(target)
        if after_verify_tree != candidate_tree or after_verify_files != candidate_files:
            raise ValueError("formal verifier mutated target")

        shutil.rmtree(displaced)
        print(json.dumps({
            "schema_version": RECEIPT_SCHEMA,
            "status": "complete",
            "plan_sha256": plan_hash,
            "handler_sha256": handler_hash,
            "target_set_sha256": plan["target_set_sha256"],
            "exact_target": str(target),
            "pre_tree_sha256": current_tree,
            "post_tree_sha256": after_verify_tree,
            "post_file_count": len(after_verify_files),
            "formal_verify_status": "pass",
            "formal_verify_stdout_sha256": hashlib.sha256(verify.stdout.encode("utf-8")).hexdigest(),
            "rollback_performed": False,
            "portable_write_performed": False,
            "live_write_performed": False,
            "current_write_performed": False,
            "provider_call_performed": False,
        }, sort_keys=True))
        return 0
    except Exception:
        if target_replaced and displaced.is_dir() and not displaced.is_symlink():
            if target.is_dir() and not target.is_symlink():
                target_files, target_tree = tree(target)
                if target_tree == candidate_tree and target_files == candidate_files:
                    failed_candidate = temp_root / "failed-candidate"
                    os.replace(target, failed_candidate)
            if not target.exists():
                os.replace(displaced, target)
            restored_files, restored_tree = tree(target)
            if restored_tree != current_tree or restored_files != current_files:
                raise RuntimeError("rollback verification failed")
        raise
    finally:
        if temp_root.is_dir() and not temp_root.is_symlink():
            shutil.rmtree(temp_root)


if __name__ == "__main__":
    raise SystemExit(main())
