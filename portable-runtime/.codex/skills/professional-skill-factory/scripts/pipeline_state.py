#!/usr/bin/env python3
"""Deterministic state writer/verifier for the factory's long-source multi-Skill path."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from datetime import datetime, timezone


STATE_SCHEMA = "paishu-skill-distillation-state-v1"
RECEIPT_SCHEMA = "paishu-skill-distillation-transition-receipt-v1"
STAGES = ("intake", "overview", "extract", "verify", "construct", "link", "test", "candidate-delivery", "complete")
STATUSES = ("pending", "in_progress", "waiting_input", "blocked", "complete", "invalidated")
SOURCE_KINDS = ("book", "course", "video-transcript", "podcast-transcript", "document-set", "repository")
ATOMIC_EVIDENCE = {
    "method": "same-directory-temp+fsync+os.replace+directory-fsync",
    "same_directory_temp": True,
    "file_fsync": True,
    "os_replace": True,
    "directory_fsync": True,
}


def canonical_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def require_sha256(value: str, field: str) -> str:
    normalized = value.lower()
    if len(normalized) != 64 or any(ch not in "0123456789abcdef" for ch in normalized):
        raise ValueError(f"{field} must be a lowercase 64-character SHA-256")
    return normalized


def atomic_write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temp = Path(temp_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(canonical_bytes(payload))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if temp.exists():
            temp.unlink()


def load_json(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object: {path}")
    return payload


def resolve_inside(output_root: Path, relative: str) -> Path:
    candidate = (output_root / relative).resolve(strict=True)
    candidate.relative_to(output_root)
    if not candidate.is_file():
        raise ValueError(f"artifact is not a file: {relative}")
    return candidate


def artifact_records(output_root: Path, stage: str, relative_paths: list[str]) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    for relative in sorted(set(relative_paths)):
        if Path(relative).is_absolute() or relative.startswith("../"):
            raise ValueError(f"artifact path must be relative: {relative}")
        path = resolve_inside(output_root, relative)
        records.append({"path": relative, "stage": stage, "sha256": sha256_file(path)})
    return records


def validate_state_shape(state: dict[str, object]) -> None:
    required = {
        "schema", "state_version", "source_fingerprint", "output_root_realpath", "workflow_sha256",
        "rules_digest", "current_stage", "stage_status", "completed_artifacts", "pending_decisions",
        "next_action", "transition_seq", "latest_receipt_id", "updated_at", "mutation_authority",
    }
    if set(state) != required:
        raise ValueError(f"state fields mismatch: missing={sorted(required - set(state))} extra={sorted(set(state) - required)}")
    if state["schema"] != STATE_SCHEMA or state["state_version"] != 1 or state["mutation_authority"] is not False:
        raise ValueError("state schema/version/authority mismatch")
    if state["current_stage"] not in STAGES or state["stage_status"] not in STATUSES:
        raise ValueError("invalid stage or status")
    require_sha256(str(state["workflow_sha256"]), "workflow_sha256")
    require_sha256(str(state["rules_digest"]), "rules_digest")
    fingerprint = state["source_fingerprint"]
    if not isinstance(fingerprint, dict) or set(fingerprint) != {"source_id", "source_kind", "source_realpath", "sha256"}:
        raise ValueError("source_fingerprint fields mismatch")
    if fingerprint["source_kind"] not in SOURCE_KINDS:
        raise ValueError("invalid source_kind")
    require_sha256(str(fingerprint["sha256"]), "source_fingerprint.sha256")
    if not isinstance(state["transition_seq"], int) or state["transition_seq"] < 0:
        raise ValueError("transition_seq must be a non-negative integer")
    if state["latest_receipt_id"] != f"{state['transition_seq']:06d}-{state['current_stage']}":
        raise ValueError("latest_receipt_id does not match state sequence/stage")
    artifacts = state["completed_artifacts"]
    if not isinstance(artifacts, list):
        raise ValueError("completed_artifacts must be a list")
    artifact_paths: list[str] = []
    for artifact in artifacts:
        if not isinstance(artifact, dict) or set(artifact) != {"path", "stage", "sha256"}:
            raise ValueError("artifact record fields mismatch")
        if artifact["stage"] not in STAGES:
            raise ValueError("artifact stage is invalid")
        require_sha256(str(artifact["sha256"]), "artifact.sha256")
        artifact_paths.append(str(artifact["path"]))
    if artifact_paths != sorted(set(artifact_paths)):
        raise ValueError("artifact records must be unique and sorted by path")
    pending = state["pending_decisions"]
    if not isinstance(pending, list) or pending != sorted(set(pending)):
        raise ValueError("pending_decisions must be a unique sorted list")


def build_receipt(previous: dict[str, object] | None, next_state: dict[str, object]) -> dict[str, object]:
    sequence = int(next_state["transition_seq"])
    return {
        "schema": RECEIPT_SCHEMA,
        "receipt_id": next_state["latest_receipt_id"],
        "sequence": sequence,
        "from_stage": None if previous is None else previous["current_stage"],
        "to_stage": next_state["current_stage"],
        "stage_status": next_state["stage_status"],
        "previous_state_sha256": None if previous is None else sha256_bytes(canonical_bytes(previous)),
        "next_state_sha256": sha256_bytes(canonical_bytes(next_state)),
        "next_state_snapshot": next_state,
        "artifact_hashes": next_state["completed_artifacts"],
        "atomic_replace_evidence": ATOMIC_EVIDENCE,
        "created_at": next_state["updated_at"],
        "mutation_authority": False,
    }


def persist_transition(state_path: Path, previous: dict[str, object] | None, next_state: dict[str, object]) -> None:
    validate_state_shape(next_state)
    receipt = build_receipt(previous, next_state)
    receipt_path = state_path.parent / ".state-receipts" / f"{receipt['receipt_id']}.json"
    if receipt_path.exists():
        raise ValueError(f"receipt already exists: {receipt_path}")
    atomic_write_json(receipt_path, receipt)
    atomic_write_json(state_path, next_state)


def verify(state_path: Path, expected_source: Path | None = None, expected_output_root: Path | None = None,
           expected_workflow_sha256: str | None = None, expected_rules_digest: str | None = None) -> dict[str, object]:
    state = load_json(state_path)
    validate_state_shape(state)
    output_root = Path(str(state["output_root_realpath"])).resolve(strict=True)
    if state_path.resolve().parent != output_root:
        raise ValueError("state file is not located at output_root_realpath")
    if expected_output_root is not None and expected_output_root.resolve(strict=True) != output_root:
        raise ValueError("output_root_realpath drift")
    fingerprint = state["source_fingerprint"]
    source = Path(str(fingerprint["source_realpath"])).resolve(strict=True)
    if expected_source is not None and expected_source.resolve(strict=True) != source:
        raise ValueError("source realpath drift")
    if sha256_file(source) != fingerprint["sha256"]:
        raise ValueError("source fingerprint drift")
    if expected_workflow_sha256 is not None and require_sha256(expected_workflow_sha256, "expected_workflow_sha256") != state["workflow_sha256"]:
        raise ValueError("workflow SHA-256 drift")
    if expected_rules_digest is not None and require_sha256(expected_rules_digest, "expected_rules_digest") != state["rules_digest"]:
        raise ValueError("rules digest drift")
    for artifact in state["completed_artifacts"]:
        path = resolve_inside(output_root, str(artifact["path"]))
        if sha256_file(path) != artifact["sha256"]:
            raise ValueError(f"artifact hash drift: {artifact['path']}")

    previous_hash: str | None = None
    previous_snapshot: dict[str, object] | None = None
    receipts = output_root / ".state-receipts"
    all_receipts = sorted(receipts.glob("*.json"))
    expected_receipt_count = int(state["transition_seq"]) + 1
    if len(all_receipts) != expected_receipt_count:
        raise ValueError(
            f"receipt/state sequence mismatch: expected {expected_receipt_count} receipts, found {len(all_receipts)}"
        )
    for sequence in range(int(state["transition_seq"]) + 1):
        matches = sorted(receipts.glob(f"{sequence:06d}-*.json"))
        if len(matches) != 1:
            raise ValueError(f"expected one receipt for sequence {sequence}, found {len(matches)}")
        receipt = load_json(matches[0])
        required_receipt_fields = {
            "schema", "receipt_id", "sequence", "from_stage", "to_stage", "stage_status",
            "previous_state_sha256", "next_state_sha256", "next_state_snapshot", "artifact_hashes",
            "atomic_replace_evidence", "created_at", "mutation_authority",
        }
        if set(receipt) != required_receipt_fields:
            raise ValueError(f"receipt fields mismatch: {matches[0]}")
        if receipt.get("schema") != RECEIPT_SCHEMA or receipt.get("sequence") != sequence:
            raise ValueError(f"receipt schema/sequence mismatch: {matches[0]}")
        if receipt.get("receipt_id") != matches[0].stem:
            raise ValueError(f"receipt identity/path mismatch: {matches[0]}")
        if receipt.get("previous_state_sha256") != previous_hash:
            raise ValueError(f"receipt chain mismatch: {matches[0]}")
        snapshot = receipt.get("next_state_snapshot")
        if not isinstance(snapshot, dict):
            raise ValueError(f"receipt snapshot missing: {matches[0]}")
        snapshot_hash = sha256_bytes(canonical_bytes(snapshot))
        if receipt.get("next_state_sha256") != snapshot_hash:
            raise ValueError(f"receipt snapshot hash mismatch: {matches[0]}")
        if receipt.get("from_stage") != (None if previous_snapshot is None else previous_snapshot["current_stage"]):
            raise ValueError(f"receipt from_stage mismatch: {matches[0]}")
        if receipt.get("to_stage") != snapshot.get("current_stage") or receipt.get("stage_status") != snapshot.get("stage_status"):
            raise ValueError(f"receipt target mismatch: {matches[0]}")
        if receipt.get("artifact_hashes") != snapshot.get("completed_artifacts"):
            raise ValueError(f"receipt artifact binding mismatch: {matches[0]}")
        if receipt.get("created_at") != snapshot.get("updated_at") or receipt.get("mutation_authority") is not False:
            raise ValueError(f"receipt timestamp/authority mismatch: {matches[0]}")
        if receipt.get("atomic_replace_evidence") != ATOMIC_EVIDENCE:
            raise ValueError(f"atomic replace evidence mismatch: {matches[0]}")
        previous_hash = snapshot_hash
        previous_snapshot = snapshot
    if previous_hash != sha256_bytes(canonical_bytes(state)):
        raise ValueError("latest receipt does not bind current state")
    return {"ok": True, "resumable": True, "state_sha256": previous_hash, "latest_receipt_id": state["latest_receipt_id"]}


def init_command(args: argparse.Namespace) -> None:
    output_root = Path(args.output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    output_root = output_root.resolve(strict=True)
    source = Path(args.source).resolve(strict=True)
    if not source.is_file():
        raise ValueError("source must be a regular file")
    state_path = output_root / "PIPELINE_STATE.json"
    if state_path.exists() or (output_root / ".state-receipts").exists():
        raise ValueError("state or receipt directory already exists")
    updated = now_utc()
    state: dict[str, object] = {
        "schema": STATE_SCHEMA,
        "state_version": 1,
        "source_fingerprint": {"source_id": args.source_id, "source_kind": args.source_kind, "source_realpath": str(source), "sha256": sha256_file(source)},
        "output_root_realpath": str(output_root),
        "workflow_sha256": require_sha256(args.workflow_sha256, "workflow_sha256"),
        "rules_digest": require_sha256(args.rules_digest, "rules_digest"),
        "current_stage": "intake",
        "stage_status": "in_progress",
        "completed_artifacts": [],
        "pending_decisions": [],
        "next_action": args.next_action,
        "transition_seq": 0,
        "latest_receipt_id": "000000-intake",
        "updated_at": updated,
        "mutation_authority": False,
    }
    persist_transition(state_path, None, state)
    print(json.dumps(verify(state_path), ensure_ascii=False, sort_keys=True))


def transition_command(args: argparse.Namespace) -> None:
    state_path = Path(args.state).resolve(strict=True)
    verify(state_path)
    previous = load_json(state_path)
    current_index = STAGES.index(str(previous["current_stage"]))
    next_index = STAGES.index(args.to_stage)
    if args.status == "invalidated":
        if next_index > current_index:
            raise ValueError("invalidation cannot advance the stage")
    elif next_index not in (current_index, current_index + 1):
        raise ValueError("stage transition must remain at the current stage or advance exactly one stage")
    output_root = Path(str(previous["output_root_realpath"]))
    merged = {str(item["path"]): item for item in previous["completed_artifacts"]}
    for item in artifact_records(output_root, args.to_stage, args.artifact):
        merged[item["path"]] = item
    sequence = int(previous["transition_seq"]) + 1
    next_state = dict(previous)
    next_state.update({
        "current_stage": args.to_stage,
        "stage_status": args.status,
        "completed_artifacts": [merged[key] for key in sorted(merged)],
        "pending_decisions": sorted(set(args.pending_decision)),
        "next_action": args.next_action,
        "transition_seq": sequence,
        "latest_receipt_id": f"{sequence:06d}-{args.to_stage}",
        "updated_at": now_utc(),
    })
    persist_transition(state_path, previous, next_state)
    print(json.dumps(verify(state_path), ensure_ascii=False, sort_keys=True))


def verify_command(args: argparse.Namespace) -> None:
    result = verify(
        Path(args.state),
        Path(args.source) if args.source else None,
        Path(args.output_root) if args.output_root else None,
        args.workflow_sha256,
        args.rules_digest,
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser()
    sub = root.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--source", required=True)
    init.add_argument("--source-id", required=True)
    init.add_argument("--source-kind", choices=SOURCE_KINDS, required=True)
    init.add_argument("--output-root", required=True)
    init.add_argument("--workflow-sha256", required=True)
    init.add_argument("--rules-digest", required=True)
    init.add_argument("--next-action", default="complete source intake")
    init.set_defaults(func=init_command)
    transition = sub.add_parser("transition")
    transition.add_argument("--state", required=True)
    transition.add_argument("--to-stage", choices=STAGES, required=True)
    transition.add_argument("--status", choices=STATUSES, required=True)
    transition.add_argument("--artifact", action="append", default=[])
    transition.add_argument("--pending-decision", action="append", default=[])
    transition.add_argument("--next-action", required=True)
    transition.set_defaults(func=transition_command)
    check = sub.add_parser("verify")
    check.add_argument("--state", required=True)
    check.add_argument("--source")
    check.add_argument("--output-root")
    check.add_argument("--workflow-sha256")
    check.add_argument("--rules-digest")
    check.set_defaults(func=verify_command)
    return root


def main() -> None:
    args = parser().parse_args()
    try:
        args.func(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "resumable": False, "error": str(exc)}, ensure_ascii=False, sort_keys=True))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
