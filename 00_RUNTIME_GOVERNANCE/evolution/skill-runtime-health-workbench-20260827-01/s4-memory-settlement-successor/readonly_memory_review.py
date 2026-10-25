#!/usr/bin/env python3
"""Deterministic, redacted, read-only review of the frozen 73-path memory set."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path, PurePosixPath


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
REVIEW_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s4-memory-settlement-successor"
PORTABLE_ROOT = PROJECT_ROOT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
INVENTORY_PATH = REVIEW_ROOT / "MEMORY-DIFFERENCE-INVENTORY.json"
PLAN_PATH = REVIEW_ROOT / "plan.json"

EXPECTED_PLAN_SHA256 = "2879e808a8b93e56d4a22b13789c85a56277b494c5c400898005cc1be5b52f58"
EXPECTED_PLAN_DIGEST = "sha256:7a9c57243beddce6eb513a8c4d477ff47779782cc885beada24dfd6c87ab676f"
EXPECTED_INVENTORY_SHA256 = "1d6d27f310efae7e080b07e260f74ac57fdc3f0eb82fe8f68dd9fb9bdc47e0e3"
EXPECTED_REVIEW_SET_DIGEST = "sha256:44c1b9c8a0987d8c3deb55da025cbe60ae3e022ead5d8be2f89e5024d9a57c99"
EXPECTED_ROW_COUNT = 73
MAX_BYTES = 2 * 1024 * 1024

SECRET_PATTERNS = {
    "private_key_block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
    "aws_access_key": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "github_pat": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"),
    "openai_style_key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
}
ASSIGNMENT_PATTERN = re.compile(
    r"(?i)\b(api[_-]?key|access[_-]?token|refresh[_-]?token|secret|password|passwd|cookie|authorization)"
    r"\s*[:=]\s*[\"']?([^\s\"']{8,})"
)
PLACEHOLDER_PARTS = ("<", ">", "{", "}", "*", "xxxx", "example", "redacted", "unknown", "none", "null", "$", "...")
UUID_PATTERN = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b", re.I)
ISO_PATTERN = re.compile(r"\b(20\d{2}-\d{2}-\d{2})(?:[T ][0-2]\d:[0-5]\d(?::[0-5]\d)?(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)?\b")
META_PATTERN = re.compile(r"<!--\s*PAISHU_META\s+([^>]+)-->", re.I)
SAFE_META_FIELDS = {"updated_at", "last_verified_at", "authority_scope", "freshness_status", "supersedes", "superseded_by", "source_hash"}
SAFE_AUTHORITY = {"portable", "live-intake", "current-derivative", "project", "global-user-skill", "platform-memory", "external-source", "canonical-portable"}
SAFE_FRESHNESS = {"current", "intake-candidate", "stale", "superseded", "historical-evidence", "blocked-review"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_relative_path(relative_path: str) -> PurePosixPath:
    rel = PurePosixPath(relative_path)
    if rel.is_absolute() or not rel.parts or any(part in ("", ".", "..") for part in rel.parts):
        raise ValueError("unsafe_relative_path")
    return rel


def ensure_no_symlink_components(root: Path, rel: PurePosixPath) -> Path:
    root_stat = os.lstat(root)
    if not stat.S_ISDIR(root_stat.st_mode) or stat.S_ISLNK(root_stat.st_mode):
        raise ValueError("unsafe_root")
    current = root
    for part in rel.parts:
        current = current / part
        current_stat = os.lstat(current)
        if stat.S_ISLNK(current_stat.st_mode):
            raise ValueError("symlink_component")
    final_stat = os.lstat(current)
    if not stat.S_ISREG(final_stat.st_mode):
        raise ValueError("not_regular_file")
    if final_stat.st_size > MAX_BYTES:
        raise ValueError("size_limit_exceeded")
    return current


def read_no_follow(root: Path, relative_path: str, expected_sha256: str | None) -> tuple[bytes, os.stat_result]:
    rel = verify_relative_path(relative_path)
    path = ensure_no_symlink_components(root, rel)
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(path, flags)
    try:
        before = os.fstat(descriptor)
        if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_BYTES:
            raise ValueError("unsafe_opened_file")
        chunks = []
        remaining = MAX_BYTES + 1
        while remaining:
            chunk = os.read(descriptor, min(1024 * 1024, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        data = b"".join(chunks)
        after = os.fstat(descriptor)
        if len(data) > MAX_BYTES:
            raise ValueError("size_limit_exceeded")
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev,
            after.st_ino,
            after.st_size,
            after.st_mtime_ns,
        ):
            raise ValueError("file_changed_during_read")
    finally:
        os.close(descriptor)
    digest = "sha256:" + sha256_bytes(data)
    if expected_sha256 is not None and digest != expected_sha256:
        raise ValueError("prehash_mismatch")
    return data, before


def scan_secret_patterns(text: str) -> dict:
    counts = {pattern_id: len(pattern.findall(text)) for pattern_id, pattern in SECRET_PATTERNS.items()}
    assignment_count = 0
    for match in ASSIGNMENT_PATTERN.finditer(text):
        value = match.group(2).strip().lower()
        if any(part in value for part in PLACEHOLDER_PARTS):
            continue
        if value.startswith(("http://", "https://", "path/", "/path/")):
            continue
        if value.startswith("`") and value.endswith("`") and ("/" in value or "." in value):
            continue
        assignment_count += 1
    counts["credential_assignment"] = assignment_count
    hits = {key: value for key, value in counts.items() if value}
    return {"high_confidence_hit_count": sum(hits.values()), "pattern_counts": hits}


def content_class(relative_path: str) -> str:
    if relative_path == "MEMORY.md":
        return "memory_registry"
    if relative_path == "memory_summary.md":
        return "memory_summary"
    if relative_path == "raw_memories.md":
        return "raw_memory_ledger"
    if relative_path.startswith("rollout_summaries/"):
        return "rollout_summary"
    return "other_memory_asset"


def safe_temporal_metadata(text: str, relative_path: str) -> dict:
    dates = sorted(set(ISO_PATTERN.findall(text)))
    meta_fields = set()
    recognized_authority = set()
    recognized_freshness = set()
    supersession_markers = set()
    for block in META_PATTERN.findall(text):
        for token in block.split():
            if "=" not in token:
                continue
            key, value = token.split("=", 1)
            if key not in SAFE_META_FIELDS:
                continue
            meta_fields.add(key)
            if key == "authority_scope" and value in SAFE_AUTHORITY:
                recognized_authority.add(value)
            elif key == "freshness_status" and value in SAFE_FRESHNESS:
                recognized_freshness.add(value)
            elif key in {"supersedes", "superseded_by"} and value.lower() not in {"none", "null", "unknown", ""}:
                supersession_markers.add(key)
    filename_date = None
    filename_match = re.search(r"/(20\d{2}-\d{2}-\d{2})T", "/" + relative_path)
    if filename_match:
        filename_date = filename_match.group(1)
    return {
        "filename_date": filename_date,
        "date_token_count": len(dates),
        "latest_date_token": dates[-1] if dates else None,
        "paishu_meta_fields_present": sorted(meta_fields),
        "recognized_authority_scopes": sorted(recognized_authority),
        "recognized_freshness_statuses": sorted(recognized_freshness),
        "supersession_markers_present": sorted(supersession_markers),
        "rollout_id_count": len(set(UUID_PATTERN.findall(text))),
    }


def analyze_variant(root: Path, relative_path: str, expected: dict | None) -> tuple[dict | None, str | None]:
    if expected is None:
        return None, None
    data, file_stat = read_no_follow(root, relative_path, expected.get("sha256"))
    try:
        text = data.decode("utf-8", errors="strict")
        utf8 = True
    except UnicodeDecodeError:
        text = ""
        utf8 = False
    secret_scan = scan_secret_patterns(text) if utf8 else {"high_confidence_hit_count": 0, "pattern_counts": {}}
    result = {
        "sha256": "sha256:" + sha256_bytes(data),
        "size": len(data),
        "mode": stat.S_IMODE(file_stat.st_mode),
        "utf8": utf8,
        "secret_scan": secret_scan,
        "temporal_metadata": safe_temporal_metadata(text, relative_path) if utf8 else None,
        "line_count": len(text.splitlines()) if utf8 else None,
    }
    return result, text if utf8 else None


def safe_line_metrics(portable_text: str | None, live_text: str | None) -> dict | None:
    if portable_text is None or live_text is None:
        return None
    portable_lines = portable_text.splitlines()
    live_lines = live_text.splitlines()
    portable_hashes = {sha256_bytes(line.encode("utf-8")) for line in portable_lines}
    live_hashes = {sha256_bytes(line.encode("utf-8")) for line in live_lines}
    return {
        "portable_line_count": len(portable_lines),
        "live_line_count": len(live_lines),
        "portable_unique_line_hashes": len(portable_hashes - live_hashes),
        "live_unique_line_hashes": len(live_hashes - portable_hashes),
        "live_bytes_contained_in_portable": live_text in portable_text,
        "portable_bytes_contained_in_live": portable_text in live_text,
        "live_line_set_subset_of_portable": live_hashes <= portable_hashes,
        "portable_line_set_subset_of_live": portable_hashes <= live_hashes,
    }


def decide(row: dict, portable: dict | None, live: dict | None, metrics: dict | None) -> tuple[str, bool, bool]:
    variants = [variant for variant in (portable, live) if variant is not None]
    valid = bool(variants) and all(variant["utf8"] for variant in variants)
    non_secret = valid and all(variant["secret_scan"]["high_confidence_hit_count"] == 0 for variant in variants)
    durable = valid and content_class(row["relative_path"]) in {
        "memory_registry",
        "memory_summary",
        "raw_memory_ledger",
        "rollout_summary",
    }
    if not valid:
        return "blocked_format_or_type", durable, non_secret
    if not non_secret:
        return "blocked_privacy_review", durable, non_secret
    classification = row["classification"]
    if classification == "live-only":
        return "preserve_live_intake_candidate_no_copy", durable, non_secret
    if classification == "portable-only":
        return "reviewed_future_portable_to_live_candidate", durable, non_secret
    if classification == "content-different":
        if metrics and (metrics["live_bytes_contained_in_portable"] or metrics["live_line_set_subset_of_portable"]):
            return "portable_authority_contains_live_evidence", durable, non_secret
        return "preserve_both_pending_portable_owned_union_candidate", durable, non_secret
    if classification == "mode-different":
        return "reviewed_future_portable_mode_candidate", durable, non_secret
    return "blocked_unsafe", durable, non_secret


def run_review(output: Path) -> dict:
    if sha256_file(PLAN_PATH) != EXPECTED_PLAN_SHA256:
        raise SystemExit("plan_hash_mismatch")
    if sha256_file(INVENTORY_PATH) != EXPECTED_INVENTORY_SHA256:
        raise SystemExit("inventory_hash_mismatch")
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    inventory = json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))
    if plan.get("plan_digest") != EXPECTED_PLAN_DIGEST:
        raise SystemExit("plan_digest_mismatch")
    if inventory.get("review_set_digest") != EXPECTED_REVIEW_SET_DIGEST:
        raise SystemExit("review_set_digest_mismatch")
    rows = inventory.get("rows", [])
    if len(rows) != EXPECTED_ROW_COUNT:
        raise SystemExit("row_count_mismatch")

    reviewed_rows = []
    for row in rows:
        relative_path = row["relative_path"]
        portable, portable_text = analyze_variant(PORTABLE_ROOT, relative_path, row.get("portable"))
        live, live_text = analyze_variant(LIVE_ROOT, relative_path, row.get("live"))
        metrics = safe_line_metrics(portable_text, live_text)
        decision, durable, non_secret = decide(row, portable, live, metrics)
        evidence_refs = []
        if portable:
            evidence_refs.append({"authority": "portable", "relative_path": relative_path, "sha256": portable["sha256"]})
        if live:
            evidence_refs.append({"authority": "live-intake", "relative_path": relative_path, "sha256": live["sha256"]})
        reviewed_rows.append(
            {
                "relative_path": relative_path,
                "classification": row["classification"],
                "path_risk": bool(row["path_risk"]),
                "path_risk_disposition": "cleared_by_exact_content_scan" if row["path_risk"] and non_secret else ("blocked" if row["path_risk"] else "not_applicable"),
                "content_class": content_class(relative_path),
                "durable": durable,
                "non_secret": non_secret,
                "decision": decision,
                "portable": portable,
                "live": live,
                "conflict_metrics": metrics,
                "freshness_evidence_refs": evidence_refs,
                "supersession_evidence_refs": [
                    ref for ref in evidence_refs
                    if ((portable if ref["authority"] == "portable" else live) or {}).get("temporal_metadata", {}).get("supersession_markers_present")
                ],
            }
        )

    decision_counts = {}
    for row in reviewed_rows:
        decision_counts[row["decision"]] = decision_counts.get(row["decision"], 0) + 1
    blocked = [row for row in reviewed_rows if row["decision"].startswith("blocked_")]
    secret_blocked = [row for row in reviewed_rows if not row["non_secret"]]
    path_risk_blocked = [row for row in reviewed_rows if row["path_risk_disposition"] == "blocked"]
    conflicts = [row for row in reviewed_rows if row["classification"] == "content-different"]
    live_only = [row for row in reviewed_rows if row["classification"] == "live-only"]
    portable_only = [row for row in reviewed_rows if row["classification"] == "portable-only"]
    payload = {
        "schema_version": "paishu-skill-health/memory-readonly-review-v1",
        "plan_id": plan["plan_id"],
        "plan_sha256": "sha256:" + EXPECTED_PLAN_SHA256,
        "plan_digest": EXPECTED_PLAN_DIGEST,
        "inventory_sha256": "sha256:" + EXPECTED_INVENTORY_SHA256,
        "review_set_digest": EXPECTED_REVIEW_SET_DIGEST,
        "mutation_authority": False,
        "raw_values_emitted": False,
        "raw_memory_content_emitted": False,
        "row_count": len(reviewed_rows),
        "classification_counts": inventory["classification_counts"],
        "decision_counts": decision_counts,
        "blocked_count": len(blocked),
        "secret_blocked_count": len(secret_blocked),
        "path_risk_count": sum(row["path_risk"] for row in reviewed_rows),
        "path_risk_blocked_count": len(path_risk_blocked),
        "content_conflict_count": len(conflicts),
        "live_only_count": len(live_only),
        "portable_only_count": len(portable_only),
        "all_live_only_preserved": all(row["decision"] == "preserve_live_intake_candidate_no_copy" for row in live_only),
        "all_conflicts_individually_decided": len(conflicts) == 7 and all(row["decision"] != "pending" for row in conflicts),
        "current_ready": False,
        "successor_required": True,
        "status": "BLOCKED_PRIVACY_OR_FORMAT" if blocked else "PASS_REVIEW_SUCCESSOR_REQUIRED",
        "strict_exclusions_observed": [
            "memory writes",
            "durable-memory union apply",
            "Current",
            "delete",
            "cleanup",
            "provider",
            "background",
            "Live-to-Portable copy",
        ],
        "rows": reviewed_rows,
    }
    output_parent = output.parent.resolve(strict=True)
    if output_parent != REVIEW_ROOT.resolve(strict=True):
        raise SystemExit("output_outside_review_root")
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload


def self_test() -> None:
    positives = {
        "private_key_block": "-----BEGIN PRIVATE KEY-----",
        "aws_access_key": "AKIAABCDEFGHIJKLMNOP",
        "github_pat": "ghp_abcdefghijklmnopqrstuvwxyz123456",
        "openai_style_key": "sk-abcdefghijklmnopqrstuvwxyz123456",
        "jwt": "eyJabcdefghijk.abcdefghijk.abcdefghijk",
        "credential_assignment": "password=correct-horse-battery-staple",
    }
    for expected, text in positives.items():
        result = scan_secret_patterns(text)
        assert result["pattern_counts"].get(expected, 0) == 1, expected
    negatives = [
        "token rank is a product name",
        "token=<redacted>",
        "api_key=${API_KEY}",
        "password=xxxxxxxx",
        "authorization=https://example.com/docs",
        "authorization=`path/to/authorization-record.json`",
        "secret: unknown",
    ]
    for text in negatives:
        assert scan_secret_patterns(text)["high_confidence_hit_count"] == 0, text
    assert content_class("MEMORY.md") == "memory_registry"
    assert content_class("rollout_summaries/a.md") == "rollout_summary"
    assert verify_relative_path("rollout_summaries/a.md").as_posix() == "rollout_summaries/a.md"
    try:
        verify_relative_path("../escape")
    except ValueError:
        pass
    else:
        raise AssertionError("unsafe path accepted")
    print(json.dumps({"status": "pass", "positive": 6, "negative": 7, "structural": 4}, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.output is None:
        raise SystemExit("--output is required")
    payload = run_review(args.output)
    print(json.dumps({
        "status": payload["status"],
        "row_count": payload["row_count"],
        "decision_counts": payload["decision_counts"],
        "secret_blocked_count": payload["secret_blocked_count"],
        "path_risk_blocked_count": payload["path_risk_blocked_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
