#!/usr/bin/env python3
"""Apply one separately authorized, absent-target UALS successor promotion.

This file is inert unless invoked with an exact plan and a mode-0600 external
authorization packet. It never authorizes itself and writes only the one target
bound by the plan. Receipts are emitted to stdout for the caller to retain.
"""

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


PLAN_SCHEMA = "uals-successor/exact-promotion-plan-v1"
AUTH_SCHEMA = "uals-successor/exact-promotion-authorization-v1"
RECEIPT_SCHEMA = "uals-successor/exact-promotion-receipt-v1"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: object) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def tree_inventory(root: Path) -> tuple[dict[str, str], str]:
    if not root.is_dir() or root.is_symlink():
        raise ValueError("candidate or target root must be a regular directory")
    files: dict[str, str] = {}
    hasher = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("symlinks are forbidden")
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        content = path.read_bytes()
        relative_bytes = relative.encode("utf-8")
        hasher.update(len(relative_bytes).to_bytes(8, "big"))
        hasher.update(relative_bytes)
        hasher.update(len(content).to_bytes(8, "big"))
        hasher.update(content)
        files[relative] = hashlib.sha256(content).hexdigest()
    return files, hasher.hexdigest()


def load_json(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("packet must be an object")
    return payload


def validate_authorization(path: Path, plan: dict, plan_sha256: str, handler_sha256: str) -> None:
    mode = stat.S_IMODE(path.stat().st_mode)
    if mode != 0o600 or path.is_symlink():
        raise ValueError("authorization must be a non-symlink mode-0600 file")
    auth = load_json(path)
    expected = {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "action_class": "A1",
        "plan_sha256": plan_sha256,
        "handler_sha256": handler_sha256,
        "candidate_tree_sha256": plan["candidate"]["tree_sha256"],
        "target_set_sha256": plan["target_set_sha256"],
        "exact_target": plan["target"]["relative_path"],
        "target_precondition": "absent",
        "scope_expansion": False,
        "live_authorized": False,
        "current_authorized": False,
        "provider_authorized": False,
        "cleanup_authorized": False,
    }
    for key, value in expected.items():
        if auth.get(key) != value:
            raise ValueError(f"authorization binding mismatch: {key}")
    if not isinstance(auth.get("approver"), str) or not auth["approver"]:
        raise ValueError("authorization approver is required")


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

    handler_sha256 = sha256_file(Path(__file__))
    plan_sha256 = sha256_file(args.plan)
    if plan.get("handler", {}).get("sha256") != handler_sha256:
        raise ValueError("handler hash drift")
    validate_authorization(args.authorization, plan, plan_sha256, handler_sha256)

    project_root = Path(plan["project_root_realpath"]).resolve(strict=True)
    candidate = Path(plan["candidate"]["source_realpath"]).resolve(strict=True)
    target = project_root / plan["target"]["relative_path"]
    if target.resolve(strict=False) != Path(plan["target"]["realpath"]):
        raise ValueError("target identity drift")
    if target.exists() or target.is_symlink():
        raise ValueError("target absent precondition failed")
    if target.parent.resolve(strict=True) != (project_root / "services").resolve(strict=True):
        raise ValueError("target parent identity drift")
    if target.parent.is_symlink():
        raise ValueError("target parent symlink forbidden")

    inventory_path = Path(plan["candidate"]["inventory_realpath"]).resolve(strict=True)
    inventory = load_json(inventory_path)
    if sha256_file(inventory_path) != plan["candidate"]["inventory_sha256"]:
        raise ValueError("candidate inventory receipt drift")
    candidate_files, candidate_tree = tree_inventory(candidate)
    if candidate_tree != plan["candidate"]["tree_sha256"] or candidate_files != inventory.get("files"):
        raise ValueError("candidate bytes drift")

    temp_root = Path(tempfile.mkdtemp(prefix=".uals-successor-v1-", dir=target.parent))
    staged = temp_root / target.name
    created_target = False
    try:
        shutil.copytree(candidate, staged, symlinks=False)
        staged_files, staged_tree = tree_inventory(staged)
        if staged_tree != candidate_tree or staged_files != candidate_files:
            raise ValueError("staged copy mismatch")
        os.replace(staged, target)
        created_target = True
        post_files, post_tree = tree_inventory(target)
        if post_tree != candidate_tree or post_files != candidate_files:
            raise ValueError("post-promotion tree mismatch")
        test = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(target / "tests"), "-p", "test_*.py", "-q"],
            cwd=target,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(target)},
            text=True,
            capture_output=True,
            check=False,
        )
        if test.returncode != 0:
            raise ValueError("post-promotion deterministic suite failed")
        print(json.dumps({
            "schema_version": RECEIPT_SCHEMA,
            "status": "complete",
            "plan_sha256": plan_sha256,
            "handler_sha256": handler_sha256,
            "target_set_sha256": plan["target_set_sha256"],
            "exact_target": str(target),
            "precondition": "absent",
            "post_tree_sha256": post_tree,
            "post_file_count": len(post_files),
            "deterministic_suite": "pass",
            "live_write_performed": False,
            "current_write_performed": False,
            "provider_call_performed": False,
            "cleanup_performed": False,
        }, sort_keys=True))
        return 0
    except Exception:
        if created_target and target.is_dir() and not target.is_symlink():
            current_files, current_tree = tree_inventory(target)
            if current_tree == candidate_tree and current_files == candidate_files:
                shutil.rmtree(target)
        raise
    finally:
        if temp_root.is_dir() and not temp_root.is_symlink():
            shutil.rmtree(temp_root)


if __name__ == "__main__":
    raise SystemExit(main())
