#!/usr/bin/env python3
"""Compile a no-authority, lossless G08 Portable-memory candidate.

The compiler consumes a fresh metadata-only preflight, creates proposed
Portable bytes only in an isolated candidate directory, and proves that every
same-path conflict retains both source line sequences.  It never writes a
Runtime root, updates a Queue, or creates an authorization.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any


MANIFEST_SCHEMA = "paishu-ceo-agent/g08-lossless-union-candidate-v1"
PLAN_SCHEMA = "paishu-ceo-agent/g08-memory-union-preflight-plan-v1"
AUDIT_SCHEMA = "paishu-ceo-agent/g08-memory-union-preflight-audit-v1"


class CandidateError(RuntimeError):
    """The preflight no longer supports an exact, lossless candidate."""


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CandidateError("cannot load candidate input") from exc
    if not isinstance(value, dict):
        raise CandidateError("candidate input must be an object")
    return value


def load_union(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if not resolved.is_file() or resolved.is_symlink():
        raise CandidateError("durable-memory executor must be a regular file")
    spec = importlib.util.spec_from_file_location("paishu_g08_union_candidate", resolved)
    if spec is None or spec.loader is None:
        raise CandidateError("cannot load durable-memory executor")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def safe_root(path: Path, label: str) -> Path:
    resolved = path.resolve(strict=True)
    if not path.is_absolute() or path.is_symlink() or not resolved.is_dir() or resolved.is_symlink():
        raise CandidateError(f"{label} must be an absolute non-symlink directory")
    return resolved


def is_subsequence(needle: list[str], haystack: list[str]) -> bool:
    index = 0
    for value in haystack:
        if index < len(needle) and needle[index] == value:
            index += 1
    return index == len(needle)


def lossless_supersequence(live_lines: list[str], portable_lines: list[str]) -> list[str]:
    """Merge two line sequences without dropping or reordering either source."""
    import difflib

    matcher = difflib.SequenceMatcher(a=live_lines, b=portable_lines, autojunk=False)
    merged: list[str] = []
    live_at = portable_at = 0
    for live_start, portable_start, length in matcher.get_matching_blocks():
        merged.extend(live_lines[live_at:live_start])
        merged.extend(portable_lines[portable_at:portable_start])
        merged.extend(live_lines[live_start:live_start + length])
        live_at, portable_at = live_start + length, portable_start + length
    if not is_subsequence(live_lines, merged) or not is_subsequence(portable_lines, merged):
        raise CandidateError("lossless merge proof failed")
    return merged


def write_new(path: Path, payload: bytes, mode: int = 0o600) -> None:
    if path.exists() or path.is_symlink():
        raise CandidateError("candidate output already exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temp_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def safe_candidate_root(path: Path, live_root: Path, portable_root: Path) -> Path:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise CandidateError("candidate root must be a new absolute path")
    parent = path.parent.resolve(strict=True)
    if parent.is_relative_to(live_root) or parent.is_relative_to(portable_root):
        raise CandidateError("candidate root cannot be a Runtime root")
    path.mkdir(mode=0o700)
    return path.resolve(strict=True)


def verify_fresh_preflight(union: Any, audit: dict[str, Any], live_root: Path, portable_root: Path) -> None:
    if audit.get("schema_version") != AUDIT_SCHEMA or audit.get("memory_mutation_performed") is not False:
        raise CandidateError("preflight audit contract mismatch")
    inventories = audit.get("inventories")
    if not isinstance(inventories, dict):
        raise CandidateError("preflight inventory is missing")
    live, portable = union.inventory(live_root), union.inventory(portable_root)
    expected = {
        "live_count": len(live),
        "portable_count": len(portable),
        "live_sha256": union.inventory_digest(live),
        "portable_sha256": union.inventory_digest(portable),
    }
    if inventories != expected:
        raise CandidateError("memory roots drifted since the frozen preflight")


def compile_candidate(
    union: Any, audit: dict[str, Any], plan: dict[str, Any], live_root: Path,
    portable_root: Path, candidate_root: Path,
) -> dict[str, Any]:
    if plan.get("schema_version") != PLAN_SCHEMA or plan.get("mutation_authority") is not False:
        raise CandidateError("preflight plan contract mismatch")
    if plan.get("source_audit_sha256") != audit.get("audit_sha256"):
        raise CandidateError("preflight plan/audit binding mismatch")
    verify_fresh_preflight(union, audit, live_root, portable_root)
    target_root = candidate_root / "portable-memory"
    target_root.mkdir(mode=0o700)
    rows: list[dict[str, Any]] = []
    for item in audit.get("items", []):
        if not isinstance(item, dict):
            raise CandidateError("invalid preflight item")
        relative = item.get("relative_path")
        classification = item.get("classification")
        privacy = item.get("privacy")
        if not isinstance(relative, str) or classification not in {"live_only", "same_path_conflict"}:
            continue
        if not isinstance(privacy, dict) or privacy.get("live") != "pass":
            raise CandidateError("candidate source did not pass the frozen privacy gate")
        content_class = item.get("content_class")
        if not isinstance(content_class, str):
            raise CandidateError("candidate content class is missing")
        union._safe_relative(relative)
        live_path, portable_path = live_root / relative, portable_root / relative
        union._privacy_check(live_path, relative, content_class)
        destination = target_root / relative
        if classification == "live_only":
            payload = live_path.read_bytes()
            proof = {"live_source_subsequence_preserved": True, "portable_source_absent": True}
        else:
            if privacy.get("portable") != "pass":
                raise CandidateError("conflicting Portable source did not pass the frozen privacy gate")
            union._privacy_check(portable_path, relative, content_class)
            try:
                live_lines = live_path.read_text(encoding="utf-8").splitlines(keepends=True)
                portable_lines = portable_path.read_text(encoding="utf-8").splitlines(keepends=True)
            except UnicodeDecodeError as exc:
                raise CandidateError("conflict candidate is not UTF-8 text") from exc
            merged = lossless_supersequence(live_lines, portable_lines)
            payload = "".join(merged).encode("utf-8")
            proof = {
                "live_source_subsequence_preserved": is_subsequence(live_lines, merged),
                "portable_source_subsequence_preserved": is_subsequence(portable_lines, merged),
            }
        write_new(destination, payload)
        rows.append({
            "id": item.get("id"),
            "relative_path": relative,
            "classification": classification,
            "content_class": content_class,
            "candidate_target_realpath": str((portable_root / relative).resolve(strict=False)),
            "candidate_sha256": sha256_bytes(payload),
            "candidate_bytes": len(payload),
            "source_hashes": item.get("before"),
            "proof": proof,
        })
    if not rows:
        raise CandidateError("preflight contains no Portable A3 candidate targets")
    body = {
        "schema_version": MANIFEST_SCHEMA,
        "source_audit_sha256": audit["audit_sha256"],
        "source_plan_sha256": plan.get("plan_sha256"),
        "candidate_root": str(candidate_root),
        "target_root": str(target_root),
        "entry_count": len(rows),
        "entries": rows,
        "mutation_authority": False,
        "runtime_mutation_performed": False,
        "live_or_portable_runtime_written": False,
        "delete_allowed": False,
        "next_required_gate": "fresh exact A3 approval and prehash validation before Portable promotion",
    }
    return {**body, "manifest_sha256": sha256_bytes(canonical_json(body))}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--union-script", type=Path, required=True)
    parser.add_argument("--live-root", type=Path, required=True)
    parser.add_argument("--portable-root", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args(argv)
    live_root, portable_root = safe_root(args.live_root, "live root"), safe_root(args.portable_root, "portable root")
    manifest_parent = args.manifest.parent.resolve(strict=True)
    if (
        not args.manifest.is_absolute() or args.manifest.exists()
        or not manifest_parent.is_dir()
        or manifest_parent.is_relative_to(live_root)
        or manifest_parent.is_relative_to(portable_root)
    ):
        raise CandidateError("manifest must be a new absolute path")
    audit, plan, union = load_json(args.audit.resolve(strict=True)), load_json(args.plan.resolve(strict=True)), load_union(args.union_script)
    candidate_root = safe_candidate_root(args.candidate_root, live_root, portable_root)
    try:
        manifest = compile_candidate(union, audit, plan, live_root, portable_root, candidate_root)
        write_new(args.manifest, canonical_json(manifest))
    except Exception:
        # Candidate-only trees are safe to remove before publication; Runtime
        # roots are never touched and remain outside this rollback scope.
        import shutil
        shutil.rmtree(candidate_root, ignore_errors=True)
        raise
    print(json.dumps({
        "ok": True,
        "entry_count": manifest["entry_count"],
        "manifest_sha256": manifest["manifest_sha256"],
        "candidate_root": str(candidate_root),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
