#!/usr/bin/env python3
"""Create the final exact-path artifact index for the waiting transaction."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
TRANSACTION = HERE.parent


def sha_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def tree_digest(root: Path) -> str:
    rows: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        mode = oct(stat.S_IMODE(path.lstat().st_mode))
        if path.is_symlink():
            rows.append({"path": rel, "type": "symlink", "mode": mode, "target": os.readlink(path)})
        elif path.is_file():
            rows.append({"path": rel, "type": "file", "mode": mode, "sha256": sha_file(path)})
        elif path.is_dir():
            rows.append({"path": rel, "type": "directory", "mode": mode})
    return sha_bytes((json.dumps(rows, sort_keys=True, separators=(",", ":")) + "\n").encode())


def file_binding(relative: str) -> dict[str, str]:
    path = TRANSACTION / relative
    return {"path": str(path.resolve(strict=True)), "sha256": sha_file(path)}


def main() -> int:
    candidate_root = TRANSACTION / "candidate/staging-tree"
    candidate_hash = tree_digest(candidate_root)
    shadow = json.loads((TRANSACTION / "shadow-report.json").read_text(encoding="utf-8"))
    if candidate_hash != shadow["candidate"]["staging_tree_sha256"]:
        raise RuntimeError("candidate staging tree drift")
    body = {
        "schema": "paishu-ceo-agent/evolution-artifact-index-v1",
        "transaction_id": "0e740c82-e14e-428d-8a7b-a3ba88c470f9",
        "run_id": "646f5583-8794-41c2-a368-f43129fc1962",
        "state": "WAITING_APPROVAL",
        "transaction_root": str(TRANSACTION.resolve()),
        "artifacts": {
            "frozen_eval": file_binding("frozen-eval/evaluation-manifest.json"),
            "candidate_staging_tree": {"path": str(candidate_root.resolve()), "sha256": candidate_hash, "digest_kind": "deterministic-tree-v1"},
            "shadow_report": file_binding("shadow-report.json"),
            "approval_packet": file_binding("approval/WAITING_APPROVAL.json"),
            "memory_diff_audit": file_binding("memory-audit/memory-diff-audit.json"),
            "memory_union_plan": file_binding("memory-audit/memory-union-plan.json"),
            "zero_mutation_report": file_binding("evidence/zero-canonical-mutation-report.json"),
            "lineage_contamination_audit": file_binding("evidence/lineage-contamination-audit.json"),
            "deterministic_test_report": file_binding("evidence/deterministic-test-report.json"),
            "run_packet": file_binding("run-packet.json"),
            "run_packet_validation": file_binding("evidence/run-packet-validation.json"),
        },
        "canonical_mutation_performed": False,
        "same_class_skill_invoked": False,
        "another_ceo_agent_spawned": False,
    }
    body["index_digest"] = sha_bytes(
        (json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode()
    )
    output = HERE / "artifact-index.json"
    if output.exists():
        raise RuntimeError("refusing to overwrite artifact index")
    output.write_text(json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (HERE / "artifact-index.SHA256.txt").write_text(sha_file(output) + "  artifact-index.json\n", encoding="utf-8")
    print(json.dumps({"index_digest": body["index_digest"], "sha256": sha_file(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
