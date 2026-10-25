#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000/preservation-review-v3")
OLD_PROPOSAL = ROOT / "FINAL-MEMORY-RESOLUTION-PROPOSAL.json"
OLD_AUTH = ROOT / "MEMORY-APPLY-AUTHORIZATION.json"
NEW_PROPOSAL = ROOT / "FINAL-MEMORY-RESOLUTION-PROPOSAL-V3.1.json"
NEW_AUTH = ROOT / "MEMORY-APPLY-AUTHORIZATION-V3.1.json"
NEW_SENTENCE = ROOT / "FINAL-APPLY-SENTENCE-V3.1.txt"
OLD_PROPOSAL_SHA = "5807ac03a6536a4facd81aa1deb9373309e8aaabeb1651c714b53950f8d1e5e8"
OLD_AUTH_SHA = "1e58c46aea73155b8b8c542b14c9e61cbe452fb451a35344a6ab130b76ba8dea"


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def exclusive(path: Path, payload: bytes) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def main() -> int:
    require(sha_file(OLD_PROPOSAL) == OLD_PROPOSAL_SHA and sha_file(OLD_AUTH) == OLD_AUTH_SHA, "v3 predecessor drift")
    require(not any(path.exists() or path.is_symlink() for path in (NEW_PROPOSAL, NEW_AUTH, NEW_SENTENCE)), "v3.1 output exists")
    old = json.loads(OLD_PROPOSAL.read_text(encoding="utf-8"))
    parents = {
        "A3": [
            {
                "path": "/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/memories/extensions/union_addenda",
                "precondition": "absent",
                "immediate_parent": "/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/memories/extensions",
                "immediate_parent_precondition": "existing_non_symlink_directory_mode0755",
                "operation": "mkdir_nonrecursive",
                "mode": "0755",
            },
            {
                "path": "/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/memories/extensions/raw_variant_preservation",
                "precondition": "absent",
                "immediate_parent": "/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/memories/extensions",
                "immediate_parent_precondition": "existing_non_symlink_directory_mode0755",
                "operation": "mkdir_nonrecursive",
                "mode": "0755",
            },
        ],
        "A4": [
            {
                "path": "/Users/hinchamtsang/.codex/memories/extensions/union_addenda",
                "precondition": "absent",
                "immediate_parent": "/Users/hinchamtsang/.codex/memories/extensions",
                "immediate_parent_precondition": "existing_non_symlink_directory_mode0755",
                "operation": "mkdir_nonrecursive",
                "mode": "0755",
            },
            {
                "path": "/Users/hinchamtsang/.codex/memories/extensions/raw_variant_preservation",
                "precondition": "absent",
                "immediate_parent": "/Users/hinchamtsang/.codex/memories/extensions",
                "immediate_parent_precondition": "existing_non_symlink_directory_mode0755",
                "operation": "mkdir_nonrecursive",
                "mode": "0755",
            },
        ],
    }
    for phase in ("A3", "A4"):
        for row in parents[phase]:
            path = Path(row["path"])
            parent = Path(row["immediate_parent"])
            require(not path.exists() and not path.is_symlink(), "parent target no longer absent")
            require(parent.is_dir() and not parent.is_symlink(), "immediate parent drift")
    target_digest = old["target_digest"]
    apply = json.loads(json.dumps(old["apply"]))
    apply["required_parent_directories"] = parents
    apply["parent_directory_count"] = 4
    apply["parent_directories_are_prerequisites_not_file_targets"] = True
    apply_digest = sha_bytes(canonical(apply))
    closure = old["closure"]
    closure_digest = old["closure_digest"]
    plan_seed = {
        "supersedes_v3_proposal_sha256": OLD_PROPOSAL_SHA,
        "supersedes_v3_authorization_sha256": OLD_AUTH_SHA,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "candidate_hashes": old["candidate_hashes"],
        "privacy": old["privacy"],
        "required_parent_directories": parents,
    }
    plan_digest = sha_bytes(canonical(plan_seed))
    sentence = (
        "我批准 MEMORY-PRESERVATION-FINAL-APPLY-V3.1 按 target " + target_digest
        + "、apply " + apply_digest + "、closure " + closure_digest + "、plan " + plan_digest
        + "，先在冻结的两个 absent Portable 父目录内原子执行 A3 exact7 creates，再在独立 HOME 平台权限下于两个冻结的 absent Live 父目录内原子执行 A4 exact67 mirrors/replacements；"
        + "父目录仅允许非递归 mode0755 创建，文件严格绑定 prehash/absence/mode，raw private candidate 仅限严格私有保存且禁止公开或同事包分发，禁止删除、Current、restore apply、provider、install 或范围扩张。"
    )
    proposal = json.loads(json.dumps(old))
    proposal.update({
        "schema_version": "paishu-ceo-agent/final-memory-resolution-proposal-v3.1",
        "apply": apply,
        "apply_digest": apply_digest,
        "plan_digest": plan_digest,
        "final_apply_sentence": sentence,
        "supersedes_v3_proposal_sha256": OLD_PROPOSAL_SHA,
        "supersedes_v3_authorization_sha256": OLD_AUTH_SHA,
    })
    authorization = {
        "schema_version": "paishu-ceo-agent/consolidated-memory-apply-authorization-v3.1",
        "decision": "pending_explicit_apply_authority",
        "approved": False,
        "single_use": True,
        "current_authorization": True,
        "supersedes_v3_authorization_sha256": OLD_AUTH_SHA,
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "A3_target_count": 7,
        "A4_target_count": 67,
        "parent_directory_count": 4,
        "unresolved_manual_check_count": 0,
        "raw_private_marker_count": 10,
        "raw_private_preservation_explicitly_accepted": True,
        "public_package_allowed": False,
        "colleague_package_allowed": False,
        "final_apply_sentence": sentence,
        "mutation_authority": False,
        "platform_permission": False,
    }
    exclusive(NEW_PROPOSAL, canonical(proposal))
    exclusive(NEW_AUTH, canonical(authorization))
    exclusive(NEW_SENTENCE, (sentence + "\n").encode("utf-8"))
    print(json.dumps({
        "ok": True,
        "proposal_sha256": sha_file(NEW_PROPOSAL),
        "authorization_sha256": sha_file(NEW_AUTH),
        "target_digest": target_digest,
        "apply_digest": apply_digest,
        "closure_digest": closure_digest,
        "plan_digest": plan_digest,
        "parent_directory_count": 4,
        "A3_target_count": 7,
        "A4_target_count": 67,
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
