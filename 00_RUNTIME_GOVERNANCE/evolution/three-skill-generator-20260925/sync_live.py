#!/usr/bin/env python3
"""Apply one pre-hash-bound Portable-to-Live Skill mirror plan."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import uuid


PROJECT = Path(__file__).resolve().parents[3]
PLAN = Path(__file__).with_name("LIVE-SYNC-PLAN.json")
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
LIVE = Path.home() / ".codex/skills"
EXPECTED_PLAN_DIGEST = "eb633102032bca5e9d5b00c1fc01ab0bcd7881f22d018e4cdd2a556d1fcd31fa"


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        if path.is_symlink():
            raise ValueError(f"source symlink: {path}")
        relative = path.relative_to(root).as_posix().encode()
        content = path.read_bytes()
        digest.update(len(relative).to_bytes(8, "big"))
        digest.update(relative)
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(content)
    return digest.hexdigest()


def main() -> None:
    plan = json.loads(PLAN.read_text())
    digest = plan.pop("digest_sha256")
    payload = json.dumps(plan, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    if digest != EXPECTED_PLAN_DIGEST or hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError("sync plan digest drift")
    items = plan["items"]
    if len(items) != 12:
        raise ValueError("unexpected target count")
    for item in items:
        source = Path(item["source"])
        target = Path(item["target"])
        if not source.is_relative_to(PORTABLE) or not target.is_relative_to(LIVE):
            raise ValueError(f"path outside Skill roots: {item}")
        if source.is_symlink() or target.is_symlink():
            raise ValueError(f"symlink target or source: {item}")
        if item["kind"] == "directory-create":
            if not source.is_dir() or target.exists() or tree_hash(source) != item["source_tree_sha256"]:
                raise ValueError(f"directory preflight failed: {target}")
        elif item["kind"] in {"file-create", "file-replace"}:
            if not source.is_file() or file_hash(source) != item["source_sha256"]:
                raise ValueError(f"file source preflight failed: {source}")
            if item["kind"] == "file-create" and target.exists():
                raise ValueError(f"create target appeared: {target}")
            if item["kind"] == "file-replace" and (
                not target.is_file() or file_hash(target) != item["target_pre_sha256"]
            ):
                raise ValueError(f"replace target drift: {target}")
        else:
            raise ValueError(f"unexpected operation: {item['kind']}")

    applied: list[str] = []
    for item in items:
        source = Path(item["source"])
        target = Path(item["target"])
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.parent / f".{target.name}.paishu-sync-{uuid.uuid4().hex}"
        try:
            if item["kind"] == "directory-create":
                shutil.copytree(source, temporary, symlinks=False)
                if tree_hash(temporary) != item["source_tree_sha256"] or target.exists():
                    raise ValueError(f"copy or target drift: {target}")
                os.rename(temporary, target)
                if tree_hash(target) != item["source_tree_sha256"]:
                    raise ValueError(f"post-write tree mismatch: {target}")
            else:
                temporary.write_bytes(source.read_bytes())
                if file_hash(temporary) != item["source_sha256"]:
                    raise ValueError(f"temporary file mismatch: {target}")
                if item["kind"] == "file-create":
                    os.link(temporary, target)
                    temporary.unlink()
                else:
                    if file_hash(target) != item["target_pre_sha256"]:
                        raise ValueError(f"replacement drift: {target}")
                    os.replace(temporary, target)
                if file_hash(target) != item["source_sha256"]:
                    raise ValueError(f"post-write file mismatch: {target}")
            applied.append(str(target))
        finally:
            if temporary.exists():
                if temporary.is_dir():
                    shutil.rmtree(temporary)
                else:
                    temporary.unlink()
    print(json.dumps({"ok": True, "plan_digest_sha256": digest, "applied": applied}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
