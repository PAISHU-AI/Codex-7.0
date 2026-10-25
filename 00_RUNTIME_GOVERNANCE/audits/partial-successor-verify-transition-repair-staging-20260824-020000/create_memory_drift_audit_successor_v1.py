#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import stat
from pathlib import Path
from typing import Any

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/partial-successor-verify-transition-repair-staging-20260824-020000"
PROPOSAL = STAGE / "MEMORY-AUDIT-SUCCESSOR-CREATION-PROPOSAL.json"
AUTHORIZATION = STAGE / "MEMORY-AUDIT-SUCCESSOR-CREATION-AUTHORIZATION.json"
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
QUEUE_OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-memory-drift-governed-successor.json"
AUDIT_OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000"
PORTABLE_MEMORY = PROJECT / "portable-runtime/.codex/memories"
LIVE_MEMORY = Path("/Users/hinchamtsang/.codex/memories")
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
SCANNER = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_successor_plan.py"
QUEUE_ID = "queue-6b1f72a1c5752c433a764046"
RUN_ID = "run-20260824-memory-drift-governed-successor"
PREDECESSOR_SHA = "475fe7579119c9df04f71f3b04069f67b88176012bf0f64d606e425bf0e50e84"
POST_AUDIT_SET = "f3ad013582f2fb75bf344561ca1e2a9888db80e6b02e60a603b68bc6dab2cd2f"
PORTABLE_DIGEST = "sha256:4ffdb3aba512fdba768c95e21d9038acee016f4e675867b44b4abc2bc073a3bf"
LIVE_DIGEST = "sha256:a1d53d55c9374df37ee2fd4d17598d5ff1faae13ceb514b85ca61d0a727a9bcb"
DIFFERENCE_COUNT = 64

PROTECTED = re.compile(
    r"(^|/)(sessions?|credentials?|tokens?|secrets?|oauth|cookies?|keychain|browser[-_ ]?profiles?|\.env|private[-_ ]?keys?)(/|$)",
    re.IGNORECASE,
)
GENERATED = re.compile(
    r"(^|/)(cache|caches|tmp|temp|__pycache__|\.DS_Store|generated)(/|$)|\.(pyc|tmp|cache)$",
    re.IGNORECASE,
)
OLD_ARTIFACT = re.compile(
    r"(^|/)(old|previous|backup|archive|archived|superseded)(/|$)|(?:^|[-_.])v\d+(?:[-_.]|$)",
    re.IGNORECASE,
)


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def exclusive_file(path: Path, payload: bytes, mode: int = 0o600) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    descriptor = os.open(path, flags, mode)
    try:
        os.fchmod(descriptor, mode)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def absolute_side(root: Path, relative: str, side: dict[str, Any]) -> dict[str, Any]:
    present = side["presence"] == "present"
    return {
        "path": str(root / relative),
        "presence": side["presence"],
        "sha256": side["sha256"].removeprefix("sha256:") if present else None,
        "mode": side["mode"] if present else None,
        "size": side["size"] if present else None,
        "symlink": False,
    }


