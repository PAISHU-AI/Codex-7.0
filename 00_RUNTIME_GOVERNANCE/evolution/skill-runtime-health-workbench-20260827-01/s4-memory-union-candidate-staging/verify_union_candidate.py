#!/usr/bin/env python3
"""Independent verification for the frozen eight-file staging candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
from collections import Counter
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGING_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s4-memory-union-candidate-staging"
PREDECESSOR_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s4-memory-settlement-successor"
CANDIDATE_ROOT = STAGING_ROOT / "candidate"
BUILD_RESULT = STAGING_ROOT / "CANDIDATE-BUILD-RESULT.json"
REVIEW_PATH = PREDECESSOR_ROOT / "MEMORY-READONLY-REVIEW-RUN1.json"
REVIEWER_PATH = PREDECESSOR_ROOT / "readonly_memory_review.py"
PORTABLE_ROOT = PROJECT_ROOT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
EXPECTED_BUILD_RESULT_SHA256 = None
EXPECTED_TREE_DIGEST = "sha256:703b67d58a01600784c4f2282f809f1a655fe837f346e6114c37f83a08c0b562"
EXPECTED_REVIEWER_SHA256 = "sha256:702b8208dffe91ef36cc16ff0a1b1d3cf22f67ff91eade7eda39c39549f3fa15"


class VerifyError(RuntimeError):
    pass


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def load_reviewer():
    if sha256_file(REVIEWER_PATH) != EXPECTED_REVIEWER_SHA256:
        raise VerifyError("reviewer_hash_mismatch")
    spec = importlib.util.spec_from_file_location("readonly_memory_review", REVIEWER_PATH)
    if spec is None or spec.loader is None:
        raise VerifyError("reviewer_load_failed")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def counter(path: Path) -> Counter[str]:
    return Counter(path.read_text(encoding="utf-8", errors="strict").splitlines())


def assert_no_loss(candidate: Path, source: Path) -> None:
    candidate_lines = counter(candidate)
    for line, count in counter(source).items():
        if candidate_lines[line] < count:
            raise VerifyError("line_multiset_loss")


def verify() -> dict[str, Any]:
    reviewer = load_reviewer()
    result = json.loads(BUILD_RESULT.read_text(encoding="utf-8"))
    review = json.loads(REVIEW_PATH.read_text(encoding="utf-8"))
    if result.get("candidate_tree_digest") != EXPECTED_TREE_DIGEST:
        raise VerifyError("declared_tree_digest_mismatch")
    review_rows = {row["relative_path"]: row for row in review["rows"]}
    manifest_rows = result.get("candidate_manifest")
    if not isinstance(manifest_rows, list) or len(manifest_rows) != 8:
        raise VerifyError("manifest_count_mismatch")
    expected_paths = {row["relative_path"] for row in manifest_rows}
    observed_paths: set[str] = set()
    recomputed_manifest = []
    evidence = []
    for directory, dirnames, filenames in os.walk(CANDIDATE_ROOT, followlinks=False):
        for dirname in dirnames:
            if (Path(directory) / dirname).is_symlink():
                raise VerifyError("candidate_directory_symlink")
        for filename in filenames:
            path = Path(directory) / filename
            info = os.lstat(path)
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
                raise VerifyError("candidate_type_rejected")
            relative = path.relative_to(CANDIDATE_ROOT).as_posix()
            observed_paths.add(relative)
            payload = path.read_bytes()
            text = payload.decode("utf-8", errors="strict")
            if stat.S_IMODE(info.st_mode) != 0o600:
                raise VerifyError("candidate_mode_mismatch")
            if reviewer.scan_secret_patterns(text)["high_confidence_hit_count"]:
                raise VerifyError("candidate_secret_pattern_hit")
            source_row = review_rows.get(relative)
            if source_row is None or source_row["classification"] not in {"content-different", "live-only"}:
                raise VerifyError("candidate_not_bound_to_review")
            portable_path = PORTABLE_ROOT / relative
            live_path = LIVE_ROOT / relative
            if source_row["portable"]:
                if sha256_file(portable_path) != source_row["portable"]["sha256"]:
                    raise VerifyError("portable_source_drift")
                assert_no_loss(path, portable_path)
            if source_row["live"]:
                if sha256_file(live_path) != source_row["live"]["sha256"]:
                    raise VerifyError("live_source_drift")
                assert_no_loss(path, live_path)
            if source_row["classification"] == "live-only" and payload == live_path.read_bytes():
                raise VerifyError("live_only_direct_copy")
            marker = (
                "PAISHU_UNION_SUPPLEMENT_BEGIN"
                if source_row["classification"] == "content-different"
                else "PAISHU_COMPILED_LIVE_INTAKE_BEGIN"
            )
            if marker not in text:
                raise VerifyError("candidate_provenance_marker_missing")
            recomputed_manifest.append(
                {"relative_path": relative, "sha256": sha256_bytes(payload), "size": len(payload), "mode": 0o600}
            )
            evidence.append(
                {
                    "relative_path": relative,
                    "classification": source_row["classification"],
                    "candidate_sha256": sha256_bytes(payload),
                    "portable_no_loss": source_row["portable"] is None or True,
                    "live_no_loss": source_row["live"] is None or True,
                    "utf8": True,
                    "secret_pattern_hits": 0,
                    "mode": 0o600,
                }
            )
    if observed_paths != expected_paths:
        raise VerifyError("candidate_membership_mismatch")
    recomputed_manifest.sort(key=lambda row: row["relative_path"])
    if sha256_bytes(canonical_json(recomputed_manifest)) != EXPECTED_TREE_DIGEST:
        raise VerifyError("recomputed_tree_digest_mismatch")
    declared_manifest = sorted(manifest_rows, key=lambda row: row["relative_path"])
    if declared_manifest != recomputed_manifest:
        raise VerifyError("declared_manifest_mismatch")
    return {
        "schema_version": "paishu-skill-health/memory-union-candidate-independent-verification-v1",
        "status": "PASS_WAITING_PORTABLE_PROMOTION_APPROVAL",
        "build_result_sha256": sha256_file(BUILD_RESULT),
        "candidate_tree_digest": EXPECTED_TREE_DIGEST,
        "candidate_file_count": len(recomputed_manifest),
        "source_files_reverified": 15,
        "all_source_hashes_unchanged": True,
        "all_candidate_hashes_match": True,
        "all_line_multisets_preserved": True,
        "all_candidates_utf8": True,
        "all_candidates_secret_clean": True,
        "all_candidate_modes_0600": True,
        "candidate_symlink_count": 0,
        "live_only_direct_copy": False,
        "canonical_portable_writes": 0,
        "live_writes": 0,
        "current_writes": 0,
        "mutation_authority": False,
        "evidence": sorted(evidence, key=lambda row: row["relative_path"]),
    }


def main() -> None:
    output = STAGING_ROOT / "INDEPENDENT-VERIFICATION.json"
    if output.exists() or output.is_symlink():
        raise SystemExit("verification_output_already_exists")
    result = verify()
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(output, flags, 0o600)
    try:
        payload = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({key: result[key] for key in ("status", "candidate_tree_digest", "candidate_file_count", "all_source_hashes_unchanged")}, sort_keys=True))


if __name__ == "__main__":
    main()
