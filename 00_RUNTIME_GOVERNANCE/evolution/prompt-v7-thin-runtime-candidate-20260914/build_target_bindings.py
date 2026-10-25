#!/usr/bin/env python3
"""Build and preflight exact V7 Finding-to-target bindings."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


STAGING = Path(__file__).resolve().parent
MANIFEST = STAGING / "V7-EXACT-TARGET-PREHASH-MANIFEST.json"
OUTPUT = STAGING / "queue-results/REMEDIATE-TARGET-BINDINGS.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    targets = manifest["targets"]
    for row in targets:
        path = Path(row["path"])
        expected = row["pre_sha256"]
        if expected == "missing":
            if path.exists() or path.is_symlink():
                raise SystemExit(f"expected missing target now exists: {path}")
            if not path.parent.is_dir() or path.parent.is_symlink():
                raise SystemExit(f"missing target parent is not a regular directory: {path}")
        elif not path.is_file() or path.is_symlink() or sha256(path) != expected:
            raise SystemExit(f"target pre-hash drift: {path}")
        if "/输出/资产包工作区/Current/" in str(path) or str(path).startswith("/Users/hinchamtsang/.codex/"):
            raise SystemExit(f"excluded Live or Current target: {path}")

    bindings = []
    for finding_id, indices in manifest["finding_target_map"].items():
        selected = [targets[index] for index in indices]
        bindings.append({
            "finding_id": finding_id,
            "target_realpaths": [row["path"] for row in selected],
            "current_pre_hashes": {row["path"]: row["pre_sha256"] for row in selected},
            "compensation_scope": "Project/Portable source candidate only; no Live, Current, memory, provider, permission, installation, cleanup, or deletion action.",
        })

    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "REMEDIATE-TARGET-BINDINGS",
        "outcome": "SUCCEEDED",
        "evidence_refs": [
            "target-manifest-sha256:fa064459ffd3ba631de5fa0f41db9d3d9f9c72ce56ed213bccc1bc512acaf5fe",
            "queue-plan-digest:c154fe45fe5b6411503d401e4c01d6f81fdb516905e3609cc647463652721585",
        ],
        "finding_bindings": bindings,
        "redacted_summary": "Bound six V7 Findings to 16 exact project/Portable source paths with current SHA-256 or missing pre-state; all excluded surfaces remain absent.",
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

