#!/usr/bin/env python3
"""Recompute every frozen canonical root and protected file after evaluation."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
TRANSACTION = HERE.parent
FROZEN = TRANSACTION / "frozen-eval"


def sha_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def tree_manifest(root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if root.is_file():
        return [{"path": root.name, "type": "file", "mode": oct(stat.S_IMODE(root.stat().st_mode)), "sha256": sha_file(root)}]
    if not root.exists():
        return [{"path": ".", "type": "missing"}]
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        mode = oct(stat.S_IMODE(path.lstat().st_mode))
        if path.is_symlink():
            rows.append({"path": rel, "type": "symlink", "mode": mode, "target": os.readlink(path)})
        elif path.is_file():
            rows.append({"path": rel, "type": "file", "mode": mode, "sha256": sha_file(path)})
        elif path.is_dir():
            rows.append({"path": rel, "type": "directory", "mode": mode})
    return rows


def tree_digest(root: Path) -> str:
    encoded = json.dumps(tree_manifest(root), sort_keys=True, separators=(",", ":")).encode()
    return sha_bytes(encoded)


def main() -> int:
    pre = json.loads((FROZEN / "pre-protected-state.json").read_text(encoding="utf-8"))
    post_roots: dict[str, dict[str, Any]] = {}
    changed_roots: list[str] = []
    for name, frozen in sorted(pre["roots"].items()):
        path = Path(frozen["path"])
        current = tree_digest(path)
        post_roots[name] = {"path": str(path), "pre_sha256": frozen["sha256"], "post_sha256": current, "unchanged": current == frozen["sha256"]}
        if current != frozen["sha256"]:
            changed_roots.append(name)

    surface = json.loads((FROZEN / "frozen-surface-snapshot.json").read_text(encoding="utf-8"))
    changed_protected_files: list[str] = []
    protected_files: dict[str, dict[str, Any]] = {}
    for name, frozen in sorted(surface["files"].items()):
        path = Path(frozen["path"])
        current = sha_file(path)
        protected_files[name] = {"path": str(path), "pre_sha256": frozen["sha256"], "post_sha256": current, "unchanged": current == frozen["sha256"]}
        if current != frozen["sha256"]:
            changed_protected_files.append(name)

    report = {
        "schema": "paishu-ceo-agent/zero-canonical-mutation-report-v1",
        "transaction_id": "0e740c82-e14e-428d-8a7b-a3ba88c470f9",
        "run_id": "646f5583-8794-41c2-a368-f43129fc1962",
        "roots": post_roots,
        "protected_files": protected_files,
        "changed_roots": changed_roots,
        "changed_protected_files": changed_protected_files,
        "portable_mutation": any(name.startswith("portable_") for name in changed_roots),
        "live_mutation": any(name.startswith("live_") for name in changed_roots),
        "current_mutation": any(name.startswith("current_") for name in changed_roots),
        "memory_mutation": any("memor" in name for name in changed_roots),
        "runtime_authority_mutation": False,
        "status": "pass" if not changed_roots and not changed_protected_files else "reject",
    }
    body = dict(report)
    report["report_digest"] = sha_bytes((json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode())
    output = HERE / "zero-canonical-mutation-report.json"
    if output.exists():
        raise RuntimeError("refusing to overwrite zero-mutation report")
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "sha256": sha_file(output), "changed_roots": changed_roots}, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
