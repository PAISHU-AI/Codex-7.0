#!/usr/bin/env python3
"""Build an evidence-preserving eight-file memory candidate in isolated staging."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import stat
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Any


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PREDECESSOR_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s4-memory-settlement-successor"
STAGING_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s4-memory-union-candidate-staging"
PORTABLE_ROOT = PROJECT_ROOT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
REVIEW_PATH = PREDECESSOR_ROOT / "MEMORY-READONLY-REVIEW-RUN1.json"
REVIEWER_PATH = PREDECESSOR_ROOT / "readonly_memory_review.py"
PLAN_PATH = PREDECESSOR_ROOT / "MEMORY-UNION-CANDIDATE-STAGING-PLAN.json"

EXPECTED_REVIEW_SHA256 = "5c5ae58ead5732692fe770c4de791883601b4321a6b84953856d71cf64caceac"
EXPECTED_REVIEWER_SHA256 = "702b8208dffe91ef36cc16ff0a1b1d3cf22f67ff91eade7eda39c39549f3fa15"
EXPECTED_PLAN_SHA256 = "2b7d35d6e6ff0caa0765f965fd4916823815afa4f3dc0ee8715a2a8fc688ac5c"
EXPECTED_PLAN_DIGEST = "sha256:77aacc718cd84bd33fa72b7d7c82f2849960ec9520e90a83ebe39f6b4b648e7f"
EXPECTED_SOURCE_BINDING_DIGEST = "sha256:4e66ae3c9ccf27beb6ac700794db750c1dd48fef4ecfffe9067249da141c025f"
EXPECTED_CANDIDATE_COUNT = 8
MAX_BYTES = 2 * 1024 * 1024
BUILD_EPOCH = "2026-08-28T05:05:00+08:00"


class CandidateError(RuntimeError):
    pass


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode("utf-8")


def load_reviewer():
    if sha256_file(REVIEWER_PATH) != "sha256:" + EXPECTED_REVIEWER_SHA256:
        raise CandidateError("reviewer_hash_mismatch")
    spec = importlib.util.spec_from_file_location("readonly_memory_review", REVIEWER_PATH)
    if spec is None or spec.loader is None:
        raise CandidateError("cannot_load_reviewer")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def safe_relative(value: str) -> str:
    pure = PurePosixPath(value)
    if not value or pure.is_absolute() or value != pure.as_posix() or any(part in {"", ".", ".."} for part in pure.parts):
        raise CandidateError("unsafe_relative_path")
    if pure.suffix.casefold() != ".md":
        raise CandidateError("candidate_suffix_not_allowed")
    return value


def read_exact(root: Path, relative: str, expected_sha256: str) -> bytes:
    safe_relative(relative)
    current = root
    root_stat = os.lstat(root)
    if not stat.S_ISDIR(root_stat.st_mode) or stat.S_ISLNK(root_stat.st_mode):
        raise CandidateError("unsafe_source_root")
    for part in PurePosixPath(relative).parts:
        current = current / part
        current_stat = os.lstat(current)
        if stat.S_ISLNK(current_stat.st_mode):
            raise CandidateError("source_symlink_rejected")
    final_stat = os.lstat(current)
    if not stat.S_ISREG(final_stat.st_mode) or final_stat.st_size > MAX_BYTES:
        raise CandidateError("source_type_or_size_rejected")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(current, flags)
    try:
        before = os.fstat(descriptor)
        chunks: list[bytes] = []
        remaining = MAX_BYTES + 1
        while remaining:
            chunk = os.read(descriptor, min(1024 * 1024, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        payload = b"".join(chunks)
        after = os.fstat(descriptor)
    finally:
        os.close(descriptor)
    if len(payload) > MAX_BYTES:
        raise CandidateError("source_size_rejected")
    if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
    ):
        raise CandidateError("source_changed_during_read")
    if sha256_bytes(payload) != expected_sha256:
        raise CandidateError("source_prehash_mismatch")
    try:
        payload.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise CandidateError("source_not_utf8") from exc
    return payload


def line_counter(text: str) -> Counter[str]:
    return Counter(text.splitlines())


def missing_live_lines(portable_lines: list[str], live_lines: list[str]) -> list[str]:
    missing_counts = Counter(live_lines)
    missing_counts.subtract(Counter(portable_lines))
    missing_counts = +missing_counts
    additions: list[str] = []
    for line in live_lines:
        if missing_counts[line] > 0:
            additions.append(line)
            missing_counts[line] -= 1
    if any(missing_counts.values()):
        raise CandidateError("cannot_preserve_live_line_multiset")
    return additions


def insert_before_tail(lines: list[str], supplement: list[str]) -> list[str]:
    if lines and re.fullmatch(r"<!--\s*PAISHU_META\s+.*-->", lines[-1].strip(), flags=re.I):
        return lines[:-1] + supplement + [lines[-1]]
    return lines + supplement


def compile_conflict(relative: str, portable_payload: bytes, live_payload: bytes) -> tuple[bytes, dict[str, Any]]:
    portable_text = portable_payload.decode("utf-8")
    live_text = live_payload.decode("utf-8")
    portable_lines = portable_text.splitlines()
    live_lines = live_text.splitlines()
    additions = missing_live_lines(portable_lines, live_lines)
    portable_sha = sha256_bytes(portable_payload)
    live_sha = sha256_bytes(live_payload)
    supplement = [
        "",
        "<!-- PAISHU_UNION_SUPPLEMENT_BEGIN",
        f"candidate_created_at={BUILD_EPOCH}",
        "authority_scope=portable-owned-staging-candidate",
        f"portable_source_sha256={portable_sha}",
        f"live_intake_sha256={live_sha}",
        "merge_policy=portable-base-plus-live-missing-line-multiset",
        "-->",
        "## PAISHU Live Intake Supplement",
        "",
        *additions,
        "",
        "<!-- PAISHU_UNION_SUPPLEMENT_END -->",
        "",
    ]
    candidate_lines = insert_before_tail(portable_lines, supplement)
    candidate_text = "\n".join(candidate_lines).rstrip("\n") + "\n"
    candidate_payload = candidate_text.encode("utf-8")
    candidate_counts = line_counter(candidate_text)
    portable_counts = line_counter(portable_text)
    live_counts = line_counter(live_text)
    portable_no_loss = all(candidate_counts[line] >= count for line, count in portable_counts.items())
    live_no_loss = all(candidate_counts[line] >= count for line, count in live_counts.items())
    if not portable_no_loss or not live_no_loss:
        raise CandidateError("conflict_no_loss_failed")
    return candidate_payload, {
        "relative_path": relative,
        "operation": "portable-owned-evidence-preserving-union",
        "portable_source_sha256": portable_sha,
        "live_source_sha256": live_sha,
        "portable_line_count": len(portable_lines),
        "live_line_count": len(live_lines),
        "live_missing_line_count_added": len(additions),
        "portable_no_loss": portable_no_loss,
        "live_no_loss": live_no_loss,
        "candidate_is_direct_live_copy": candidate_payload == live_payload,
    }


def compile_live_only(relative: str, live_payload: bytes) -> tuple[bytes, dict[str, Any]]:
    live_text = live_payload.decode("utf-8")
    live_lines = live_text.splitlines()
    live_sha = sha256_bytes(live_payload)
    candidate_lines = [
        "# PAISHU Portable-Owned Compiled Memory Candidate",
        "",
        "<!-- PAISHU_COMPILED_LIVE_INTAKE_BEGIN",
        f"candidate_created_at={BUILD_EPOCH}",
        "authority_scope=portable-owned-staging-candidate",
        f"live_intake_source_sha256={live_sha}",
        "classification=compiled-live-intake-candidate",
        "direct_live_to_portable_copy=false",
        "-->",
        "## Compiled Live Intake Evidence",
        "",
        *live_lines,
        "",
        "<!-- PAISHU_COMPILED_LIVE_INTAKE_END -->",
        "",
    ]
    candidate_text = "\n".join(candidate_lines).rstrip("\n") + "\n"
    candidate_payload = candidate_text.encode("utf-8")
    candidate_counts = line_counter(candidate_text)
    live_counts = line_counter(live_text)
    live_no_loss = all(candidate_counts[line] >= count for line, count in live_counts.items())
    if not live_no_loss or candidate_payload == live_payload:
        raise CandidateError("live_only_compilation_failed")
    return candidate_payload, {
        "relative_path": relative,
        "operation": "portable-owned-compiled-live-intake",
        "portable_source_sha256": None,
        "live_source_sha256": live_sha,
        "portable_line_count": 0,
        "live_line_count": len(live_lines),
        "live_missing_line_count_added": len(live_lines),
        "portable_no_loss": True,
        "live_no_loss": live_no_loss,
        "candidate_is_direct_live_copy": False,
    }


def source_binding(rows: list[dict[str, Any]]) -> str:
    binding_rows = []
    for row in rows:
        binding_rows.append(
            {
                "relative_path": row["relative_path"],
                "classification": row["classification"],
                "decision": row["decision"],
                "portable_sha256": row["portable"]["sha256"] if row["portable"] else None,
                "live_sha256": row["live"]["sha256"] if row["live"] else None,
            }
        )
    return sha256_bytes(json.dumps(binding_rows, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def load_bound_rows() -> list[dict[str, Any]]:
    if sha256_file(PLAN_PATH) != "sha256:" + EXPECTED_PLAN_SHA256:
        raise CandidateError("plan_hash_mismatch")
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    if plan.get("plan_digest") != EXPECTED_PLAN_DIGEST:
        raise CandidateError("plan_digest_mismatch")
    if sha256_file(REVIEW_PATH) != "sha256:" + EXPECTED_REVIEW_SHA256:
        raise CandidateError("review_hash_mismatch")
    review = json.loads(REVIEW_PATH.read_text(encoding="utf-8"))
    if review.get("status") != "PASS_REVIEW_SUCCESSOR_REQUIRED":
        raise CandidateError("review_not_eligible")
    rows = [row for row in review["rows"] if row["classification"] in {"content-different", "live-only"}]
    if len(rows) != EXPECTED_CANDIDATE_COUNT:
        raise CandidateError("candidate_count_mismatch")
    if source_binding(rows) != EXPECTED_SOURCE_BINDING_DIGEST:
        raise CandidateError("source_binding_digest_mismatch")
    return rows


def build_in_memory(rows: list[dict[str, Any]], reviewer) -> tuple[dict[str, bytes], list[dict[str, Any]]]:
    payloads: dict[str, bytes] = {}
    evidence: list[dict[str, Any]] = []
    for row in rows:
        relative = safe_relative(row["relative_path"])
        live_meta = row.get("live")
        portable_meta = row.get("portable")
        live_payload = read_exact(LIVE_ROOT, relative, live_meta["sha256"]) if live_meta else None
        portable_payload = read_exact(PORTABLE_ROOT, relative, portable_meta["sha256"]) if portable_meta else None
        if row["classification"] == "content-different":
            if portable_payload is None or live_payload is None:
                raise CandidateError("conflict_source_missing")
            candidate, row_evidence = compile_conflict(relative, portable_payload, live_payload)
        elif row["classification"] == "live-only":
            if portable_payload is not None or live_payload is None:
                raise CandidateError("live_only_identity_invalid")
            candidate, row_evidence = compile_live_only(relative, live_payload)
        else:
            raise CandidateError("unexpected_classification")
        if len(candidate) > MAX_BYTES:
            raise CandidateError("candidate_size_limit_exceeded")
        text = candidate.decode("utf-8", errors="strict")
        secret_result = reviewer.scan_secret_patterns(text)
        if secret_result["high_confidence_hit_count"]:
            raise CandidateError("candidate_secret_pattern_rejected")
        row_evidence.update(
            {
                "candidate_sha256": sha256_bytes(candidate),
                "candidate_size": len(candidate),
                "candidate_utf8": True,
                "candidate_secret_pattern_hits": 0,
                "candidate_mode": 0o600,
            }
        )
        payloads[relative] = candidate
        evidence.append(row_evidence)
    return payloads, evidence


def tree_manifest(payloads: dict[str, bytes]) -> tuple[list[dict[str, Any]], str]:
    rows = [
        {"relative_path": relative, "sha256": sha256_bytes(payload), "size": len(payload), "mode": 0o600}
        for relative, payload in sorted(payloads.items())
    ]
    return rows, sha256_bytes(canonical_json(rows))


def exclusive_write(path: Path, payload: bytes, mode: int = 0o600) -> None:
    parent = path.parent
    parent.mkdir(parents=True, exist_ok=True)
    if parent.is_symlink():
        raise CandidateError("output_parent_symlink_rejected")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags, mode)
    try:
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def verify_written_tree(candidate_root: Path, expected: dict[str, bytes]) -> None:
    observed: set[str] = set()
    for directory, dirnames, filenames in os.walk(candidate_root, followlinks=False):
        for dirname in dirnames:
            path = Path(directory) / dirname
            if path.is_symlink():
                raise CandidateError("written_tree_symlink_rejected")
        for filename in filenames:
            path = Path(directory) / filename
            if path.is_symlink() or not path.is_file():
                raise CandidateError("written_tree_type_rejected")
            relative = path.relative_to(candidate_root).as_posix()
            observed.add(relative)
            if relative not in expected or path.read_bytes() != expected[relative]:
                raise CandidateError("written_tree_content_mismatch")
            if stat.S_IMODE(os.lstat(path).st_mode) != 0o600:
                raise CandidateError("written_tree_mode_mismatch")
    if observed != set(expected):
        raise CandidateError("written_tree_membership_mismatch")


def build() -> dict[str, Any]:
    reviewer = load_reviewer()
    rows = load_bound_rows()
    payloads1, evidence1 = build_in_memory(rows, reviewer)
    payloads2, evidence2 = build_in_memory(rows, reviewer)
    if payloads1 != payloads2 or evidence1 != evidence2:
        raise CandidateError("deterministic_repeat_mismatch")
    manifest_rows, tree_digest = tree_manifest(payloads1)
    candidate_root = STAGING_ROOT / "candidate"
    if candidate_root.exists() or candidate_root.is_symlink():
        raise CandidateError("candidate_root_already_exists")
    for relative, payload in sorted(payloads1.items()):
        exclusive_write(candidate_root / relative, payload)
    verify_written_tree(candidate_root, payloads1)
    rows_after = load_bound_rows()
    if source_binding(rows_after) != EXPECTED_SOURCE_BINDING_DIGEST:
        raise CandidateError("source_changed_after_build")
    result = {
        "schema_version": "paishu-skill-health/memory-union-candidate-build-v1",
        "status": "PASS_STAGING_CANDIDATE_FROZEN",
        "plan_sha256": "sha256:" + EXPECTED_PLAN_SHA256,
        "plan_digest": EXPECTED_PLAN_DIGEST,
        "review_sha256": "sha256:" + EXPECTED_REVIEW_SHA256,
        "reviewer_sha256": "sha256:" + EXPECTED_REVIEWER_SHA256,
        "source_binding_digest": EXPECTED_SOURCE_BINDING_DIGEST,
        "candidate_root": str(candidate_root),
        "candidate_file_count": len(payloads1),
        "candidate_tree_digest": tree_digest,
        "candidate_manifest": manifest_rows,
        "candidate_evidence": evidence1,
        "deterministic_repeat_equal": True,
        "all_sources_unchanged": True,
        "all_candidates_utf8": True,
        "all_candidates_secret_clean": True,
        "all_candidates_no_loss": all(row["portable_no_loss"] and row["live_no_loss"] for row in evidence1),
        "all_live_only_compiled_not_copied": all(
            not row["candidate_is_direct_live_copy"]
            for row in evidence1
            if row["operation"] == "portable-owned-compiled-live-intake"
        ),
        "canonical_portable_writes": 0,
        "live_writes": 0,
        "current_writes": 0,
        "mutation_authority": False,
        "promotion_ready_for_separate_exact_plan": True,
    }
    exclusive_write(STAGING_ROOT / "CANDIDATE-BUILD-RESULT.json", json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n")
    evaluation = {
        "schema_version": "paishu-skill-health/memory-union-candidate-evaluation-v1",
        "status": "PASS_WAITING_PORTABLE_PROMOTION_APPROVAL",
        "candidate_tree_digest": tree_digest,
        "candidate_file_count": len(payloads1),
        "deterministic_repeat_equal": True,
        "utf8_passed": len(payloads1),
        "secret_clean_passed": len(payloads1),
        "no_loss_passed": len(payloads1),
        "source_hashes_unchanged": True,
        "symlink_count": 0,
        "canonical_portable_writes": 0,
        "live_writes": 0,
        "current_writes": 0,
        "next_safe_action": "Freeze an exact eight-target Canonical Portable promotion plan and stop for separate approval.",
    }
    exclusive_write(STAGING_ROOT / "CANDIDATE-EVALUATION.json", json.dumps(evaluation, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n")
    return result


def self_test() -> None:
    portable = "# Base\nalpha\nshared\n<!-- PAISHU_META updated_at=2026-08-01T00:00+08:00 -->\n"
    live = "# Base\nbeta\nshared\nbeta\n"
    candidate, evidence = compile_conflict("test.md", portable.encode(), live.encode())
    text = candidate.decode()
    positives = [
        evidence["portable_no_loss"],
        evidence["live_no_loss"],
        text.index("alpha") < text.index("PAISHU Live Intake Supplement"),
        text.rstrip().endswith("-->"),
        text.count("beta") >= 2,
        candidate.endswith(b"\n"),
    ]
    compiled, live_evidence = compile_live_only("live.md", b"# Live\nunique\n")
    negatives = [
        compiled != b"# Live\nunique\n",
        live_evidence["candidate_is_direct_live_copy"] is False,
        "direct_live_to_portable_copy=false" in compiled.decode(),
        safe_relative("folder/test.md") == "folder/test.md",
        source_binding([]) == sha256_bytes(b"[]"),
        len(missing_live_lines(["a"], ["a"])) == 0,
    ]
    adversarial = [
        missing_live_lines(["x"], ["x", "x"]) == ["x"],
        "PAISHU_UNION_SUPPLEMENT_BEGIN" in compile_conflict("x.md", b"marker\n", b"marker\nnew\n")[0].decode(),
        compile_live_only("x.md", b"# PAISHU Portable-Owned Compiled Memory Candidate\n")[1]["live_no_loss"],
        all(line_counter(compiled.decode())[line] >= count for line, count in line_counter("# Live\nunique\n").items()),
    ]
    for unsafe in ("../escape.md", "/absolute.md", "folder/../escape.md", "not-markdown.txt"):
        try:
            safe_relative(unsafe)
        except CandidateError:
            pass
        else:
            raise AssertionError(f"unsafe path accepted: {unsafe}")
    assert all(positives) and all(negatives) and all(adversarial)
    print(json.dumps({"status": "pass", "positive": 6, "negative": 6, "adversarial": 4, "unsafe_paths_rejected": 4}, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    if args.self_test == args.build:
        raise SystemExit("select exactly one of --self-test or --build")
    if args.self_test:
        self_test()
        return
    result = build()
    print(json.dumps({
        "status": result["status"],
        "candidate_file_count": result["candidate_file_count"],
        "candidate_tree_digest": result["candidate_tree_digest"],
        "deterministic_repeat_equal": result["deterministic_repeat_equal"],
        "all_sources_unchanged": result["all_sources_unchanged"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
