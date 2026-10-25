#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from current_package_contract import CURRENT_DELIVERY_DIR, PACKAGE_NAME


PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_EVIDENCE = PROJECT / "docs/memory/evidence/index.jsonl"
DEFAULT_INVALIDATIONS = PROJECT / "docs/memory/invalidations.jsonl"
SHA_RE = re.compile(r"^sha256:([a-fA-F0-9]{64})$")
VOLATILE_GENERATED_EVIDENCE_SOURCES = {
    "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit project evidence JSONL files.")
    parser.add_argument("--evidence", default=str(DEFAULT_EVIDENCE))
    parser.add_argument("--invalidations", default=str(DEFAULT_INVALIDATIONS))
    return parser.parse_args()


def read_jsonl(path: Path) -> tuple[list[dict], list[dict]]:
    records: list[dict] = []
    errors: list[dict] = []
    if not path.exists():
        errors.append({"severity": "error", "file": str(path), "error": "missing"})
        return records, errors
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except Exception as exc:  # noqa: BLE001
            errors.append({"severity": "error", "file": str(path), "line": lineno, "error": str(exc)})
            continue
        record["_line"] = lineno
        records.append(record)
    return records, errors


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def invalidation_evidence_exists(source: str) -> bool:
    """Return whether an invalidation evidence handle resolves in the project.

    Historical invalidations may refer to the former root-level Current
    artifacts or to paths inside the expanded Current directory. The current
    delivery contract publishes root-level sidecars under 输出/资产包 and
    keeps package-internal files inside the Current ZIP only.
    """
    source_path = Path(source)
    candidates = [source_path if source_path.is_absolute() else PROJECT / source_path]
    if not source_path.is_absolute() and source_path.parts and source_path.parts[0].startswith(PACKAGE_NAME):
        candidates.append(PROJECT / CURRENT_DELIVERY_DIR / source_path.name)
    legacy_current_prefix = ("输出", "资产包", "Current")
    if (
        not source_path.is_absolute()
        and source_path.parts[:3] == legacy_current_prefix
        and source_path.name == f"{PACKAGE_NAME}.zip"
    ):
        candidates.append(PROJECT / CURRENT_DELIVERY_DIR / source_path.name)
    if any(path.exists() for path in candidates):
        return True

    if (
        not source_path.is_absolute()
        and len(source_path.parts) > 1
        and source_path.parts[0] == PACKAGE_NAME
    ):
        archive = PROJECT / CURRENT_DELIVERY_DIR / f"{PACKAGE_NAME}.zip"
        if not archive.is_file():
            return False
        try:
            with zipfile.ZipFile(archive) as bundle:
                return source_path.as_posix() in set(bundle.namelist())
        except zipfile.BadZipFile:
            return False
    return False


def audit_evidence(records: list[dict], invalidated_targets: set[str]) -> list[dict]:
    findings: list[dict] = []
    seen: set[str] = set()
    required = {"id", "captured_at", "source", "source_hash", "summary", "linked_ids", "sensitivity"}
    for record in records:
        record_id = str(record.get("id", ""))
        missing = sorted(required - set(record))
        if missing:
            findings.append({"severity": "error", "id": record_id, "line": record.get("_line"), "error": "missing fields", "fields": missing})
        if not record_id:
            findings.append({"severity": "error", "line": record.get("_line"), "error": "missing id"})
        elif record_id in seen:
            findings.append({"severity": "error", "id": record_id, "line": record.get("_line"), "error": "duplicate id"})
        seen.add(record_id)

        source = str(record.get("source", ""))
        # Invalidated rows are append-only history. Validate their ledger shape,
        # but never stat, hash, or reclassify a deliberately retired source.
        if record_id in invalidated_targets:
            continue
        if not source:
            findings.append({"severity": "error", "id": record_id, "line": record.get("_line"), "error": "active source is empty"})
            continue
        source_path = Path(source)
        if source_path.is_absolute():
            findings.append({"severity": "error", "id": record_id, "source": source, "error": "active source must be project-relative"})
            continue
        normalized_source = source_path.as_posix()
        if normalized_source in VOLATILE_GENERATED_EVIDENCE_SOURCES:
            findings.append({
                "severity": "error",
                "id": record_id,
                "source": source,
                "error": "active source is a volatile generated projection; bind a content-addressed contract or frozen audit artifact",
            })
            continue
        expected = str(record.get("source_hash", ""))
        if not SHA_RE.fullmatch(expected):
            findings.append({"severity": "error", "id": record_id, "source": source, "error": "active source_hash must be sha256"})
            continue
        resolved_source = PROJECT / source_path
        if not resolved_source.exists():
            findings.append({"severity": "error", "id": record_id, "source": source, "error": "active source missing"})
        elif sha256(resolved_source) != expected:
            findings.append({"severity": "error", "id": record_id, "source": source, "error": "source hash mismatch"})
    return findings


def audit_invalidations(records: list[dict], evidence_ids: set[str]) -> list[dict]:
    findings: list[dict] = []
    seen: set[str] = set()
    required = {"id", "invalidated_at", "target_id", "reason", "evidence"}
    for record in records:
        record_id = str(record.get("id", ""))
        missing = sorted(required - set(record))
        if missing:
            findings.append({"severity": "error", "id": record_id, "line": record.get("_line"), "error": "missing fields", "fields": missing})
        if record_id in seen:
            findings.append({"severity": "error", "id": record_id, "line": record.get("_line"), "error": "duplicate id"})
        seen.add(record_id)
        target_id = str(record.get("target_id", ""))
        if target_id and target_id not in evidence_ids:
            findings.append({"severity": "warning", "id": record_id, "target_id": target_id, "error": "target not in current evidence file"})
        if "superseded_by" in record:
            findings.append({"severity": "error", "id": record_id, "error": "retired field superseded_by; use replacement_id"})
        replacement_id = str(record.get("replacement_id", ""))
        if replacement_id and replacement_id not in evidence_ids:
            findings.append({"severity": "error", "id": record_id, "replacement_id": replacement_id, "error": "replacement not in current evidence file"})
        evidence = record.get("evidence")
        if evidence is not None and (not isinstance(evidence, list) or not evidence):
            findings.append({"severity": "error", "id": record_id, "error": "evidence must be a non-empty list"})
        for source in evidence if isinstance(evidence, list) else []:
            if not invalidation_evidence_exists(str(source)):
                findings.append({"severity": "error", "id": record_id, "source": source, "error": "invalidation evidence missing"})
    return findings


def main() -> int:
    args = parse_args()
    evidence_path = Path(args.evidence)
    invalidations_path = Path(args.invalidations)
    evidence, evidence_errors = read_jsonl(evidence_path)
    invalidations, invalidation_errors = read_jsonl(invalidations_path)
    evidence_ids = {str(item.get("id", "")) for item in evidence}
    invalidated_targets = {str(item.get("target_id", "")) for item in invalidations}
    findings = evidence_errors + invalidation_errors
    findings.extend(audit_invalidations(invalidations, evidence_ids))
    findings.extend(audit_evidence(evidence, invalidated_targets))
    error_count = sum(1 for finding in findings if finding["severity"] == "error")
    warning_count = sum(1 for finding in findings if finding["severity"] == "warning")
    result = {
        "ok": error_count == 0,
        "evidence_file": str(evidence_path),
        "invalidations_file": str(invalidations_path),
        "evidence_records": len(evidence),
        "invalidation_records": len(invalidations),
        "error_count": error_count,
        "warning_count": warning_count,
        "findings": findings,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if error_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
