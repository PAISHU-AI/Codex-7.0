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
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
AUDIT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000"
V1 = AUDIT / "preservation-review-v1"
OUTPUT = AUDIT / "preservation-review-v2"
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
PORTABLE_DIGEST = "sha256:4ffdb3aba512fdba768c95e21d9038acee016f4e675867b44b4abc2bc073a3bf"
LIVE_DIGEST = "sha256:a1d53d55c9374df37ee2fd4d17598d5ff1faae13ceb514b85ca61d0a727a9bcb"
V1_PLAN_SHA = "a8e9a182751a18aacea1421a0b221cac279341791d3e5f32f729d587745c3651"

SECRET = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?i:(?:api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*[^\s<]{8,})|\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,})\b"
)
ACCOUNT = re.compile(
    r"(?i)(?:[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|\b1[3-9]\d{9}\b|\b(?:account|tenant|user)[_-]?id\s*[:=]\s*\S+)"
)
RAW = re.compile(
    r'(?m)^\s*(?:session_meta|response_item|tool_payload|reasoning|tool_call)\s*[:=]|\"role\"\s*:\s*\"(?:user|assistant)\"'
)
UUID = re.compile(r"\b[0-9a-f]{8}-[0-9a-f-]{27,}\b", re.IGNORECASE)
HEX = re.compile(r"\b[0-9a-f]{32,64}\b", re.IGNORECASE)
HOME_PATH = re.compile(r"/Users/[^\s`]+")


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


def chunk_hashes(path: Path, size: int = 1024 * 1024) -> list[str]:
    rows = []
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(size), b""):
            rows.append(sha_bytes(block))
    return rows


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
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    try:
        os.fchmod(descriptor, mode)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def scan_pair(relative: str) -> dict[str, Any]:
    portable = PORTABLE / relative
    live = LIVE / relative
    portable_text = portable.read_text(encoding="utf-8")
    live_text = live.read_text(encoding="utf-8")
    return {
        "relative_path": relative,
        "portable": {
            "path": str(portable),
            "sha256": sha_file(portable),
            "mode": f"{stat.S_IMODE(portable.stat().st_mode):04o}",
            "size": portable.stat().st_size,
            "chunk_sha256": chunk_hashes(portable),
            "secret_count": len(SECRET.findall(portable_text)),
            "private_account_marker_count": len(ACCOUNT.findall(portable_text)),
            "raw_transcript_marker_count": len(RAW.findall(portable_text)),
        },
        "live": {
            "path": str(live),
            "sha256": sha_file(live),
            "mode": f"{stat.S_IMODE(live.stat().st_mode):04o}",
            "size": live.stat().st_size,
            "chunk_sha256": chunk_hashes(live),
            "secret_count": len(SECRET.findall(live_text)),
            "private_account_marker_count": len(ACCOUNT.findall(live_text)),
            "raw_transcript_marker_count": len(RAW.findall(live_text)),
        },
    }


def safe_unique_lines(relative: str) -> tuple[list[str], dict[str, int]]:
    portable_lines = (PORTABLE / relative).read_text(encoding="utf-8").splitlines()
    live_lines = (LIVE / relative).read_text(encoding="utf-8").splitlines()
    portable_set = set(portable_lines)
    raw_unique = [line for line in live_lines if line not in portable_set]
    safe = []
    rejected_sensitive = 0
    rejected_locator = 0
    seen = set()
    for line in raw_unique:
        stripped = line.strip()
        if not stripped:
            continue
        if SECRET.search(line) or ACCOUNT.search(line) or RAW.search(line):
            rejected_sensitive += 1
            continue
        if stripped.startswith(("thread_id:", "rollout_path:", "cwd:")):
            rejected_locator += 1
            continue
        redacted = HOME_PATH.sub("<USER_PATH>", line)
        redacted = UUID.sub("<ID>", redacted)
        redacted = HEX.sub("<HASH>", redacted)
        if len(redacted) > 500:
            redacted = redacted[:497] + "..."
        if redacted not in seen:
            seen.add(redacted)
            safe.append(redacted)
    return safe, {
        "raw_live_unique_line_count": len(raw_unique),
        "safe_unique_line_count": len(safe),
        "rejected_sensitive_line_count": rejected_sensitive,
        "rejected_locator_line_count": rejected_locator,
    }


