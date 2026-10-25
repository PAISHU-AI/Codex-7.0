#!/usr/bin/env python3
"""Build the one-writer V3 Queue target binding."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


STAGING = Path(__file__).resolve().parent
MANIFEST = STAGING / "V7-ATOMIC-EXACT-PREPOST-MANIFEST-v3.json"
OUTPUT = STAGING / "v3-results/REMEDIATE-TARGET-BINDINGS.json"
WRITER = "G02-V7-ATOMIC-IMPLEMENTATION-V3"
PLAN_DIGEST = "18a94c28f2f69a81a0afb870674d779b2c5baa9f9e475d1af93530edfe32b1a2"
MANIFEST_DIGEST = "68269831cc86ec4615e8845fdc6b16658ffce4efeb0ee7116e63396f35ba4afe"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows = data["targets"]
    if len(rows) != 16 or {row["writer_finding_id"] for row in rows} != {WRITER}:
        raise SystemExit("atomic target ownership mismatch")
    if sha256(MANIFEST) != MANIFEST_DIGEST:
        raise SystemExit("manifest digest drift")
    targets: list[str] = []
    prehashes: dict[str, str] = {}
    for row in rows:
        target = Path(row["target_realpath"])
        payload = Path(row["payload_path"])
        expected = row["source_pre_sha256"]
        if expected == "missing":
            if target.exists() or target.is_symlink():
                raise SystemExit(f"expected missing target exists: {target}")
        elif not target.is_file() or target.is_symlink() or sha256(target) != expected:
            raise SystemExit(f"target pre-hash drift: {target}")
        if not payload.is_file() or payload.is_symlink() or sha256(payload) != row["candidate_post_sha256"]:
            raise SystemExit(f"payload post-hash drift: {payload}")
        targets.append(str(target))
        prehashes[str(target)] = expected
    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "REMEDIATE-TARGET-BINDINGS",
        "outcome": "SUCCEEDED",
        "evidence_refs": [
            "queue-plan-digest:" + PLAN_DIGEST,
            "atomic-prepost-manifest-sha256:" + MANIFEST_DIGEST,
            "payload-v3-validator:pass",
        ],
        "finding_bindings": [
            {
                "finding_id": WRITER,
                "target_realpaths": targets,
                "current_pre_hashes": prehashes,
                "compensation_scope": "One root-owned atomic project/Portable source transaction; hold existing pre-images only in transaction-local memory and remove only newly created files if that transaction fails before commit. No persistent backup or rollback package.",
            }
        ],
        "redacted_summary": "Bound one approval-required V3 implementation Finding to 16 unique targets with complete current pre-hashes and staged post-hashes. Six diagnostic Findings remain manual-only and own no target.",
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
