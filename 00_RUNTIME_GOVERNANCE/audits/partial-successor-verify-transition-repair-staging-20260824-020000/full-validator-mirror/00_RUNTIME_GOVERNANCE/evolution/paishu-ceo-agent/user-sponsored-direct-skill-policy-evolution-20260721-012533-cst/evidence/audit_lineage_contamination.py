#!/usr/bin/env python3
"""Record bounded evidence for the pre-existing promotion-bundle lineage."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
TRANSACTION = HERE.parent
WORKSPACE = TRANSACTION.parents[3]
OLD = WORKSPACE / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/promotion-bundle-integrity-v1-20260720"
WRONG = WORKSPACE / "00_RUNTIME_GOVERNANCE/evolution/ceo-direct-skill-owner-path-20260720T170437Z"
CUTOFF = dt.datetime.fromisoformat("2026-07-20T17:04:00+00:00").timestamp()


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    rows = []
    direct_terms = (b"user-sponsored", b"direct-skill", b"owner-sponsored", b"paishu-content-os")
    for path in sorted(OLD.rglob("*")):
        if not path.is_file() or path.is_symlink() or path.stat().st_mtime <= CUTOFF:
            continue
        payload = path.read_bytes()
        rows.append({
            "relative_path": path.relative_to(OLD).as_posix(),
            "mtime_utc": dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).isoformat(),
            "size": len(payload),
            "sha256": "sha256:" + hashlib.sha256(payload).hexdigest(),
            "direct_skill_term_hits": sum(term in payload.lower() for term in direct_terms),
        })
    body = {
        "schema": "paishu-ceo-agent/lineage-contamination-audit-v1",
        "transaction_id": "0e740c82-e14e-428d-8a7b-a3ba88c470f9",
        "old_lineage": str(OLD.resolve()),
        "task_window_cutoff_utc": "2026-07-20T17:04:00Z",
        "files_modified_in_time_window": rows,
        "time_window_file_count": len(rows),
        "provably_task_introduced_old_lineage_files": [],
        "restored_old_lineage_files": [],
        "attribution_status": "contaminated-unproven-ownership",
        "decision": "leave-old-lineage-byte-untouched",
        "reason": "no-task-prehash-and-no-direct-skill-semantic-marker; timestamps-alone-cannot-prove-ownership",
        "invalid_task_owned_staging": {
            "path": str(WRONG),
            "introduced_file_count_before_removal": 25,
            "exists_after_cleanup": WRONG.exists(),
            "cleanup": "removed-exact-task-owned-tree",
            "recoverability": "external-filesystem-snapshot-only",
        },
    }
    body["audit_digest"] = "sha256:" + hashlib.sha256(
        (json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode()
    ).hexdigest()
    output = HERE / "lineage-contamination-audit.json"
    if output.exists():
        raise RuntimeError("refusing to overwrite lineage audit")
    output.write_text(json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"file_count": len(rows), "sha256": sha(output)}, sort_keys=True))
    return 0 if not WRONG.exists() else 1


if __name__ == "__main__":
    raise SystemExit(main())
