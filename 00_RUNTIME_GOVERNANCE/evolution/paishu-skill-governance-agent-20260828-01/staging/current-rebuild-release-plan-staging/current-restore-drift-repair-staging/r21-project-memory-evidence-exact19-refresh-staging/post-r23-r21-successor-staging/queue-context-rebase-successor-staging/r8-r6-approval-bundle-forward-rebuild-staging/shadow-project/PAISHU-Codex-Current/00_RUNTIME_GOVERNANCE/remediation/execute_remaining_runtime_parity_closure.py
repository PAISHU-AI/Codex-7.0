#!/usr/bin/env python3
"""Close the remaining Portable/Live runtime parity drift.

Scope:
* fixed Skill Portable -> Live mirrors for current audit drift;
* fixed paishu-content-design-agent Portable -> Live mirrors;
* memory union without deletion:
  - Portable-only memory files are copied to Live;
  - Live-only memory files are copied to Portable;
  - same-path memory conflicts keep the current Live bytes by promoting them
    into Portable.

The script never touches Current packages, providers, network, databases, or
pycache files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
from typing import Any


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE_SKILLS = PROJECT_ROOT / "portable-runtime/.codex/skills"
LIVE_SKILLS = Path("/Users/hinchamtsang/.codex/skills")
PORTABLE_AGENTS = PROJECT_ROOT / "portable-runtime/.codex/agents"
LIVE_AGENTS = Path("/Users/hinchamtsang/.codex/agents")
PORTABLE_MEMORY = PROJECT_ROOT / "portable-runtime/.codex/memories"
LIVE_MEMORY = Path("/Users/hinchamtsang/.codex/memories")
RECEIPT_PATH = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/remediation/remaining-runtime-parity-closure-20260810.json"
DIFF_EXCLUDE_DIRS = {".git", ".system", "__pycache__", ".pytest_cache"}
DIFF_EXCLUDE_NAMES = {".DS_Store", "skill-inventory-snapshot.json"}
DIFF_EXCLUDE_SUFFIXES = {".pyc", ".pyo"}


SKILL_FILES = [
    "paishu-content-file-design/SKILL.md",
    "paishu-content-file-design/references/document-visual-design-contract.md",
    "paishu-content-file-design/references/final-output-rule.md",
    "paishu-content-file-design/references/html-edit-mode-module.html",
    "paishu-content-file-design/scripts/validate_document_visual_design_contract.py",
    "paishu-content-file-design/tests/test_document_visual_design_contract.py",
    "paishu-ppt-skill-main/SKILL.md",
    "yonghu-preferences/references/profile.md",
    "yonghu-preferences/user-skills/content-asset-production-style.md",
    "yonghu-preferences/user-skills/installed-professional-skills-index.md",
]

AGENT_FILES = [
    "paishu-content-design-agent/AGENT_RUNTIME.md",
    "paishu-content-design-agent/contracts/content-design-control-plane.md",
    "paishu-content-design-agent/evals/content-design-routing-cases.jsonl",
    "paishu-content-design-agent/schemas/artifact-manifest-v1.json",
    "paishu-content-design-agent/schemas/content-brief-v1.json",
    "paishu-content-design-agent/scripts/routing_policy.py",
    "paishu-content-design-agent/tests/test_routing_policy.py",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def is_regular_file(path: Path) -> bool:
    return path.exists() and not path.is_symlink() and stat.S_ISREG(path.lstat().st_mode)


def assert_root(path: Path) -> None:
    if not path.is_dir() or path.is_symlink():
        raise RuntimeError(f"root unavailable: {path}")


def safe_join(root: Path, rel: str | Path) -> Path:
    rel_path = Path(rel)
    if rel_path.is_absolute() or ".." in rel_path.parts:
        raise RuntimeError(f"unsafe relative path: {rel}")
    return root / rel_path


def file_inventory(root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in DIFF_EXCLUDE_DIRS for part in rel.parts):
            continue
        if path.name in DIFF_EXCLUDE_NAMES or path.suffix in DIFF_EXCLUDE_SUFFIXES:
            continue
        if path.is_symlink():
            raise RuntimeError(f"symlink not allowed in inventory: {path}")
        if path.is_file():
            result[rel.as_posix()] = sha256_file(path)
    return result


def skill_targets() -> list[dict[str, Any]]:
    targets: list[dict[str, Any]] = []
    minimax = PORTABLE_SKILLS / "minimax-web-tts"
    for path in minimax.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            rel = path.relative_to(PORTABLE_SKILLS).as_posix()
            targets.append({"kind": "skill", "direction": "portable_to_live", "rel": rel})
    for rel in SKILL_FILES:
        targets.append({"kind": "skill", "direction": "portable_to_live", "rel": rel})
    return targets


def agent_targets() -> list[dict[str, Any]]:
    return [{"kind": "custom_agent", "direction": "portable_to_live", "rel": rel} for rel in AGENT_FILES]


def memory_targets() -> list[dict[str, Any]]:
    portable = file_inventory(PORTABLE_MEMORY)
    live = file_inventory(LIVE_MEMORY)
    targets: list[dict[str, Any]] = []
    for rel in sorted(set(portable) | set(live)):
        if rel not in live:
            targets.append({"kind": "memory", "direction": "portable_to_live", "rel": rel})
        elif rel not in portable:
            targets.append({"kind": "memory", "direction": "live_to_portable", "rel": rel})
        elif portable[rel] != live[rel]:
            targets.append({"kind": "memory", "direction": "live_to_portable", "rel": rel})
    return targets


def source_destination(target: dict[str, Any]) -> tuple[Path, Path]:
    rel = target["rel"]
    if target["kind"] == "skill":
        return safe_join(PORTABLE_SKILLS, rel), safe_join(LIVE_SKILLS, rel)
    if target["kind"] == "custom_agent":
        return safe_join(PORTABLE_AGENTS, rel), safe_join(LIVE_AGENTS, rel)
    if target["kind"] == "memory" and target["direction"] == "portable_to_live":
        return safe_join(PORTABLE_MEMORY, rel), safe_join(LIVE_MEMORY, rel)
    if target["kind"] == "memory" and target["direction"] == "live_to_portable":
        return safe_join(LIVE_MEMORY, rel), safe_join(PORTABLE_MEMORY, rel)
    raise RuntimeError(f"unsupported target: {target}")


def preflight(targets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    prepared: list[dict[str, Any]] = []
    for target in targets:
        source, destination = source_destination(target)
        if not is_regular_file(source):
            raise RuntimeError(f"source unavailable: {target}")
        source_sha = sha256_file(source)
        dest_state = "absent"
        dest_sha = None
        if destination.exists() or destination.is_symlink():
            if not is_regular_file(destination):
                raise RuntimeError(f"destination is not a regular file: {target}")
            dest_state = "present"
            dest_sha = sha256_file(destination)
        prepared.append({
            **target,
            "source": str(source),
            "destination": str(destination),
            "source_sha256": source_sha,
            "destination_state": dest_state,
            "destination_sha256": dest_sha,
            "mode": stat.S_IMODE(source.lstat().st_mode),
        })
    return prepared


def write_temp(destination: Path, data: bytes, mode: int) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.parent.is_symlink():
        raise RuntimeError(f"destination parent symlink: {destination.parent}")
    descriptor, name = tempfile.mkstemp(prefix=f".{destination.name}.paishu-parity-", dir=destination.parent)
    temporary = Path(name)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if sha256_file(temporary) != sha256_bytes(data):
            raise RuntimeError("temporary hash mismatch")
        return temporary
    except Exception:
        try:
            os.close(descriptor)
        except OSError:
            pass
        if temporary.exists():
            temporary.unlink()
        raise


def fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def apply_targets(prepared: list[dict[str, Any]]) -> None:
    staged: list[tuple[Path, Path, dict[str, Any]]] = []
    applied: list[tuple[Path, Path | None, bool]] = []
    try:
        for item in prepared:
            source = Path(item["source"])
            destination = Path(item["destination"])
            data = source.read_bytes()
            if sha256_bytes(data) != item["source_sha256"]:
                raise RuntimeError(f"source drifted before apply: {item['rel']}")
            if item["destination_state"] == "present":
                if not is_regular_file(destination) or sha256_file(destination) != item["destination_sha256"]:
                    raise RuntimeError(f"destination drifted before apply: {item['rel']}")
            elif destination.exists() or destination.is_symlink():
                raise RuntimeError(f"destination appeared before apply: {item['rel']}")
            temporary = write_temp(destination, data, int(item["mode"]))
            staged.append((temporary, destination, item))
        for temporary, destination, item in staged:
            backup: Path | None = None
            existed = destination.exists() and not destination.is_symlink()
            if existed:
                backup = write_temp(destination, destination.read_bytes(), stat.S_IMODE(destination.lstat().st_mode))
            os.replace(temporary, destination)
            applied.append((destination, backup, existed))
            fsync_directory(destination.parent)
        for item in prepared:
            if sha256_file(Path(item["destination"])) != item["source_sha256"]:
                raise RuntimeError(f"posthash mismatch: {item['rel']}")
        for _, backup, _ in applied:
            if backup is not None and backup.exists():
                backup.unlink()
        for temporary, _, _ in staged:
            if temporary.exists():
                temporary.unlink()
    except Exception:
        for destination, backup, existed in reversed(applied):
            if backup is not None and backup.exists():
                os.replace(backup, destination)
            elif not existed and destination.exists():
                destination.unlink()
        for temporary, _, _ in staged:
            if temporary.exists():
                temporary.unlink()
        raise


def main() -> int:
    args = parser().parse_args()
    for root in (PORTABLE_SKILLS, LIVE_SKILLS, PORTABLE_AGENTS, LIVE_AGENTS, PORTABLE_MEMORY, LIVE_MEMORY):
        assert_root(root)
    if RECEIPT_PATH.exists() or RECEIPT_PATH.is_symlink():
        raise RuntimeError("receipt already exists")
    targets = skill_targets() + agent_targets() + memory_targets()
    prepared = preflight(targets)
    if args.apply:
        apply_targets(prepared)
    receipt = {
        "schema_version": "paishu-runtime/remaining-parity-closure-receipt-v1",
        "applied": bool(args.apply),
        "target_count": len(prepared),
        "skill_targets": sum(1 for item in prepared if item["kind"] == "skill"),
        "custom_agent_targets": sum(1 for item in prepared if item["kind"] == "custom_agent"),
        "memory_targets": sum(1 for item in prepared if item["kind"] == "memory"),
        "memory_portable_to_live": sum(1 for item in prepared if item["kind"] == "memory" and item["direction"] == "portable_to_live"),
        "memory_live_to_portable": sum(1 for item in prepared if item["kind"] == "memory" and item["direction"] == "live_to_portable"),
        "targets_digest": sha256_bytes(json.dumps(prepared, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")),
        "current_touched": False,
        "provider_or_network_used": False,
        "delete_count": 0,
    }
    if args.apply:
        payload = json.dumps(receipt, ensure_ascii=True, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        descriptor = os.open(RECEIPT_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        try:
            os.write(descriptor, payload)
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        receipt["receipt"] = str(RECEIPT_PATH)
        receipt["receipt_sha256"] = sha256_bytes(payload)
    print(json.dumps(receipt, ensure_ascii=True, sort_keys=True))
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--apply", action="store_true")
    return root


if __name__ == "__main__":
    raise SystemExit(main())
