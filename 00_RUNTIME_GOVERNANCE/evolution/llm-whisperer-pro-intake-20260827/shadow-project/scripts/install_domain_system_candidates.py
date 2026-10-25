#!/usr/bin/env python3
"""Install staged PAISHU domain-system candidates into Portable and Live runtime."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
EVOLUTION = PROJECT / "00_RUNTIME_GOVERNANCE/evolution"
PORTABLE_SKILLS = PROJECT / "portable-runtime/.codex/skills"
LIVE_SKILLS = Path.home() / ".codex/skills"
DATE_TAG = "20260721"
INDEX_REL = Path("yonghu-preferences/user-skills/installed-professional-skills-index.md")

CANDIDATES = [
    "paishu-engineering-delivery-system",
    "paishu-knowledge-research-system",
    "paishu-commerce-growth-system",
    "paishu-risk-compliance-system",
    "paishu-governance-control-map",
]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        rel = path.relative_to(root).as_posix()
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256_file(path).encode("ascii"))
        digest.update(b"\n")
    return "sha256:" + digest.hexdigest()


def candidate_source(candidate: str) -> Path:
    return EVOLUTION / f"{candidate}-v1-{DATE_TAG}" / candidate


def validate_source(candidate: str, source: Path) -> dict[str, str]:
    if not source.is_dir():
        raise SystemExit(f"missing_source={source}")
    skill = source / "SKILL.md"
    text = skill.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise SystemExit(f"invalid_frontmatter_start={skill}")
    required = [
        f"name: {candidate}",
        'active_route: "PAISHU Source Route"',
        'activation: "explicit-only"',
        'role: "support-only"',
    ]
    for marker in required:
        if marker not in text:
            raise SystemExit(f"missing_marker={candidate}:{marker}")
    return {"candidate": candidate, "source": str(source.relative_to(PROJECT)), "tree_hash": tree_hash(source)}


def copy_new_tree(source: Path, target: Path) -> None:
    if target.exists():
        raise SystemExit(f"target_already_exists={target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
    )


def copy_index_to_live() -> None:
    source = PORTABLE_SKILLS / INDEX_REL
    target = LIVE_SKILLS / INDEX_REL
    if not source.is_file():
        raise SystemExit(f"missing_portable_index={source}")
    if not target.parent.is_dir():
        raise SystemExit(f"missing_live_index_parent={target.parent}")
    shutil.copy2(source, target)


def install_portable() -> dict[str, object]:
    rows = []
    for candidate in CANDIDATES:
        source = candidate_source(candidate)
        rows.append(validate_source(candidate, source))
        copy_new_tree(source, PORTABLE_SKILLS / candidate)
    return {"installed": rows, "target_root": str(PORTABLE_SKILLS.relative_to(PROJECT))}


def install_live() -> dict[str, object]:
    rows = []
    for candidate in CANDIDATES:
        source = PORTABLE_SKILLS / candidate
        rows.append(validate_source(candidate, source))
        copy_new_tree(source, LIVE_SKILLS / candidate)
    copy_index_to_live()
    return {"installed": rows, "target_root": str(LIVE_SKILLS), "index_synced": True}


def preflight() -> dict[str, object]:
    sources = [validate_source(candidate, candidate_source(candidate)) for candidate in CANDIDATES]
    portable_existing = [candidate for candidate in CANDIDATES if (PORTABLE_SKILLS / candidate).exists()]
    live_existing = [candidate for candidate in CANDIDATES if (LIVE_SKILLS / candidate).exists()]
    index_text = (PORTABLE_SKILLS / INDEX_REL).read_text(encoding="utf-8")
    missing_index = [candidate for candidate in CANDIDATES if f"`{candidate}` | `{candidate}`" not in index_text]
    return {
        "sources": sources,
        "portable_existing": portable_existing,
        "live_existing": live_existing,
        "missing_portable_index_rows": missing_index,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["preflight", "install-portable", "install-live"])
    args = parser.parse_args(argv)

    if args.command == "preflight":
        result = preflight()
    elif args.command == "install-portable":
        result = install_portable()
    elif args.command == "install-live":
        result = install_live()
    else:
        return 1
    print(json.dumps({"ok": True, "command": args.command, **result}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
