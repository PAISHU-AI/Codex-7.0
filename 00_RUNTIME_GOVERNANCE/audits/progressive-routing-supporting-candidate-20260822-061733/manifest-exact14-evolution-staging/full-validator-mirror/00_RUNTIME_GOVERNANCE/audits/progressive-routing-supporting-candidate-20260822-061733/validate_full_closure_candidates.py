#!/usr/bin/env python3
"""Read-only validator for the isolated full-closure candidate package."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
SUPPORT = ROOT / "00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def file_sha(path_value: str | Path) -> str:
    path = Path(path_value)
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else "missing"


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def main() -> None:
    errors: list[str] = []
    allowlist = load(SUPPORT / "MEMORY-UNION-FINAL-ALLOWLIST.json")
    proposal = load(SUPPORT / "FULL-CLOSURE-FINAL-A2-PROPOSAL.json")
    skill_plan = load(SUPPORT / "PRINT-IMAGE-RECONSTRUCTION-PORTABLE-PROMOTION-PLAN.json")

    if (
        len(allowlist["rows"]) != 55
        or len(allowlist["portable_a1_targets"]) != 6
        or len(allowlist["live_a2_targets"]) != 55
    ):
        errors.append("memory_counts")
    if allowlist["manual_check_count"] != 0:
        errors.append("memory_manual_check")
    if hashlib.sha256(canonical(allowlist["portable_a1_targets"])).hexdigest() != allowlist["portable_target_set_digest"]:
        errors.append("memory_portable_digest")
    if hashlib.sha256(canonical(allowlist["live_a2_targets"])).hexdigest() != allowlist["live_target_set_digest"]:
        errors.append("memory_live_digest")

    for row in allowlist["portable_a1_targets"]:
        if file_sha(row["source_path"]) != row["source_sha256"]:
            errors.append("memory_candidate_source:" + row["target_path"])
        if file_sha(row["target_path"]) != row["target_pre_sha256"]:
            errors.append("memory_portable_pre:" + row["target_path"])
    for row in allowlist["live_a2_targets"]:
        if file_sha(row["target_path"]) != row["target_pre_sha256"]:
            errors.append("memory_live_pre:" + row["target_path"])

    if hashlib.sha256(canonical(proposal["exact_target_set"])).hexdigest() != proposal["target_set_digest"]:
        errors.append("full_target_digest")
    proposal_view = dict(proposal)
    expected_plan_digest = proposal_view["plan_digest"]
    proposal_view["plan_digest"] = None
    proposal_view["recommended_unique_authorization_sentence"] = "<DIGEST-BOUND-AUTHORIZATION-SENTENCE>"
    if hashlib.sha256(canonical(proposal_view)).hexdigest() != expected_plan_digest:
        errors.append("full_plan_digest")

    if hashlib.sha256(canonical(skill_plan["exact_targets"])).hexdigest() != skill_plan["target_set_digest"]:
        errors.append("skill_target_digest")
    skill_view = dict(skill_plan)
    expected_skill_digest = skill_view["plan_digest"]
    skill_view["plan_digest"] = None
    if hashlib.sha256(canonical(skill_view)).hexdigest() != expected_skill_digest:
        errors.append("skill_plan_digest")

    for row in proposal["exact_target_set"]["portable_skill_a1"]:
        if file_sha(row["source_path"]) != row["source_sha256"]:
            errors.append("skill_candidate_source:" + row["target_path"])
        if file_sha(row["target_path"]) != row["target_pre_sha256"]:
            errors.append("skill_portable_pre:" + row["target_path"])
    for group in ("manifest_a2", "current_a2"):
        for row in proposal["exact_target_set"][group]:
            if file_sha(row["path"]) != row["pre_sha256"]:
                errors.append(group + ":" + row["path"])
    for row in proposal["exact_target_set"]["live_runtime_a2"]:
        if file_sha(row["source_path"]) != row["source_sha256"]:
            errors.append("runtime_source:" + row["source_path"])
        if file_sha(row["target_path"]) != row["target_pre_sha256"]:
            errors.append("runtime_live_pre:" + row["target_path"])

    for key in ("successor_queue_path", "fresh_audit_directory", "post_audit_directory"):
        if Path(proposal["control_plane_successor"][key]).exists():
            errors.append("control_plane_target_exists:" + key)

    secret_patterns = (
        re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        re.compile(rb"(?i)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)\s*[:=]\s*['\"]?[A-Za-z0-9_./+\-=]{16,}"),
        re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
        re.compile(rb"\bgh[opusr]_[A-Za-z0-9]{20,}\b"),
    )
    scan_files = [
        path
        for root in (SUPPORT / "reviewed-memory-candidates", SUPPORT / "reviewed-skill-candidate")
        for path in root.rglob("*")
        if path.is_file()
    ]
    privacy_hits = [
        str(path)
        for path in scan_files
        if any(pattern.search(path.read_bytes()) for pattern in secret_patterns)
    ]
    if privacy_hits:
        errors.append("privacy_secret_hits")

    print(
        json.dumps(
            {
                "ok": not errors,
                "errors": errors,
                "target_counts": proposal["exact_target_counts"],
                "memory_dispositions": allowlist["final_disposition_counts"],
                "target_set_digest": proposal["target_set_digest"],
                "plan_digest": proposal["plan_digest"],
                "skill_target_digest": skill_plan["target_set_digest"],
                "skill_plan_digest": skill_plan["plan_digest"],
                "privacy_scanned_files": len(scan_files),
                "privacy_hits": privacy_hits,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    raise SystemExit(0 if not errors else 1)


if __name__ == "__main__":
    main()