def classify(
    row: dict[str, Any], portable_hashes: set[str], live_hashes: set[str],
) -> dict[str, Any]:
    relative = row["relative_path"]
    portable = absolute_side(PORTABLE_MEMORY, relative, row["portable"])
    live = absolute_side(LIVE_MEMORY, relative, row["live"])
    protected = bool(PROTECTED.search(relative))
    generated = bool(GENERATED.search(relative))
    old_signal = bool(OLD_ARTIFACT.search(relative))
    if generated:
        category = "generated_cache_temp"
        authority = "noncanonical_derived_candidate"
        recommendation = "manual_review_no_delete"
    elif protected:
        category = "manual_review"
        authority = "protected_unknown"
        recommendation = "manual_review_protected_no_body_read"
    elif row["kind"] == "portable_only":
        category = "portable_only"
        authority = "canonical_portable"
        recommendation = "future_A4_portable_to_live_candidate"
    elif row["kind"] == "live_only":
        category = "live_only"
        authority = "unresolved_live_only"
        recommendation = "portable_owned_compile_required_before_A3"
    else:
        category = "same_path_byte_conflict"
        authority = "canonical_portable_with_unresolved_live_variant"
        recommendation = "same_path_conflict_manual_metadata_review"
    if row["kind"] == "portable_only":
        unique = row["portable"]["sha256"] not in live_hashes
    elif row["kind"] == "live_only":
        unique = row["live"]["sha256"] not in portable_hashes
    else:
        unique = (
            row["portable"]["sha256"] not in live_hashes
            or row["live"]["sha256"] not in portable_hashes
        )
    ambiguity = category in {
        "live_only", "same_path_byte_conflict", "generated_cache_temp", "manual_review",
    }
    return {
        "relative_path": relative,
        "source_kind": row["kind"],
        "classification": category,
        "portable": portable,
        "live": live,
        "authority": authority,
        "authority_ambiguity": ambiguity,
        "freshness": "manual_metadata_review_required",
        "supersession": "unknown_no_body_read",
        "related_old_artifact_signal": old_signal,
        "generated_cache_temp_signal": generated,
        "secret_path_signal": protected,
        "content_secret_scan_performed": False,
        "unique_info_flag": unique,
        "recommendation": recommendation,
        "mutation_authority": False,
    }


