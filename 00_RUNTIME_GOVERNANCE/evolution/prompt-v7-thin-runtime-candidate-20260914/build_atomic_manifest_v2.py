#!/usr/bin/env python3
"""Freeze one-writer pre/post hashes for all 16 staged V7 payloads."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
STAGING = Path(__file__).resolve().parent
SOURCE = STAGING / "V7-EXACT-TARGET-PREHASH-MANIFEST.json"
PAYLOAD = STAGING / "payload-v2"
OUTPUT = STAGING / "V7-ATOMIC-EXACT-PREPOST-MANIFEST-v2.json"
WRITER = "G02-V7-ATOMIC-IMPLEMENTATION"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    rows = []
    for target in source["targets"]:
        actual = Path(target["path"])
        relative = actual.relative_to(PROJECT)
        payload = PAYLOAD / relative
        if not payload.is_file() or payload.is_symlink():
            raise SystemExit(f"payload missing: {relative}")
        expected = target["pre_sha256"]
        if expected == "missing":
            if actual.exists() or actual.is_symlink():
                raise SystemExit(f"expected missing target exists: {relative}")
            compensation = "If the atomic transaction fails after creation, remove only this newly created file before releasing the transaction lock."
        else:
            if not actual.is_file() or actual.is_symlink() or sha256(actual) != expected:
                raise SystemExit(f"source pre-hash drift: {relative}")
            compensation = "Hold the verified pre-image in transaction-local memory and restore it atomically only if the same transaction fails before commit."
        rows.append({
            "target_realpath": str(actual),
            "source_pre_sha256": expected,
            "payload_path": str(payload),
            "candidate_post_sha256": sha256(payload),
            "writer_finding_id": WRITER,
            "writer_owner": "rule-governor",
            "behavior_reason": "Part of the single V7 prompt, manifest, validator, or compact-bootstrap source cutover.",
            "transaction_local_compensation": compensation,
        })
    manifest = {
        "schema_version": "paishu-prompt-v7/atomic-exact-prepost-manifest-v2",
        "queue_id": "queue-22f09843e55cef72a37e565c",
        "run_id": "run-20260914-v7-prompt-migration-successor",
        "audit_id": "audit-20260914-055000",
        "writer_finding_id": WRITER,
        "writer_owner": "rule-governor",
        "target_count": len(rows),
        "unique_writer_per_target": True,
        "cross_finding_target_overlap": 0,
        "payload_complete": len(rows) == 16,
        "mutation_authority": False,
        "transaction_model": "validate-all-prestates -> stage-all-bytes -> atomic-per-file-replace -> validate-all-poststates -> commit; restore only transaction-local pre-images on failure",
        "targets": rows,
        "excluded_surfaces": ["Live", "Current", "Host memory", "installed Skills", "permissions", "providers", "cleanup", "deletion outside transaction-local compensation"],
    }
    OUTPUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

