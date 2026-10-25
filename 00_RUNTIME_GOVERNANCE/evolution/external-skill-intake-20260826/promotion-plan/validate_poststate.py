#!/usr/bin/env python3
"""Read-only exact post-state validator for the future handler."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hash(root: Path) -> str:
    rows = []
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"symlink:{path}")
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            rel = path.relative_to(root).as_posix()
            rows.append((rel, f"{sha(path)}  ./{rel}\n"))
    return "sha256:" + hashlib.sha256("".join(row for _, row in sorted(rows)).encode()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    args = parser.parse_args()
    project = args.project_root.resolve(strict=True)
    plan_path = (project / args.plan).resolve(strict=True) if not args.plan.is_absolute() else args.plan.resolve(strict=True)
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    errors = []
    for target in plan["targets"]:
        path = project / target["target"]
        if target["kind"] == "skill-tree":
            if not path.is_dir() or path.is_symlink() or tree_hash(path) != target["post_tree_sha256"]:
                errors.append(f"tree:{target['target']}")
        elif not path.is_file() or path.is_symlink() or sha(path) != target["post_sha256"] or path.stat().st_mode & 0o777 != 0o644:
            errors.append(f"file:{target['target']}")
    print(json.dumps({"schema": "paishu-promotion-poststate-check/v1", "ok": not errors, "target_count": len(plan["targets"]), "errors": errors, "persistent_write": False}, indent=2))
    raise SystemExit(0 if not errors else 1)


if __name__ == "__main__":
    main()