def main() -> int:
    proposal = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    authorization = json.loads(AUTHORIZATION.read_text(encoding="utf-8"))
    require(stat.S_IMODE(AUTHORIZATION.stat().st_mode) == 0o600, "authorization mode drift")
    require(authorization.get("decision") == "approved", "authorization decision drift")
    require(authorization.get("single_use") is True, "authorization replay boundary drift")
    require(authorization.get("entry_sha256") == sha_file(Path(__file__).resolve()), "authorization entry drift")
    require(authorization.get("proposal_sha256") == sha_file(PROPOSAL), "authorization proposal drift")
    require(proposal.get("queue_predecessor_sha256") == PREDECESSOR_SHA, "proposal predecessor drift")
    require(proposal.get("queue_output") == str(QUEUE_OUTPUT), "proposal Queue target drift")
    require(proposal.get("audit_output") == str(AUDIT_OUTPUT), "proposal Audit target drift")
    require(sha_file(PREDECESSOR) == PREDECESSOR_SHA, "predecessor drift")
    predecessor = json.loads(PREDECESSOR.read_text(encoding="utf-8"))
    require(predecessor["queue_id"] == QUEUE_ID, "Queue ID drift")
    require(predecessor["revision"] == 65, "predecessor revision drift")
    require(predecessor["state"] == "PARTIAL" and predecessor["current_stage"] == "CLOSEOUT", "predecessor state drift")
    require(not any(record.get("lease") for record in predecessor["tasks"].values()), "predecessor lease drift")
    require((predecessor.get("post_audit_lineage") or {}).get("artifact_set_sha256") == POST_AUDIT_SET, "post-audit lineage drift")
    require(not QUEUE_OUTPUT.exists() and not QUEUE_OUTPUT.is_symlink(), "successor Queue path is not absent")
    require(not AUDIT_OUTPUT.exists() and not AUDIT_OUTPUT.is_symlink(), "successor Audit path is not absent")
    require(QUEUE_OUTPUT.parent.is_dir() and AUDIT_OUTPUT.parent.is_dir(), "successor parent is unavailable")

    engine = load_module("memory_audit_queue", ENGINE)
    snapshot = engine.current_fresh_memory_snapshot(predecessor)
    require(snapshot["portable_digest"] == PORTABLE_DIGEST, "Portable memory digest drift")
    require(snapshot["live_digest"] == LIVE_DIGEST, "Live memory digest drift")
    require(snapshot["difference_count"] == DIFFERENCE_COUNT, "memory difference count drift")

    scanner = load_module("memory_audit_scanner", SCANNER)
    inventory = scanner.scan_memory_roots(PORTABLE_MEMORY, LIVE_MEMORY)
    scanner.validate_inventory(inventory)
    require(inventory["difference_count"] == DIFFERENCE_COUNT, "path inventory count drift")
    portable_all = scanner.scan_root(PORTABLE_MEMORY)
    live_all = scanner.scan_root(LIVE_MEMORY)
    portable_hashes = {row["sha256"] for row in portable_all.values()}
    live_hashes = {row["sha256"] for row in live_all.values()}
    records = [classify(row, portable_hashes, live_hashes) for row in inventory["records"]]
    require(len(records) == DIFFERENCE_COUNT, "classification count drift")

    class_counts: dict[str, int] = {}
    for record in records:
        class_counts[record["classification"]] = class_counts.get(record["classification"], 0) + 1
    manual = [
        {
            "relative_path": row["relative_path"],
            "classification": row["classification"],
            "authority": row["authority"],
            "unique_info_flag": row["unique_info_flag"],
            "secret_path_signal": row["secret_path_signal"],
            "recommendation": row["recommendation"],
        }
        for row in records
        if row["authority_ambiguity"] or row["unique_info_flag"]
    ]
    target_rows = [
        {
            "relative_path": row["relative_path"],
            "candidate_target": (
                row["live"]["path"] if row["classification"] == "portable_only"
                else row["portable"]["path"]
            ),
            "target_pre_sha256": (
                row["live"]["sha256"] if row["classification"] == "portable_only"
                else row["portable"]["sha256"]
            ),
            "recommendation": row["recommendation"],
            "mutation_authority": False,
        }
        for row in records
    ]
    target_digest = sha_bytes(canonical(target_rows))
    plan_seed = {
        "predecessor_queue_sha256": PREDECESSOR_SHA,
        "portable_digest": PORTABLE_DIGEST,
        "live_digest": LIVE_DIGEST,
        "difference_count": DIFFERENCE_COUNT,
        "target_set_digest": target_digest,
        "manual_count": len(manual),
    }
    plan_digest = sha_bytes(canonical(plan_seed))

    inventory_artifact = {
        "schema_version": "paishu-ceo-agent/memory-audit-inventory-v1",
        "portable_root": str(PORTABLE_MEMORY),
        "live_root": str(LIVE_MEMORY),
        "portable_count": inventory["portable_count"],
        "live_count": inventory["live_count"],
        "bound_portable_digest": PORTABLE_DIGEST,
        "bound_live_digest": LIVE_DIGEST,
        "path_inventory_portable_digest": inventory["portable_digest"],
        "path_inventory_live_digest": inventory["live_digest"],
        "difference_count": DIFFERENCE_COUNT,
        "class_totals": inventory["class_totals"],
        "records": inventory["records"],
        "body_content_retained": False,
        "raw_transcript_read": False,
    }
    classification_artifact = {
        "schema_version": "paishu-ceo-agent/memory-authority-classification-v1",
        "record_count": len(records),
        "classification_counts": class_counts,
        "records": records,
        "portable_is_canonical": True,
        "blind_overwrite_live_only": False,
        "mutation_authority": False,
    }
    proposal_artifact = {
        "schema_version": "paishu-ceo-agent/memory-resolution-proposal-v1",
        "status": "waiting_choice_boundary" if manual else "waiting_separate_memory_apply_approval",
        "target_rows": target_rows,
        "target_set_digest": target_digest,
        "plan_digest": plan_digest,
        "predecessor_queue_sha256": PREDECESSOR_SHA,
        "no_old_approval_or_current_authority": True,
        "mutation_authority": False,
        "durable_memory_write": False,
        "live_sync": False,
        "current_rebuild": False,
        "delete": False,
        "move": False,
    }
    manual_artifact = {
        "schema_version": "paishu-ceo-agent/memory-manual-review-list-v1",
        "status": "choice_required" if manual else "empty",
        "manual_count": len(manual),
        "records": manual,
        "unique_content_count": sum(bool(row["unique_info_flag"]) for row in records),
        "authority_ambiguity_count": sum(bool(row["authority_ambiguity"]) for row in records),
        "secret_path_signal_count": sum(bool(row["secret_path_signal"]) for row in records),
        "raw_body_retained": False,
        "mutation_authority": False,
    }
    artifacts = {
        "MEMORY-INVENTORY.json": inventory_artifact,
        "AUTHORITY-CLASSIFICATION.json": classification_artifact,
        "RESOLUTION-PROPOSAL.json": proposal_artifact,
        "MANUAL-REVIEW.json": manual_artifact,
    }
    artifact_payloads = {name: canonical(value) for name, value in artifacts.items()}
    artifact_hashes = {name: sha_bytes(payload) for name, payload in artifact_payloads.items()}
    artifact_set_digest = sha_bytes(canonical(artifact_hashes))
    queue = {
        "schema_version": "paishu-ceo-agent/memory-audit-successor-queue-v1",
        "queue_id": QUEUE_ID,
        "run_id": RUN_ID,
        "mode": "MEMORY_AUDIT",
        "revision": 0,
        "file_mode": "0600",
        "state": "PARTIAL",
        "phase": "PLAN",
        "status": "waiting_choice_boundary" if manual else "waiting_separate_memory_apply_approval",
        "executable_control_plane_queue": False,
        "predecessor": {
            "queue_path": str(PREDECESSOR),
            "queue_sha256": PREDECESSOR_SHA,
            "revision": 65,
            "queue_id": QUEUE_ID,
            "run_id": predecessor["run_id"],
            "state": "PARTIAL",
            "current_stage": "CLOSEOUT",
            "post_audit_artifact_set_sha256": POST_AUDIT_SET,
        },
        "audit_directory": str(AUDIT_OUTPUT),
        "audit_artifact_hashes": artifact_hashes,
        "audit_artifact_set_digest": artifact_set_digest,
        "memory_binding": {
            "portable_digest": PORTABLE_DIGEST,
            "live_digest": LIVE_DIGEST,
            "difference_count": DIFFERENCE_COUNT,
        },
        "target_set_digest": target_digest,
        "plan_digest": plan_digest,
        "manual_count": len(manual),
        "inherited_approvals": 0,
        "inherited_results": 0,
        "inherited_leases": 0,
        "current_authority": False,
        "mutation_authority": False,
        "durable_memory_write": False,
        "live_sync": False,
        "current_rebuild": False,
        "delete": False,
        "move": False,
    }
    queue_payload = canonical(queue)

    os.mkdir(AUDIT_OUTPUT, 0o700)
    os.chmod(AUDIT_OUTPUT, 0o700)
    for name, payload in artifact_payloads.items():
        exclusive_file(AUDIT_OUTPUT / name, payload)
    exclusive_file(QUEUE_OUTPUT, queue_payload)
    require(stat.S_IMODE(QUEUE_OUTPUT.stat().st_mode) == 0o600, "Queue mode drift")
    require(sha_file(PREDECESSOR) == PREDECESSOR_SHA, "predecessor changed during publication")
    require(engine.current_fresh_memory_snapshot(predecessor)["difference_count"] == DIFFERENCE_COUNT, "memory changed during publication")
    print(json.dumps({
        "ok": True,
        "queue_path": str(QUEUE_OUTPUT),
        "queue_sha256": sha_file(QUEUE_OUTPUT),
        "audit_directory": str(AUDIT_OUTPUT),
        "artifact_hashes": artifact_hashes,
        "artifact_set_digest": artifact_set_digest,
        "difference_count": DIFFERENCE_COUNT,
        "classification_counts": class_counts,
        "manual_count": len(manual),
        "target_set_digest": target_digest,
        "plan_digest": plan_digest,
        "status": queue["status"],
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
