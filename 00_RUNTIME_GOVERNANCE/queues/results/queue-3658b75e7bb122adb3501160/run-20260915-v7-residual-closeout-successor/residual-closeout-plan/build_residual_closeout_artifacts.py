#!/usr/bin/env python3
"""Build read-only residual-closeout evidence and plans from current hashes."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE_ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/queues"
CURRENT_QUEUE = QUEUE_ROOT / "queue-20260915-v7-residual-closeout-successor.json"
SOURCE_QUEUE = QUEUE_ROOT / "queue-20260915-v7-verifier-evidence-current-successor.json"
PROPOSAL = PROJECT / "memory_staging/post-delivery/20260915-093353-890766-PAISHU-Codex-V7-verifier-contract-repair-and-ful.md"
OUTPUT = Path(__file__).resolve().parent
RUN_ID = "run-20260915-v7-residual-closeout-successor"
QUEUE_ID = "queue-3658b75e7bb122adb3501160"
GENERATED_AT = "2026-09-15T10:08:36+08:00"
EXPECTED_SOURCE_QUEUE_SHA256 = "b38a1f57b4e6eb33015e4861f2ffbe72533e41560b8e519089c0a0b5f577daf4"
EXPECTED_PROPOSAL_SHA256 = "629567c43e6cdf92f72ba0b8b53e8fa122b05eb1c3947b80189eaf131de12d25"
EXPECTED_RAW_DIFF_SHA256 = "866ebe2b626d006486c0cc1d258b83f7d7df5ceb9126564f9b25bb4df2095175"


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"module unavailable: {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_new(name: str, value: Any) -> Path:
    path = OUTPUT / name
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=False) as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(fd)
    return path


def state_view(row: dict[str, Any] | None) -> dict[str, Any]:
    if row is None:
        return {"state": "missing", "sha256": "missing", "size": None, "mode": None, "kind": None}
    return {
        "state": "present",
        "sha256": row.get("sha256"),
        "size": row.get("size"),
        "mode": row.get("mode"),
        "kind": row.get("kind"),
    }


def stable_validation_code(message: str) -> str:
    table = (
        ("catalog hash drift", "CATALOG_HASH_DRIFT"),
        ("complete-audit successor identity binding drifted", "COMPLETE_AUDIT_SUCCESSOR_IDENTITY_DRIFT"),
        ("delegated prerequisite final settlement drift", "DELEGATED_PREREQUISITE_SETTLEMENT_DRIFT"),
        ("REMEDIATE approval engine identity drifted", "APPROVAL_ENGINE_IDENTITY_DRIFT"),
        ("Current build settlement posthash drift", "CURRENT_BUILD_SETTLEMENT_POSTHASH_DRIFT"),
    )
    for needle, code in table:
        if needle in message:
            return code
    return "QUEUE_VALIDATION_REJECTED"


def queue_reconciliation(task_queue: Any) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for path in sorted(QUEUE_ROOT.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if data.get("schema_version") != task_queue.QUEUE_SCHEMA:
            continue
        if data.get("state") in {"COMPLETE", "CANCELLED"}:
            continue
        try:
            task_queue.validate_queue_data(data, path=path)
            valid = True
            validation_code = "PASS"
        except Exception as exc:
            valid = False
            validation_code = stable_validation_code(str(exc))
        records = data.get("tasks", {})
        values = records.values() if isinstance(records, dict) else records
        leases = []
        runnable = []
        for record in values:
            if not isinstance(record, dict):
                continue
            task_id = record.get("definition", {}).get("id")
            if record.get("lease"):
                leases.append({"task_id": task_id, "expires_at": record["lease"].get("expires_at")})
            if record.get("status") in {"READY", "RUNNING", "WAITING_APPROVAL"}:
                runnable.append({"task_id": task_id, "status": record.get("status")})
        text = json.dumps(data, ensure_ascii=False)
        scope_signals = [
            marker
            for marker in (
                "portable-runtime/.codex/memories",
                "/.codex/memories",
                "memory_staging/post-delivery",
                "tests/__pycache__",
                "PAISHU标识/.DS_Store",
            )
            if marker in text
        ]
        current = path == CURRENT_QUEUE
        competing_writer = bool(valid and not current and (leases or runnable) and scope_signals)
        rows.append(
            {
                "path": str(path),
                "sha256": file_sha(path),
                "queue_id": data.get("queue_id"),
                "run_id": data.get("run_id"),
                "revision": data.get("revision"),
                "state": data.get("state"),
                "current_stage": data.get("current_stage"),
                "valid_current_engine": valid,
                "validation_code": validation_code,
                "leases": leases,
                "runnable_boundaries": runnable,
                "scope_signals": scope_signals,
                "is_current_transaction": current,
                "competing_writer": competing_writer,
            }
        )
    competitors = [row["path"] for row in rows if row["competing_writer"]]
    if competitors:
        raise RuntimeError("competing Queue writer detected")
    return {
        "schema_version": "paishu-residual-closeout/nonterminal-queue-reconciliation-v1",
        "generated_at": GENERATED_AT,
        "queue_id": QUEUE_ID,
        "run_id": RUN_ID,
        "source_complete_queue": {
            "path": str(SOURCE_QUEUE),
            "sha256": file_sha(SOURCE_QUEUE),
            "revision": json.loads(SOURCE_QUEUE.read_text(encoding="utf-8")).get("revision"),
            "state": json.loads(SOURCE_QUEUE.read_text(encoding="utf-8")).get("state"),
        },
        "nonterminal_count": len(rows),
        "valid_current_engine_count": sum(row["valid_current_engine"] for row in rows),
        "invalid_current_engine_count": sum(not row["valid_current_engine"] for row in rows),
        "competing_writer_count": 0,
        "rows": rows,
        "action_authority": False,
        "runtime_mutation": False,
    }


def proposal_audit() -> dict[str, Any]:
    raw = PROPOSAL.read_bytes()
    text = raw.decode("utf-8")
    if hashlib.sha256(raw).hexdigest() != EXPECTED_PROPOSAL_SHA256:
        raise RuntimeError("proposal hash drift")
    required = (
        "Mutation Authority: `false`",
        "Queue revision 200 COMPLETE",
        "thin hot bootstrap from cold skill routing",
    )
    if any(marker not in text for marker in required):
        raise RuntimeError("proposal contract marker drift")
    return {
        "schema_version": "paishu-residual-closeout/proposal-disposition-audit-v1",
        "generated_at": GENERATED_AT,
        "proposal": {
            "path": str(PROPOSAL),
            "sha256": EXPECTED_PROPOSAL_SHA256,
            "size": len(raw),
            "mode": PROPOSAL.stat().st_mode & 0o777,
        },
        "choices": ["no-ingest", "project-knowledge", "portable-candidate"],
        "selected_recommendation": "no-ingest",
        "decision_state": "AUDITED_RECOMMENDATION_NOT_APPLIED",
        "reasons": [
            "The proposal restates authoritative V7 Queue and runtime contract evidence.",
            "It adds no independent reusable rule beyond current source and validation artifacts.",
            "Portable promotion would create a new memory-root difference before reconciliation.",
        ],
        "proposal_modified": False,
        "portable_or_host_memory_modified": False,
        "action_authority": False,
    }


def memory_ledger(task_queue: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    source_queue = json.loads(SOURCE_QUEUE.read_text(encoding="utf-8"))
    if file_sha(SOURCE_QUEUE) != EXPECTED_SOURCE_QUEUE_SHA256:
        raise RuntimeError("source Queue drift")
    snapshot = task_queue.current_profile_memory_snapshot(source_queue)
    if snapshot["raw_difference_count"] != 163 or snapshot["raw_diff_sha256"] != EXPECTED_RAW_DIFF_SHA256:
        raise RuntimeError("memory difference snapshot drift")
    portable_root = PROJECT / "portable-runtime/.codex/memories"
    host_root = Path.home() / ".codex/memories"
    portable = {row["path"]: row for row in snapshot["portable_entries"]}
    host = {row["path"]: row for row in snapshot["live_entries"]}
    rows: list[dict[str, Any]] = []
    only_pattern = re.compile(r"^Only in \$(PORTABLE|LIVE)_MEMORY(?:/(.*))?: (.+)$")
    diff_pattern = re.compile(r"^Files \$LIVE_MEMORY/(.+) and \$PORTABLE_MEMORY/(.+) differ$")
    for line in snapshot["raw_diff"]:
        only = only_pattern.match(line)
        changed = diff_pattern.match(line)
        if only:
            side, directory, name = only.groups()
            relative = "/".join(part for part in (directory, name) if part)
            if side == "PORTABLE":
                classification = "portable-only"
                suggestion = "portable-to-host-preserve-copy-candidate"
                action = "A2"
            else:
                classification = "host-only"
                suggestion = "host-to-portable-preserve-copy-candidate"
                action = "A1"
        elif changed and changed.group(1) == changed.group(2):
            relative = changed.group(1)
            classification = "same-path-diff"
            suggestion = "manual-source-selection-required"
            action = "NONE"
        else:
            raise RuntimeError("unrecognized or asymmetric memory diff")
        rows.append(
            {
                "relative_path": relative,
                "path_fingerprint_sha256": hashlib.sha256(relative.encode("utf-8")).hexdigest(),
                "classification": classification,
                "suggested_direction": suggestion,
                "future_user_action_class": action,
                "portable_target": str(portable_root / relative),
                "host_target": str(host_root / relative),
                "portable_prestate": state_view(portable.get(relative)),
                "host_prestate": state_view(host.get(relative)),
                "content_included": False,
            }
        )
    categories = {
        "portable-only": sum(row["classification"] == "portable-only" for row in rows),
        "host-only": sum(row["classification"] == "host-only" for row in rows),
        "same-path-diff": sum(row["classification"] == "same-path-diff" for row in rows),
    }
    ledger = {
        "schema_version": "paishu-residual-closeout/memory-source-hash-ledger-v1",
        "generated_at": GENERATED_AT,
        "source_queue": {
            "path": str(SOURCE_QUEUE),
            "sha256": EXPECTED_SOURCE_QUEUE_SHA256,
            "revision": 200,
        },
        "roots": {"portable": str(portable_root), "host": str(host_root), ".git_excluded": True},
        "snapshot": {
            "portable_entry_count": len(snapshot["portable_entries"]),
            "host_entry_count": len(snapshot["live_entries"]),
            "raw_difference_count": snapshot["raw_difference_count"],
            "raw_diff_sha256": snapshot["raw_diff_sha256"],
            "raw_memory_parity": snapshot["raw_memory_parity"],
            "portable_inventory_digest": digest(snapshot["portable_entries"]),
            "host_inventory_digest": digest(snapshot["live_entries"]),
        },
        "classification_counts": categories,
        "rows": rows,
        "secret_content_read_for_classification": False,
        "content_emitted": False,
        "action_authority": False,
        "host_memory_mutation": False,
    }
    plan_core = {
        "schema_version": "paishu-residual-closeout/memory-reconciliation-plan-v1",
        "generated_at": GENERATED_AT,
        "queue_id": QUEUE_ID,
        "run_id": RUN_ID,
        "source_queue_sha256": EXPECTED_SOURCE_QUEUE_SHA256,
        "source_raw_diff_sha256": snapshot["raw_diff_sha256"],
        "classification_counts": categories,
        "slices": [
            {
                "id": "M1-HOST-ONLY-TO-PORTABLE",
                "count": categories["host-only"],
                "user_action_class": "A1",
                "state": "WAITING_APPROVAL",
                "direction": "host-to-portable-preserve-copy",
                "requires_privacy_whitelist": True,
            },
            {
                "id": "M2-SAME-PATH-SELECTION",
                "count": categories["same-path-diff"],
                "user_action_class": "NONE",
                "state": "WAITING_OWNER_REVIEW",
                "direction": "manual-source-selection-before-payload-freeze",
                "requires_privacy_whitelist": True,
            },
            {
                "id": "M3-PORTABLE-ONLY-TO-HOST",
                "count": categories["portable-only"],
                "user_action_class": "A2",
                "state": "WAITING_APPROVAL",
                "direction": "portable-to-host-preserve-copy",
                "platform_permission_required": True,
            },
        ],
        "ordering": [
            "settle proposal disposition before freezing memory payloads",
            "review all 15 same-path conflicts",
            "freeze exact payload and post-hash for approved targets",
            "apply Portable A1 before any Host A2",
            "independently verify complete before/after inventories",
        ],
        "fixed_exclusions": [
            "no deletion",
            "no Current",
            "no provider",
            "no raw content in evidence",
            "no apply under this plan artifact",
        ],
        "action_authority": False,
        "mutation_authority": False,
        "authorization_gate": "WAITING_APPROVAL",
    }
    plan = dict(plan_core)
    plan["plan_digest"] = digest(plan_core)
    return ledger, plan


def cleaner_handoff(clean_after_delivery: Any) -> dict[str, Any]:
    targets = clean_after_delivery.collect_targets(False, False)
    relative = sorted(str(path.relative_to(PROJECT)) for path in targets)
    expected = {
        ".DS_Store",
        "PAISHU标识/.DS_Store",
        "tests/__pycache__",
        "tests/__pycache__/test_active_consumer_docs_contract.cpython-314.pyc",
        "tests/__pycache__/test_current_only_asset_policy.cpython-314.pyc",
        "tests/__pycache__/test_gpt_image_2_skill_system.cpython-314.pyc",
        "tests/__pycache__/test_single_route_model.cpython-314.pyc",
    }
    if set(relative) != expected:
        raise RuntimeError("cleanup candidate drift")
    rows = []
    for rel in relative:
        path = PROJECT / rel
        stat_result = path.lstat()
        rows.append(
            {
                "relative_path": rel,
                "absolute_path": str(path),
                "kind": "directory" if path.is_dir() else "file",
                "mode": stat_result.st_mode & 0o777,
                "size": stat_result.st_size,
                "sha256": file_sha(path) if path.is_file() else None,
                "device": stat_result.st_dev,
                "inode": stat_result.st_ino,
                "mtime_ns": stat_result.st_mtime_ns,
            }
        )
    core = {
        "schema_version": "paishu-residual-closeout/cleaner-readonly-handoff-v1",
        "generated_at": GENERATED_AT,
        "route_contract": "CLEANER_SCOPE_V1",
        "mode": "SCAN",
        "scan_tier": "S1_FAST",
        "scope": {
            "root": str(PROJECT),
            "exact_candidates": rows,
            "candidate_count": len(rows),
            "old_candidate_count": 6,
            "drift": "old-6-to-current-7",
            "parent_child_overlap_present": True,
        },
        "instructions": [
            "Run a fresh bounded Cleaner scan before classification or approval.",
            "Deduplicate tests/__pycache__ parent and child membership in the formal report.",
            "Do not scan beyond these exact candidate paths.",
            "Do not delete under this handoff.",
        ],
        "action_authority": False,
        "mutation_authority": False,
        "deletion_authorization_gate": "WAITING_APPROVAL_AFTER_FRESH_CLEANER_SCAN",
        "platform_permission_required_for_deletion": True,
    }
    handoff = dict(core)
    handoff["handoff_digest"] = digest(core)
    return handoff


def main() -> None:
    if file_sha(SOURCE_QUEUE) != EXPECTED_SOURCE_QUEUE_SHA256:
        raise SystemExit("source Queue drift")
    if file_sha(PROPOSAL) != EXPECTED_PROPOSAL_SHA256:
        raise SystemExit("proposal drift")
    task_queue = load_module(
        "task_queue",
        PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py",
    )
    cleaner = load_module("clean_after_delivery", PROJECT / "scripts/clean_after_delivery.py")

    reconciliation = queue_reconciliation(task_queue)
    proposal = proposal_audit()
    ledger, plan = memory_ledger(task_queue)
    cleaner_packet = cleaner_handoff(cleaner)

    files: dict[str, dict[str, Any]] = {}
    for name, value in (
        ("NONTERMINAL-QUEUE-RECONCILIATION.json", reconciliation),
        ("PROPOSAL-DISPOSITION-AUDIT.json", proposal),
        ("MEMORY-SOURCE-HASH-LEDGER.json", ledger),
        ("MEMORY-RECONCILIATION-PLAN.json", plan),
        ("CLEANER-HANDOFF.json", cleaner_packet),
    ):
        path = write_new(name, value)
        files[name] = {"path": str(path), "sha256": file_sha(path), "size": path.stat().st_size}

    queue_sha = file_sha(CURRENT_QUEUE)
    queue = json.loads(CURRENT_QUEUE.read_text(encoding="utf-8"))
    control_core = {
        "schema_version": "paishu-residual-closeout/control-packet-v1",
        "generated_at": GENERATED_AT,
        "queue": {
            "path": str(CURRENT_QUEUE),
            "queue_id": queue["queue_id"],
            "run_id": queue["run_id"],
            "revision": queue["revision"],
            "state": queue["state"],
            "sha256": queue_sha,
            "kind": "independent-audit-queue",
        },
        "predecessor_evidence_refs": {
            "path": str(SOURCE_QUEUE),
            "queue_id": "queue-22f09843e55cef72a37e565c",
            "run_id": "run-20260915-v7-verifier-evidence-current-successor",
            "revision": 200,
            "state": "COMPLETE",
            "sha256": EXPECTED_SOURCE_QUEUE_SHA256,
        },
        "predecessor_linkage": False,
        "successor_claim": "not-engine-level-successor",
        "successor_limitation": (
            "The formal Queue engine has no from-COMPLETE-REMEDIATE successor operation; "
            "this Queue was created with the formal init command and must not be represented "
            "as an engine-linked predecessor successor."
        ),
        "artifacts": files,
        "memory_plan_digest": plan["plan_digest"],
        "cleaner_handoff_digest": cleaner_packet["handoff_digest"],
        "authorization_gates": {
            "proposal_disposition": "AUDITED_NO_INGEST_RECOMMENDATION_NOT_APPLIED",
            "host_memory": "WAITING_APPROVAL",
            "portable_memory": "WAITING_APPROVAL",
            "deletion": "WAITING_APPROVAL_AFTER_FRESH_CLEANER_SCAN",
        },
        "action_authority": False,
        "runtime_mutation": False,
        "host_memory_mutated": False,
        "portable_live_current_mutated": False,
        "cleanup_mutated": False,
    }
    control = dict(control_core)
    control["control_digest"] = digest(control_core)
    control_path = write_new("CONTROL-PACKET.json", control)
    print(
        json.dumps(
            {
                "ok": True,
                "queue_sha256": queue_sha,
                "memory_plan_digest": plan["plan_digest"],
                "cleaner_handoff_digest": cleaner_packet["handoff_digest"],
                "control_packet": str(control_path),
                "control_packet_sha256": file_sha(control_path),
                "artifact_count": 6,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
