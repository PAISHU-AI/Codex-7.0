#!/usr/bin/env python3
"""Freeze exact rollback preimage bytes for the staging-only plan."""

from __future__ import annotations

import hashlib
import json
import shutil
import stat
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
PREIMAGES = ROOT / "preimages"
DISTILL = "portable-runtime/.codex/skills/37-skill-distillation-pro"
DERIVED_TARGETS = (
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hash(root: Path) -> str:
    rows = []
    for path in root.rglob("*"):
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            rel = path.relative_to(root).as_posix()
            rows.append((rel, f"{sha(path)}  ./{rel}\n"))
    return "sha256:" + hashlib.sha256("".join(row for _, row in sorted(rows)).encode()).hexdigest()


def file_record(target_rel: str) -> dict[str, object]:
    source = PROJECT / target_rel
    destination = PREIMAGES / target_rel
    if not source.is_file() or source.is_symlink() or destination.exists():
        raise RuntimeError(f"invalid preimage source/destination: {target_rel}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return {"kind": "file", "target": target_rel, "preimage": destination.relative_to(ROOT).as_posix(), "sha256": sha(destination), "bytes": destination.stat().st_size, "mode": oct(stat.S_IMODE(destination.stat().st_mode))}


def main() -> None:
    if PREIMAGES.exists():
        raise RuntimeError("preimages already exist; refusing overwrite")
    distill_source = PROJECT / DISTILL
    distill_destination = PREIMAGES / DISTILL
    shutil.copytree(distill_source, distill_destination, symlinks=False)
    distill_files = []
    for path in sorted(p for p in distill_destination.rglob("*") if p.is_file()):
        distill_files.append({"path": path.relative_to(distill_destination).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size, "mode": oct(stat.S_IMODE(path.stat().st_mode))})
    records: list[dict[str, object]] = [{"kind": "tree", "target": DISTILL, "preimage": distill_destination.relative_to(ROOT).as_posix(), "tree_sha256": tree_hash(distill_destination), "files": distill_files}]
    records.extend(file_record(target) for target in DERIVED_TARGETS)
    records.append({"kind": "absent", "target": "portable-runtime/.codex/skills/paishu-srt-whiteboard-animation", "preimage": None})
    payload = {"schema": "paishu-promotion-preimages/v1", "mutation_authority": False, "record_count": len(records), "records": records}
    manifest = PREIMAGES / "preimages-manifest.json"
    manifest.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"record_count": len(records), "manifest_sha256": sha(manifest), "distillation_pre_tree": records[0]["tree_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
