#!/usr/bin/env python3
"""Build the one-writer Queue target binding from the atomic V7 manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


STAGING = Path(__file__).resolve().parent
MANIFEST = STAGING / "V7-ATOMIC-EXACT-PREPOST-MANIFEST-v2.json"
OUTPUT = STAGING / "successor-results/REMEDIATE-TARGET-BINDINGS.json"
WRITER = "G02-V7-ATOMIC-IMPLEMENTATION"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows = manifest["targets"]
    if len(rows) != 16 or {row["writer_finding_id"] for row in rows} != {WRITER}:
        raise SystemExit("atomic writer or target count mismatch")
    prehashes = {}
    targets = []
    for row in rows:
        target = Path(row["target_realpath"])
        payload = Path(row["payload_path"])
        expected = row["source_pre_sha256"]
        if expected == "missing":
            if target.exists() or target.is_symlink():
                raise SystemExit(f"target expected missing: {target}")
        elif not target.is_file() or target.is_symlink() or sha256(target) != expected:
            raise SystemExit(f"pre-hash drift: {target}")
        if not payload.is_file() or payload.is_symlink() or sha256(payload) != row["candidate_post_sha256"]:
            raise SystemExit(f"payload drift: {payload}")
        targets.append(str(target))
        prehashes[str(target)] = expected
    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "REMEDIATE-TARGET-BINDINGS",
        "outcome": "SUCCEEDED",
        "evidence_refs": [
            "queue-plan-digest:430040bfab8fa59c6a5e22f0ea25525d271ec65bf4105708ed966db1a0b7a8e7",
            "atomic-prepost-manifest-sha256:852064e6bbe6cc0578f945e855735639af3f00d6191d9151877ba7cccc2aa2c4"
        ],
        "finding_bindings": [{
            "finding_id": WRITER,
            "target_realpaths": targets,
            "current_pre_hashes": prehashes,
            "compensation_scope": "One atomic project/Portable source transaction; hold existing pre-images only in transaction-local memory and remove only newly created files if that same transaction fails before commit. No persistent backup or rollback package.",
        }],
        "redacted_summary": "Bound one approval-required atomic implementation Finding to 16 unique targets with complete current pre-hashes; six diagnostic Findings remain manual-only and own no writer targets.",
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