def addendum(relative: str, title: str) -> tuple[bytes, dict[str, Any]]:
    lines, counts = safe_unique_lines(relative)
    require(lines, f"no safe unique delta for {relative}")
    portable = PORTABLE / relative
    live = LIVE / relative
    body = [
        f"# {title}", "",
        "This is a non-authoritative preservation candidate compiled outside the Memory roots.",
        "Canonical Portable remains authoritative; this candidate grants no mutation authority.", "",
        f"- Portable source SHA-256: `{sha_file(portable)}`",
        f"- Live source SHA-256: `{sha_file(live)}`",
        "- Secret/token matches retained: 0",
        "- Private-account markers retained: 0",
        "- Raw-transcript markers retained: 0", "",
        "## Unique non-sensitive Live deltas", "",
    ]
    body.extend(f"- {line.lstrip('- ').strip()}" for line in lines)
    payload = ("\n".join(body) + "\n").encode("utf-8")
    text = payload.decode("utf-8")
    require(SECRET.search(text) is None and ACCOUNT.search(text) is None and RAW.search(text) is None, "candidate privacy scan failed")
    require("/Users/" not in text, "candidate absolute path redaction failed")
    return payload, {
        "relative_path": relative,
        "portable_sha256": sha_file(portable),
        "live_sha256": sha_file(live),
        "authority": "canonical_portable",
        "freshness": "live_unique_delta_preserved_without_authority_transfer",
        "supersession": "addendum_candidate_only",
        "counts": counts,
        "candidate_sha256": sha_bytes(payload),
        "mutation_authority": False,
    }


