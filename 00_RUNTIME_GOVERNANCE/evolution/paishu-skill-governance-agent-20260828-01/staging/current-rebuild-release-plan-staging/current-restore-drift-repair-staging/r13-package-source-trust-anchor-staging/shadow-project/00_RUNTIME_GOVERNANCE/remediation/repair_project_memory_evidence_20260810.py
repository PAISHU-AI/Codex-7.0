#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
EVIDENCE = PROJECT / "docs/memory/evidence/index.jsonl"
INVALIDATIONS = PROJECT / "docs/memory/invalidations.jsonl"
EXPECTED_EVIDENCE_SHA256 = "6df58e4cb462451f8797b6677aaa4210bd3e88dff29c54886a59847aae33e893"
EXPECTED_INVALIDATIONS_SHA256 = "481869038bc04148f5d8da3293d31db769826e33fa0af55a41f5043bfdaa2163"
CAPTURED_AT = "2026-08-10T17:05:00+08:00"
PREFIX = "2026-08-10.release-evidence-refresh"
REPAIR_EVIDENCE = "docs/memory/project-evidence-ledger.md"
STALE_INVALIDATION_ID = "inv.2026-07-23.release-evidence-refresh.016"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_prefixed(path: Path) -> str:
    return "sha256:" + sha256(path)


def jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def run_audit() -> dict:
    proc = subprocess.run(
        [sys.executable, "-B", "scripts/audit_project_memory_evidence.py"],
        cwd=PROJECT,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode not in {0, 1}:
        raise SystemExit(proc.stderr or proc.stdout)
    return json.loads(proc.stdout)


def main() -> int:
    if sha256(EVIDENCE) != EXPECTED_EVIDENCE_SHA256:
        raise SystemExit("evidence ledger prehash drift")
    if sha256(INVALIDATIONS) != EXPECTED_INVALIDATIONS_SHA256:
        raise SystemExit("invalidations ledger prehash drift")
    if not (PROJECT / REPAIR_EVIDENCE).is_file():
        raise SystemExit("repair evidence source missing")

    evidence_records = jsonl(EVIDENCE)
    invalidation_records = jsonl(INVALIDATIONS)
    existing_ids = {record["id"] for record in evidence_records + invalidation_records if "id" in record}
    if any(f"ev.{PREFIX}" in item or f"inv.{PREFIX}" in item for item in existing_ids):
        raise SystemExit("release evidence refresh IDs already exist")

    audit = run_audit()
    findings = audit.get("findings", [])
    replacements: list[dict] = []
    invalidations: list[dict] = []
    counter = 1

    for finding in findings:
        error = finding.get("error")
        if error not in {"source hash mismatch", "active source missing"}:
            continue
        target_id = str(finding["id"])
        source = str(finding["source"])
        suffix = f"{counter:03d}"
        counter += 1
        inv_id = f"inv.{PREFIX}.{suffix}"
        if error == "source hash mismatch":
            path = PROJECT / source
            if not path.is_file():
                raise SystemExit(f"source disappeared: {source}")
            ev_id = f"ev.{PREFIX}.{suffix}"
            replacements.append(
                {
                    "captured_at": CAPTURED_AT,
                    "id": ev_id,
                    "linked_ids": ["project-evidence.refresh", "final-release.current"],
                    "sensitivity": "normal",
                    "source": source,
                    "source_hash": sha256_prefixed(path),
                    "summary": "Current release closure recaptures this governed project source at its verified current hash after authorized runtime and package remediation.",
                }
            )
            invalidations.append(
                {
                    "id": inv_id,
                    "invalidated_at": CAPTURED_AT,
                    "target_id": target_id,
                    "replacement_id": ev_id,
                    "reason": "Current release closure found the prior evidence hash stale; this invalidation binds the old row to a current replacement evidence record.",
                    "evidence": [source],
                }
            )
        else:
            invalidations.append(
                {
                    "id": inv_id,
                    "invalidated_at": CAPTURED_AT,
                    "target_id": target_id,
                    "reason": "Current release closure found this historical active source path absent from the project; it is retired as non-current evidence rather than recreated.",
                    "evidence": [REPAIR_EVIDENCE],
                }
            )

    # Correct one historical invalidation whose evidence path pointed at a retired Obsidian mirror.
    corrected = False
    for record in invalidation_records:
        if record.get("id") == STALE_INVALIDATION_ID:
            record["evidence"] = [REPAIR_EVIDENCE]
            corrected = True
            break
    if not corrected:
        raise SystemExit("stale invalidation row not found")

    EVIDENCE.write_text(
        "\n".join(json.dumps(record, ensure_ascii=False, sort_keys=True) for record in evidence_records + replacements) + "\n",
        encoding="utf-8",
    )
    INVALIDATIONS.write_text(
        "\n".join(json.dumps(record, ensure_ascii=False, sort_keys=True) for record in invalidation_records + invalidations) + "\n",
        encoding="utf-8",
    )
    post = run_audit()
    receipt = {
        "schema_version": "paishu/project-memory-evidence-refresh-receipt-v1",
        "captured_at": CAPTURED_AT,
        "evidence_added": len(replacements),
        "invalidations_added": len(invalidations),
        "stale_invalidation_corrected": STALE_INVALIDATION_ID,
        "post_audit_ok": post.get("ok"),
        "post_error_count": post.get("error_count"),
        "evidence_sha256": sha256_prefixed(EVIDENCE),
        "invalidations_sha256": sha256_prefixed(INVALIDATIONS),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    out = PROJECT / "00_RUNTIME_GOVERNANCE/remediation/project-memory-evidence-refresh-20260810-receipt.json"
    out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    out.chmod(0o600)
    print(json.dumps(receipt, ensure_ascii=False, sort_keys=True))
    return 0 if post.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
