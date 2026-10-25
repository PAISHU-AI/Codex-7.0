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
V2 = AUDIT / "preservation-review-v2"
OUTPUT = AUDIT / "preservation-review-v3"
PRIVACY = OUTPUT / "privacy-staging"
RAW_SOURCE = LIVE / "raw_memories.md"
RAW_CANDIDATE = PRIVACY / "20260824-live-raw-memories.md"
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
RAW_LIVE_SHA = "2abc88652a8e26c59ce94dc454a95d3ec20aa19dfab234caef8cb8bef248f92b"
RAW_PORTABLE_SHA = "4ed9c20ef7198fc17bd5f27cf0b6d5cbfd21ef2940076454e81af6a7568914af"
PORTABLE_DIGEST = "sha256:4ffdb3aba512fdba768c95e21d9038acee016f4e675867b44b4abc2bc073a3bf"
LIVE_DIGEST = "sha256:a1d53d55c9374df37ee2fd4d17598d5ff1faae13ceb514b85ca61d0a727a9bcb"
V2_PROPOSAL_SHA = "e392fe72c01b30b3a45ff9e9a6a8cc487cac7311befff9464f78ad6642e88d96"

SECRET = re.compile(
    br"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*[^\s<]{8,}|\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,})\b",
    re.IGNORECASE,
)
ACCOUNT = re.compile(
    br"(?:[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|\b1[3-9]\d{9}\b|\b(?:account|tenant|user)[_-]?id\s*[:=]\s*\S+)",
    re.IGNORECASE,
)
RAW_MARKER = re.compile(
    br'^\s*(?:session_meta|response_item|tool_payload|reasoning|tool_call)\s*[:=]|\"role\"\s*:\s*\"(?:user|assistant)\"',
    re.IGNORECASE | re.MULTILINE,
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


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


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


def main() -> int:
    require(sha_file(V2 / "FINAL-MEMORY-RESOLUTION-PROPOSAL.json") == V2_PROPOSAL_SHA, "v2 proposal drift")
    require(not OUTPUT.exists() and not OUTPUT.is_symlink(), "v3 output is not absent")
    require(not RAW_SOURCE.is_symlink() and stat.S_ISREG(os.lstat(RAW_SOURCE).st_mode), "raw Live source identity drift")
    require(stat.S_IMODE(RAW_SOURCE.stat().st_mode) == 0o600 and sha_file(RAW_SOURCE) == RAW_LIVE_SHA, "raw Live source hash or mode drift")
    portable_raw = PORTABLE / "raw_memories.md"
    require(not portable_raw.is_symlink() and stat.S_ISREG(os.lstat(portable_raw).st_mode), "raw Portable source identity drift")
    require(stat.S_IMODE(portable_raw.stat().st_mode) == 0o600 and sha_file(portable_raw) == RAW_PORTABLE_SHA, "raw Portable source hash or mode drift")

    raw_bytes = RAW_SOURCE.read_bytes()
    secret_count = len(SECRET.findall(raw_bytes))
    private_count = len(ACCOUNT.findall(raw_bytes))
    raw_marker_count = len(RAW_MARKER.findall(raw_bytes))
    require(secret_count == 0 and raw_marker_count == 0 and private_count == 10, "raw privacy scan drift")
    engine = load_module("preservation_v3_queue", ENGINE)
    predecessor = json.loads(PREDECESSOR.read_text(encoding="utf-8"))
    snapshot = engine.current_fresh_memory_snapshot(predecessor)
    require(snapshot["portable_digest"] == PORTABLE_DIGEST and snapshot["live_digest"] == LIVE_DIGEST and snapshot["difference_count"] == 64, "memory root drift")

    v2 = json.loads((V2 / "FINAL-MEMORY-RESOLUTION-PROPOSAL.json").read_text(encoding="utf-8"))
    targets = v2["targets"]
    a3 = json.loads(json.dumps(targets["A3"]))
    a4 = json.loads(json.dumps(targets["A4"]))
    raw_a3 = next(row for row in a3 if row["target"].endswith("extensions/raw_variant_preservation/20260824-live-raw-memories.md"))
    raw_a3.update({
        "source_candidate": str(RAW_CANDIDATE),
        "source_candidate_sha256": RAW_LIVE_SHA,
        "post_sha256": RAW_LIVE_SHA,
        "mode": "0600",
        "status": "ready_for_explicit_A3_private",
        "privacy_class": "strict_private_exact_byte_preservation",
        "private_account_marker_count": 10,
        "secret_token_count": 0,
        "raw_transcript_marker_count": 0,
        "public_package_allowed": False,
        "colleague_package_allowed": False,
    })
    raw_sibling_a4 = next(row for row in a4 if row["target"].endswith("extensions/raw_variant_preservation/20260824-live-raw-memories.md"))
    raw_sibling_a4.update({
        "post_sha256": RAW_LIVE_SHA,
        "status": "ready_after_A3_private",
        "privacy_class": "strict_private_exact_byte_preservation",
        "public_package_allowed": False,
        "colleague_package_allowed": False,
    })
    raw_original_a4 = next(row for row in a4 if row["target"] == str(LIVE / "raw_memories.md"))
    raw_original_a4["status"] = "ready_after_A3_private_preservation"
    raw_original_a4["private_preservation_dependency"] = raw_a3["target"]
    raw_original_a4["public_package_allowed"] = False
    raw_original_a4["colleague_package_allowed"] = False
    require(len(a3) == 7 and len(a4) == 67, "target count drift")
    require(all(row.get("post_sha256") for row in a3), "A3 posthash is incomplete")
    require(all(row.get("post_sha256") for row in a4), "A4 posthash is incomplete")
    require(all(row.get("status") not in {"blocked_private_account_markers", "blocked_by_raw_A3_candidate"} for row in a3 + a4), "target remains blocked")
    target_model = {"A3": a3, "A4": a4}
    target_digest = sha_bytes(canonical(target_model))

    apply_model = {
        "ordered_transactions": [
            {
                "phase": "A3",
                "target_count": 7,
                "executable_count": 7,
                "atomic": True,
                "rollback": "remove only newly created exact Portable targets on any failure",
            },
            {
                "phase": "A4",
                "target_count": 67,
                "executable_count": 67,
                "requires_native_home_permission": True,
                "atomic": True,
                "rollback": "restore exact Live preimages and remove exact newly created Live targets on any failure",
            },
        ],
        "A4_requires_complete_A3": True,
        "raw_private_candidate_required_before_raw_original_replace": True,
        "no_delete": True,
        "no_blind_live_to_portable": True,
        "source_overwrite": False,
    }
    apply_digest = sha_bytes(canonical(apply_model))
    closure_model = {
        "expected_final_inventory_parity": True,
        "fresh_session_discovery": True,
        "post_fresh_memory_settlement": True,
        "private_candidate_excluded_from_public_and_colleague_packages": True,
        "current_remains_blocked_until_settlement_pass": True,
        "current_rebuild_authorized": False,
        "restore_apply": False,
        "release_after_separate_current_authority": True,
    }
    closure_digest = sha_bytes(canonical(closure_model))
    prior_hashes = json.loads((V1 / "LIVE-ONLY-REUSABLE-FACTS.json").read_text(encoding="utf-8"))["candidate_hashes"]
    addendum_hashes = {
        name: sha_file(path)
        for name, path in {
            "20260824-memory-registry-live-variant-addendum.md": V2 / "candidates/20260824-memory-registry-live-variant-addendum.md",
            "20260824-memory-summary-live-variant-addendum.md": V2 / "candidates/20260824-memory-summary-live-variant-addendum.md",
        }.items()
    }
    candidate_hashes = {**prior_hashes, **addendum_hashes, "20260824-live-raw-memories.md": RAW_LIVE_SHA}
    privacy = {
        "raw_source_sha256": RAW_LIVE_SHA,
        "raw_candidate_sha256": RAW_LIVE_SHA,
        "exact_bytes": True,
        "transformation": False,
        "parsing": False,
        "raw_output": False,
        "secret_token_count": 0,
        "private_account_marker_count": 10,
        "private_account_markers_explicitly_accepted": True,
        "raw_transcript_marker_count": 0,
        "staging_directory_mode": "0700",
        "candidate_mode": "0600",
        "public_package_allowed": False,
        "colleague_package_allowed": False,
    }
    plan_seed = {
        "v2_proposal_sha256": V2_PROPOSAL_SHA,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "candidate_hashes": candidate_hashes,
        "privacy": privacy,
    }
    plan_digest = sha_bytes(canonical(plan_seed))
    sentence = (
        "我批准 MEMORY-PRESERVATION-FINAL-APPLY-V3 按 target " + target_digest
        + "、apply " + apply_digest + "、closure " + closure_digest + "、plan " + plan_digest
        + "，先原子执行 A3 exact7 Portable creates，再在独立 HOME 平台权限下原子执行 A4 exact67 Live mirrors/replacements；"
        + "仅限冻结 targets/prehash/modes，raw private candidate 仅限严格私有保存且禁止公开或同事包分发，禁止删除、Current、restore apply、provider、install 或范围扩张。"
    )
    proposal = {
        "schema_version": "paishu-ceo-agent/final-memory-resolution-proposal-v3",
        "status": "waiting_consolidated_memory_apply_authorization",
        "targets": target_model,
        "target_digest": target_digest,
        "apply": apply_model,
        "apply_digest": apply_digest,
        "closure": closure_model,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "candidate_hashes": candidate_hashes,
        "privacy": privacy,
        "unresolved_manual_checks": [],
        "final_apply_sentence": sentence,
        "mutation_authority": False,
        "durable_memory_write": False,
        "live_sync": False,
        "current_rebuild": False,
        "delete": False,
        "move": False,
    }
    authorization = {
        "schema_version": "paishu-ceo-agent/consolidated-memory-apply-authorization-v3",
        "decision": "pending_explicit_apply_authority",
        "approved": False,
        "single_use": True,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "A3_target_count": 7,
        "A4_target_count": 67,
        "unresolved_manual_check_count": 0,
        "raw_private_marker_count": 10,
        "raw_private_preservation_explicitly_accepted": True,
        "public_package_allowed": False,
        "colleague_package_allowed": False,
        "final_apply_sentence": sentence,
        "mutation_authority": False,
        "platform_permission": False,
    }

    os.mkdir(OUTPUT, 0o700)
    os.mkdir(PRIVACY, 0o700)
    exclusive_file(RAW_CANDIDATE, raw_bytes, 0o600)
    require(sha_file(RAW_CANDIDATE) == RAW_LIVE_SHA, "raw candidate posthash drift")
    require(stat.S_IMODE(PRIVACY.stat().st_mode) == 0o700 and stat.S_IMODE(RAW_CANDIDATE.stat().st_mode) == 0o600, "privacy mode drift")
    documents = {
        "RAW-PRIVATE-PRESERVATION.json": privacy,
        "FINAL-MEMORY-RESOLUTION-PROPOSAL.json": proposal,
        "MEMORY-APPLY-AUTHORIZATION.json": authorization,
        "FINAL-APPLY-SENTENCE.txt": sentence + "\n",
    }
    for name, value in documents.items():
        payload = value.encode("utf-8") if isinstance(value, str) else canonical(value)
        exclusive_file(OUTPUT / name, payload, 0o600)
    require(engine.current_fresh_memory_snapshot(predecessor) == snapshot, "memory changed during v3 freeze")
    print(json.dumps({
        "ok": True,
        "output": str(OUTPUT),
        "raw_candidate_sha256": sha_file(RAW_CANDIDATE),
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "A3_target_count": 7,
        "A4_target_count": 67,
        "unresolved_manual_check_count": 0,
        "authorization_status": authorization["decision"],
        "audit_subtask_percent": 100,
        "overall_closure_percent": 90,
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