def main() -> int:
    require(sha_file(V1 / "FINAL-MEMORY-RESOLUTION-PROPOSAL.json") == V1_PLAN_SHA, "v1 proposal drift")
    require(not OUTPUT.exists() and not OUTPUT.is_symlink(), "v2 output is not absent")
    engine = load_module("preservation_v2_queue", ENGINE)
    predecessor = json.loads(PREDECESSOR.read_text(encoding="utf-8"))
    snapshot = engine.current_fresh_memory_snapshot(predecessor)
    require(snapshot["portable_digest"] == PORTABLE_DIGEST and snapshot["live_digest"] == LIVE_DIGEST and snapshot["difference_count"] == 64, "memory root drift")
    v1_review = json.loads((V1 / "PRESERVATION-REVIEW.json").read_text(encoding="utf-8"))
    v1_facts = json.loads((V1 / "LIVE-ONLY-REUSABLE-FACTS.json").read_text(encoding="utf-8"))

    pairs = [scan_pair(name) for name in ("MEMORY.md", "memory_summary.md", "raw_memories.md")]
    require(all(row["portable"]["secret_count"] == row["live"]["secret_count"] == 0 for row in pairs), "secret scan failed")
    require(all(row["portable"]["raw_transcript_marker_count"] == row["live"]["raw_transcript_marker_count"] == 0 for row in pairs), "raw marker scan failed")
    raw_pair = next(row for row in pairs if row["relative_path"] == "raw_memories.md")
    raw_clean = raw_pair["portable"]["private_account_marker_count"] == raw_pair["live"]["private_account_marker_count"] == 0
    require(not raw_clean, "raw variant unexpectedly qualifies for exact staging")

    memory_payload, memory_meta = addendum("MEMORY.md", "Live MEMORY registry unique-delta preservation addendum")
    summary_payload, summary_meta = addendum("memory_summary.md", "Live memory summary unique-delta preservation addendum")
    candidate_payloads = {
        "20260824-memory-registry-live-variant-addendum.md": memory_payload,
        "20260824-memory-summary-live-variant-addendum.md": summary_payload,
    }
    new_candidate_meta = {
        "20260824-memory-registry-live-variant-addendum.md": memory_meta,
        "20260824-memory-summary-live-variant-addendum.md": summary_meta,
    }

    prior_candidates = [
        {
            "target": row["future_portable_target"],
            "precondition": "absent",
            "source_candidate": str(V1 / row["candidate_relative_path"]),
            "source_candidate_sha256": row["candidate_sha256"],
            "post_sha256": row["candidate_sha256"],
            "mode": "0600",
            "status": "ready_for_explicit_A3",
        }
        for row in v1_facts["records"]
    ]
    addendum_a3 = [
        {
            "target": str(PORTABLE / "extensions/union_addenda" / name),
            "precondition": "absent",
            "source_candidate": str(OUTPUT / "candidates" / name),
            "source_candidate_sha256": meta["candidate_sha256"],
            "post_sha256": meta["candidate_sha256"],
            "mode": "0600",
            "status": "ready_for_explicit_A3",
        }
        for name, meta in new_candidate_meta.items()
    ]
    raw_a3_target = str(PORTABLE / "extensions/raw_variant_preservation/20260824-live-raw-memories.md")
    raw_a3 = {
        "target": raw_a3_target,
        "precondition": "absent",
        "source_candidate": None,
        "source_candidate_sha256": None,
        "post_sha256": None,
        "mode": "0600",
        "status": "blocked_private_account_markers",
    }
    a3 = prior_candidates + addendum_a3 + [raw_a3]
    require(len(a3) == 7 and len({row["target"] for row in a3}) == 7, "A3 target set drift")
    require(all(not Path(row["target"]).exists() and not Path(row["target"]).is_symlink() for row in a3), "A3 target no longer absent")

    portable_a4 = []
    for row in v1_review["portable_plan"]:
        portable_a4.append({
            "target": row["target"],
            "precondition": "absent",
            "pre_sha256": None,
            "source_after_A3": row["source"],
            "post_sha256": row["source_sha256"],
            "mode": row["source_mode"],
            "operation": "atomic_copy_no_delete_no_overwrite",
            "status": "ready_after_A3",
        })
    live_only_a4 = []
    for prior, target in zip(prior_candidates, v1_facts["records"]):
        live_path = str(LIVE / target["source_relative_path"])
        live_only_a4.append({
            "target": live_path,
            "precondition": "existing_exact_prehash",
            "pre_sha256": target["source_sha256"],
            "source_after_A3": prior["target"],
            "post_sha256": prior["post_sha256"],
            "mode": "0600",
            "operation": "atomic_replace_no_delete",
            "status": "ready_after_A3",
        })
    addendum_a4 = []
    for row in addendum_a3:
        relative = Path(row["target"]).relative_to(PORTABLE)
        addendum_a4.append({
            "target": str(LIVE / relative),
            "precondition": "absent",
            "pre_sha256": None,
            "source_after_A3": row["target"],
            "post_sha256": row["post_sha256"],
            "mode": "0600",
            "operation": "atomic_copy_no_delete_no_overwrite",
            "status": "ready_after_A3",
        })
    original_conflict_a4 = []
    for relative in ("MEMORY.md", "memory_summary.md"):
        original_conflict_a4.append({
            "target": str(LIVE / relative),
            "precondition": "existing_exact_prehash",
            "pre_sha256": sha_file(LIVE / relative),
            "source_after_A3": str(PORTABLE / relative),
            "post_sha256": sha_file(PORTABLE / relative),
            "mode": f"{stat.S_IMODE((PORTABLE / relative).stat().st_mode):04o}",
            "operation": "atomic_replace_after_addendum_preservation",
            "status": "ready_after_A3",
        })
    locator_relative = "rollout_summaries/2026-08-21T05-13-36-lAfq-partial_historical_conversation_integrity_audit_aborted.md"
    locator_a4 = {
        "target": str(LIVE / locator_relative),
        "precondition": "existing_exact_prehash",
        "pre_sha256": sha_file(LIVE / locator_relative),
        "source_after_A3": str(PORTABLE / locator_relative),
        "post_sha256": sha_file(PORTABLE / locator_relative),
        "mode": f"{stat.S_IMODE((PORTABLE / locator_relative).stat().st_mode):04o}",
        "operation": "atomic_replace_locator_only_conflict",
        "status": "ready_after_A3",
    }
    raw_sibling_a4 = {
        "target": str(LIVE / "extensions/raw_variant_preservation/20260824-live-raw-memories.md"),
        "precondition": "absent",
        "pre_sha256": None,
        "source_after_A3": raw_a3_target,
        "post_sha256": None,
        "mode": "0600",
        "operation": "atomic_copy_no_delete_no_overwrite",
        "status": "blocked_by_raw_A3_candidate",
    }
    raw_original_a4 = {
        "target": str(LIVE / "raw_memories.md"),
        "precondition": "existing_exact_prehash",
        "pre_sha256": sha_file(LIVE / "raw_memories.md"),
        "source_after_A3": str(PORTABLE / "raw_memories.md"),
        "post_sha256": sha_file(PORTABLE / "raw_memories.md"),
        "mode": f"{stat.S_IMODE((PORTABLE / 'raw_memories.md').stat().st_mode):04o}",
        "operation": "atomic_replace_after_raw_variant_preservation",
        "status": "blocked_by_raw_A3_candidate",
    }
    a4 = portable_a4 + live_only_a4 + addendum_a4 + original_conflict_a4 + [locator_a4, raw_sibling_a4, raw_original_a4]
    require(len(a4) == 67 and len({row["target"] for row in a4}) == 67, "A4 target set drift")

    targets = {"A3": a3, "A4": a4}
    target_digest = sha_bytes(canonical(targets))
    apply = {
        "ordered_transactions": [
            {"phase": "A3", "target_count": 7, "executable_count": 6, "rollback": "remove only newly created exact targets on failure"},
            {"phase": "A4", "target_count": 67, "executable_count": 65, "rollback": "restore exact preimages and remove exact new targets on failure"},
        ],
        "A4_requires_complete_A3": True,
        "no_delete": True,
        "no_blind_live_to_portable": True,
        "atomic": True,
    }
    apply_digest = sha_bytes(canonical(apply))
    closure = {
        "expected_final_inventory_parity": True,
        "fresh_session_discovery": True,
        "post_fresh_memory_settlement": True,
        "current_remains_blocked_until_settlement_pass": True,
        "restore_apply": False,
        "release_after_current_only": True,
    }
    closure_digest = sha_bytes(canonical(closure))
    plan_seed = {
        "v1_plan_sha256": V1_PLAN_SHA,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "pair_scan_sha256": sha_bytes(canonical(pairs)),
        "new_candidate_hashes": {name: meta["candidate_sha256"] for name, meta in new_candidate_meta.items()},
    }
    plan_digest = sha_bytes(canonical(plan_seed))
    manual = {
        "relative_path": "raw_memories.md",
        "portable_path": str(PORTABLE / "raw_memories.md"),
        "portable_sha256": raw_pair["portable"]["sha256"],
        "live_path": str(LIVE / "raw_memories.md"),
        "live_sha256": raw_pair["live"]["sha256"],
        "secret_count": 0,
        "raw_transcript_marker_count": 0,
        "portable_private_account_marker_count": raw_pair["portable"]["private_account_marker_count"],
        "live_private_account_marker_count": raw_pair["live"]["private_account_marker_count"],
        "exact_bytes_candidate_created": False,
        "stop_reason": "private-account markers prohibit copying exact raw aggregate bytes into audit staging",
        "required_resolution": "a separate privacy-approved immutable-preservation method or an explicitly redacted raw candidate",
    }
    proposal = {
        "schema_version": "paishu-ceo-agent/final-memory-resolution-proposal-v2",
        "status": "blocked_exact_manual_item",
        "targets": targets,
        "target_digest": target_digest,
        "apply": apply,
        "apply_digest": apply_digest,
        "closure": closure,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "manual_items": [manual],
        "mutation_authority": False,
        "durable_memory_write": False,
        "live_sync": False,
        "current_rebuild": False,
        "delete": False,
        "move": False,
    }
    authorization = {
        "schema_version": "paishu-ceo-agent/consolidated-memory-apply-authorization-v2",
        "decision": "blocked_exact_manual_item",
        "approved": False,
        "single_use": True,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "A3_target_count": 7,
        "A3_executable_count": 6,
        "A4_target_count": 67,
        "A4_executable_count": 65,
        "manual_item_count": 1,
        "mutation_authority": False,
        "platform_permission": False,
    }

    os.mkdir(OUTPUT, 0o700)
    candidates = OUTPUT / "candidates"
    os.mkdir(candidates, 0o700)
    for name, payload in candidate_payloads.items():
        exclusive_file(candidates / name, payload)
    documents = {
        "PAIR-SCAN.json": {"schema_version": "paishu-ceo-agent/memory-conflict-pair-scan-v1", "pairs": pairs, "raw_bodies_emitted": False},
        "NEW-CONFLICT-CANDIDATES.json": {"schema_version": "paishu-ceo-agent/memory-conflict-candidates-v1", "candidates": new_candidate_meta, "raw_candidate_created": False},
        "FINAL-MEMORY-RESOLUTION-PROPOSAL.json": proposal,
        "MEMORY-APPLY-AUTHORIZATION.json": authorization,
        "MANUAL-ITEM.json": manual,
    }
    for name, value in documents.items():
        exclusive_file(OUTPUT / name, canonical(value))
    require(engine.current_fresh_memory_snapshot(predecessor) == snapshot, "memory changed during review")
    print(json.dumps({
        "ok": True,
        "output": str(OUTPUT),
        "new_candidate_hashes": {name: meta["candidate_sha256"] for name, meta in new_candidate_meta.items()},
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "A3_target_count": 7,
        "A3_executable_count": 6,
        "A4_target_count": 67,
        "A4_executable_count": 65,
        "manual_item": "raw_memories.md",
        "authorization_status": authorization["decision"],
        "audit_subtask_percent": 100,
        "overall_closure_percent": 90,
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
