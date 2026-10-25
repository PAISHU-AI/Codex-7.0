#!/usr/bin/env python3
"""Check or apply the exact eight-target llm-whisperer-pro Portable successor plan."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import tempfile
from pathlib import Path, PurePosixPath


PROJECT = Path(__file__).resolve().parents[4]
PLAN_ROOT = Path(__file__).resolve().parent
ALLOWED = {
    "portable-runtime/.codex/skills/llm-whisperer-pro",
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
}


class PlanError(RuntimeError):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def mode(path: Path) -> str:
    return f"0o{stat.S_IMODE(path.stat(follow_symlinks=False).st_mode):03o}"


def safe_relative(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or any(part in {"", ".", ".."} for part in path.parts):
        raise PlanError(f"unsafe target: {value}")
    return path.as_posix()


def tree_inventory(root: Path) -> list[dict[str, object]]:
    if not root.is_dir() or root.is_symlink():
        raise PlanError(f"invalid tree: {root}")
    rows = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise PlanError(f"symlink rejected: {path}")
        if path.is_dir():
            continue
        if not path.is_file() or path.name == ".DS_Store" or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            raise PlanError(f"special or residue entry rejected: {path}")
        rows.append({"path": path.relative_to(root).as_posix(), "sha256": sha_file(path), "bytes": path.stat().st_size, "mode": mode(path)})
    return rows


def tree_hash(root: Path) -> str:
    rows = tree_inventory(root)
    payload = "".join(f"{row['sha256']}  ./{row['path']}\n" for row in rows).encode()
    return "sha256:" + sha_bytes(payload)


def load_plan(path: Path) -> dict:
    plan = json.loads(path.read_text(encoding="utf-8"))
    embedded = plan.get("plan_sha256")
    subject = dict(plan)
    subject.pop("plan_sha256", None)
    if embedded != sha_bytes(canonical(subject)):
        raise PlanError("plan digest drift")
    targets = plan.get("targets")
    if not isinstance(targets, list) or len(targets) != 8 or plan.get("logical_target_count") != 8:
        raise PlanError("target count drift")
    if plan.get("target_set_sha256") != sha_bytes(canonical(targets)):
        raise PlanError("target-set drift")
    if {safe_relative(row["target"]) for row in targets} != ALLOWED:
        raise PlanError("target allowlist drift")
    if plan.get("mutation_authority") is not False or plan.get("apply_performed") is not False:
        raise PlanError("plan authority drift")
    return plan


def verify_authorization(path: Path, plan: dict) -> None:
    auth = json.loads(path.read_text(encoding="utf-8"))
    expected = {
        "schema": "paishu-portable-skill-successor-authorization/v1",
        "user_approved": True,
        "apply": True,
        "plan_sha256": plan["plan_sha256"],
        "target_set_sha256": plan["target_set_sha256"],
        "authorization_basis": "repair official quick_validate compatibility for the authorized user-authored skill installation",
        "mutation_authority": False,
    }
    if auth != expected or mode(path) != "0o600":
        raise PlanError("authorization mismatch or mode drift")


def check(plan: dict) -> None:
    handler = PLAN_ROOT / plan["handler"]["path"]
    if handler.resolve() != Path(__file__).resolve() or sha_file(handler) != plan["handler"]["sha256"]:
        raise PlanError("handler binding drift")
    for row in plan["targets"]:
        target = PROJECT / row["target"]
        source = PLAN_ROOT / row["source"]
        if row["kind"] == "skill-tree":
            if not target.is_dir() or target.is_symlink() or tree_hash(target) != row["pre_tree_sha256"] or tree_inventory(target) != row["pre_inventory"]:
                raise PlanError("skill-tree preimage drift")
            preimage = PLAN_ROOT / row["preimage"]
            if tree_hash(preimage) != row["pre_tree_sha256"] or tree_inventory(preimage) != row["pre_inventory"]:
                raise PlanError("stored skill-tree preimage drift")
            if tree_hash(source) != row["post_tree_sha256"] or tree_inventory(source) != row["post_inventory"]:
                raise PlanError("candidate tree drift")
        else:
            if not target.is_file() or target.is_symlink() or sha_file(target) != row["pre_sha256"] or mode(target) != row["pre_mode"]:
                raise PlanError(f"preimage drift: {row['target']}")
            preimage = PLAN_ROOT / row["preimage"]
            if sha_file(preimage) != row["pre_sha256"]:
                raise PlanError(f"stored preimage drift: {row['target']}")
            if not source.is_file() or source.is_symlink() or sha_file(source) != row["post_sha256"] or mode(source) != row["post_mode"]:
                raise PlanError(f"candidate file drift: {row['target']}")


def copy_tree_exact(source: Path, destination: Path) -> None:
    shutil.copytree(source, destination, copy_function=shutil.copy2)
    for path in destination.rglob("*"):
        if path.is_symlink():
            raise PlanError("copied symlink rejected")


def apply(plan: dict) -> dict:
    backup_tree: Path | None = None
    tree_swapped = False
    replaced: list[dict] = []
    try:
        tree_row = next(row for row in plan["targets"] if row["kind"] == "skill-tree")
        tree_target = PROJECT / tree_row["target"]
        temp_tree = Path(tempfile.mkdtemp(prefix=".llm-whisperer-pro-", dir=tree_target.parent))
        temp_tree.rmdir()
        copy_tree_exact(PLAN_ROOT / tree_row["source"], temp_tree)
        if tree_hash(temp_tree) != tree_row["post_tree_sha256"]:
            raise PlanError("staged tree hash mismatch")
        backup_tree = Path(tempfile.mkdtemp(prefix=".llm-whisperer-pro-preimage-", dir=tree_target.parent))
        backup_tree.rmdir()
        os.replace(tree_target, backup_tree)
        tree_swapped = True
        os.replace(temp_tree, tree_target)

        for row in (item for item in plan["targets"] if item["kind"] == "derived-file"):
            target = PROJECT / row["target"]
            source = PLAN_ROOT / row["source"]
            fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent)
            os.close(fd)
            temp = Path(temp_name)
            shutil.copy2(source, temp)
            os.chmod(temp, int(row["post_mode"], 8))
            os.replace(temp, target)
            replaced.append(row)

        if tree_hash(tree_target) != tree_row["post_tree_sha256"]:
            raise PlanError("post tree mismatch")
        for row in replaced:
            target = PROJECT / row["target"]
            if sha_file(target) != row["post_sha256"] or mode(target) != row["post_mode"]:
                raise PlanError(f"post file mismatch: {row['target']}")
        if backup_tree is not None and backup_tree.is_dir() and not backup_tree.is_symlink():
            shutil.rmtree(backup_tree)
        return {"status": "applied", "plan_sha256": plan["plan_sha256"], "target_set_sha256": plan["target_set_sha256"], "target_count": 8, "rollback": False, "live_touched": False, "current_touched": False}
    except Exception:
        for row in reversed(replaced):
            target = PROJECT / row["target"]
            preimage = PLAN_ROOT / row["preimage"]
            shutil.copy2(preimage, target)
            os.chmod(target, int(row["pre_mode"], 8))
        if tree_swapped and backup_tree is not None and backup_tree.is_dir() and not backup_tree.is_symlink():
            tree_target = PROJECT / next(row for row in plan["targets"] if row["kind"] == "skill-tree")["target"]
            if tree_target.is_dir() and not tree_target.is_symlink():
                shutil.rmtree(tree_target)
            os.replace(backup_tree, tree_target)
        raise


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    if args.check == args.apply:
        raise SystemExit("choose exactly one of --check or --apply")
    plan = load_plan(args.plan)
    check(plan)
    if args.check:
        print(json.dumps({"status": "ready", "plan_sha256": plan["plan_sha256"], "target_set_sha256": plan["target_set_sha256"], "target_count": 8}, indent=2))
        return 0
    if args.authorization is None or args.receipt is None:
        raise SystemExit("--apply requires --authorization and --receipt")
    bound_receipt = PLAN_ROOT / "APPLY-RECEIPT.json"
    if args.receipt.resolve(strict=False) != bound_receipt.resolve(strict=False):
        raise PlanError("receipt path is not the fixed plan-root receipt")
    if bound_receipt.exists() or bound_receipt.is_symlink():
        raise PlanError("fixed receipt already exists")
    verify_authorization(args.authorization, plan)
    receipt = apply(plan)
    bound_receipt.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    os.chmod(bound_receipt, 0o600)
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
