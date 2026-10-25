#!/usr/bin/env python3
"""Lane 3 project evidence hash refresh helper.

Default mode is dry-run.  The helper consumes the current project evidence audit,
plans append-only replacement evidence records and invalidations for active
source-hash mismatches, and emits no source bodies.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any


PLAN_SCHEMA = "paishu-global-release/lane3-evidence-refresh-plan-v1"
RESULT_SCHEMA = "paishu-global-release/lane3-evidence-refresh-result-v1"
SHA_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
CAPTURED_AT = "2026-08-13T05:08:00+08:00"
PREFIX = "2026-08-13.global-release-green-evidence-refresh"


class EvidenceRefreshError(RuntimeError):
    pass


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise EvidenceRefreshError(f"cannot read JSON: {path}") from exc


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise EvidenceRefreshError(f"cannot read JSONL: {path}") from exc
    for lineno, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise EvidenceRefreshError(f"invalid JSONL at {path}:{lineno}") from exc
        records.append(record)
    return records


def safe_project_relative(value: str) -> str:
    path = Path(value)
    if not value or path.is_absolute() or ".." in path.parts or ".git" in path.parts:
        raise EvidenceRefreshError(f"unsafe project-relative source: {value}")
    return path.as_posix()


def build_plan(project: Path, audit_path: Path, evidence_path: Path, invalidations_path: Path) -> dict[str, Any]:
    audit = read_json(audit_path)
    if not isinstance(audit, dict) or audit.get("ok") is not False:
        raise EvidenceRefreshError("audit must be a failing evidence audit")
    findings = [
        finding for finding in audit.get("findings", [])
        if finding.get("severity") == "error" and finding.get("error") == "source hash mismatch"
    ]
    if not findings:
        raise EvidenceRefreshError("no source hash mismatch findings")
    evidence_records = read_jsonl(evidence_path)
    invalidation_records = read_jsonl(invalidations_path)
    existing_ids = {
        str(record.get("id", ""))
        for record in evidence_records + invalidation_records
        if record.get("id")
    }
    entries: list[dict[str, Any]] = []
    for index, finding in enumerate(findings, start=1):
        target_id = str(finding.get("id", ""))
        source = safe_project_relative(str(finding.get("source", "")))
        source_path = project / source
        if not source_path.is_file() or source_path.is_symlink():
            raise EvidenceRefreshError(f"source unavailable or unsafe: {source}")
        ev_id = f"ev.{PREFIX}.{index:03d}"
        inv_id = f"inv.{PREFIX}.{index:03d}"
        if ev_id in existing_ids or inv_id in existing_ids:
            raise EvidenceRefreshError(f"planned id collision: {index:03d}")
        entries.append(
            {
                "target_id": target_id,
                "source": source,
                "current_source_hash": sha256_file(source_path),
                "new_evidence_id": ev_id,
                "new_invalidation_id": inv_id,
            }
        )
    body = {
        "schema_version": PLAN_SCHEMA,
        "operation": "PLAN",
        "captured_at": CAPTURED_AT,
        "project_root": str(project),
        "audit_path": str(audit_path),
        "audit_sha256": sha256_file(audit_path),
        "evidence_path": str(evidence_path),
        "evidence_pre_sha256": sha256_file(evidence_path),
        "invalidations_path": str(invalidations_path),
        "invalidations_pre_sha256": sha256_file(invalidations_path),
        "entry_count": len(entries),
        "entries": entries,
        "mutation_contract": {
            "mutation_authority": "none_in_plan_or_dry_run; apply_requires_user_A2_and_expected_plan_sha256",
            "append_only": True,
            "edit_existing_records": False,
            "source_bodies_emitted": False,
            "delete_allowed": False,
            "provider_action_allowed": False,
            "queue_mutation_allowed": False,
            "current_rebuild_allowed": False,
        },
    }
    plan_sha = sha256_bytes(canonical_json(body))
    return {**body, "plan_sha256": plan_sha, "plan_id": "lane3-evidence-" + plan_sha[7:23]}


def evidence_record(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "authority_scope": "project",
        "captured_at": CAPTURED_AT,
        "created_at": CAPTURED_AT,
        "freshness_status": "current",
        "id": entry["new_evidence_id"],
        "last_verified_at": CAPTURED_AT,
        "linked_ids": ["global-release-green-20260813", "project-memory-evidence.refresh"],
        "sensitivity": "normal",
        "source": entry["source"],
        "source_hash": entry["current_source_hash"],
        "summary": "Global release green remediation recaptures this governed project source at its verified current hash after authorized runtime and memory settlement.",
        "supersedes": [entry["target_id"]],
        "updated_at": CAPTURED_AT,
    }


def invalidation_record(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "evidence": [entry["source"]],
        "id": entry["new_invalidation_id"],
        "invalidated_at": CAPTURED_AT,
        "reason": "Global release green remediation found the prior evidence source hash stale and binds it to a current replacement evidence record.",
        "replacement_id": entry["new_evidence_id"],
        "target_id": entry["target_id"],
    }


def write_json_exclusive(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    try:
        fd = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise EvidenceRefreshError(f"refusing to overwrite output: {path}") from exc
    with os.fdopen(fd, "wb") as handle:
        handle.write(canonical_json(payload))


def apply_plan(plan: dict[str, Any], expected_plan_sha256: str) -> dict[str, Any]:
    if plan.get("plan_sha256") != expected_plan_sha256:
        raise EvidenceRefreshError("expected plan hash mismatch")
    evidence_path = Path(plan["evidence_path"])
    invalidations_path = Path(plan["invalidations_path"])
    if sha256_file(evidence_path) != plan["evidence_pre_sha256"]:
        raise EvidenceRefreshError("evidence prehash drift")
    if sha256_file(invalidations_path) != plan["invalidations_pre_sha256"]:
        raise EvidenceRefreshError("invalidations prehash drift")
    for entry in plan["entries"]:
        if not SHA_RE.fullmatch(entry["current_source_hash"]):
            raise EvidenceRefreshError("entry source hash invalid")
        if sha256_file(Path(plan["project_root"]) / entry["source"]) != entry["current_source_hash"]:
            raise EvidenceRefreshError(f"source hash drift: {entry['source']}")
    evidence_lines = evidence_path.read_text(encoding="utf-8").splitlines()
    invalidation_lines = invalidations_path.read_text(encoding="utf-8").splitlines()
    evidence_additions = [canonical_json(evidence_record(entry)).decode("utf-8").rstrip("\n") for entry in plan["entries"]]
    invalidation_additions = [canonical_json(invalidation_record(entry)).decode("utf-8").rstrip("\n") for entry in plan["entries"]]
    evidence_path.write_text("\n".join(evidence_lines + evidence_additions) + "\n", encoding="utf-8")
    invalidations_path.write_text("\n".join(invalidation_lines + invalidation_additions) + "\n", encoding="utf-8")
    return {
        "evidence_added": len(evidence_additions),
        "invalidations_added": len(invalidation_additions),
        "evidence_post_sha256": sha256_file(evidence_path),
        "invalidations_post_sha256": sha256_file(invalidations_path),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", required=True)
    parser.add_argument("--evidence", default="docs/memory/evidence/index.jsonl")
    parser.add_argument("--invalidations", default="docs/memory/invalidations.jsonl")
    parser.add_argument("--plan-output")
    parser.add_argument("--result-output")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--expected-plan-sha256")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    project = Path(__file__).resolve().parents[3]
    plan = build_plan(project, (project / args.audit).resolve(strict=True), project / args.evidence, project / args.invalidations)
    if args.plan_output:
        write_json_exclusive(project / args.plan_output, plan)
    result: dict[str, Any] = {
        "schema_version": RESULT_SCHEMA,
        "operation": "apply" if args.apply else "dry-run",
        "plan_id": plan["plan_id"],
        "plan_sha256": plan["plan_sha256"],
        "entry_count": plan["entry_count"],
        "mutation_performed": False,
        "source_bodies_emitted": False,
    }
    if args.apply:
        if not args.expected_plan_sha256:
            raise EvidenceRefreshError("apply requires --expected-plan-sha256")
        result.update(apply_plan(plan, args.expected_plan_sha256))
        result["mutation_performed"] = True
    if args.result_output:
        write_json_exclusive(project / args.result_output, result)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except EvidenceRefreshError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, sort_keys=True), file=os.sys.stderr)
        raise SystemExit(2)
