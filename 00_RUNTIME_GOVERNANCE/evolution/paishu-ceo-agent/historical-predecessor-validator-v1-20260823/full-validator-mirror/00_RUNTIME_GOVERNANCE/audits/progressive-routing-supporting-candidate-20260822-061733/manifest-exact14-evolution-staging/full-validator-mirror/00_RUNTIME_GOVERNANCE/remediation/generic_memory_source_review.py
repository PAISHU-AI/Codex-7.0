#!/usr/bin/env python3
"""Create a redacted, content-safe Portable/Live memory-source review.

The runner reads memory bytes only to calculate hashes and bounded signal classes.
It never decodes, prints, or persists memory prose, path names, tokens, or excerpts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA = "paishu-governance/generic-memory-source-review-v1"
CHUNK_SIZE = 64 * 1024
# Keep this conservative category rule aligned with the currently approved
# source-review inventory: route/skill/current surfaces require an exact binding.
PROTECTED_PATH_TOKENS = frozenset({"skill", "route", "current"})
SIGNAL_PATTERNS = {
    "private_key": re.compile(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
    "aws_access_key": re.compile(rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "github_token": re.compile(rb"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
    "authorization_bearer": re.compile(rb"(?i)authorization\s*:\s*bearer\s+[^\s]{12,}"),
    "generic_secret_assignment": re.compile(
        rb"(?i)\b(?:api[_-]?key|secret|token|password)\b\s*[:=]\s*['\"]?[^\s'\"]{16,}"
    ),
}


class ReviewError(RuntimeError):
    """Raised for a fail-closed source-review precondition."""


def _canonical_directory(raw: str) -> Path:
    path = Path(raw)
    if not path.is_absolute():
        raise ReviewError("memory root must be absolute")
    if path.is_symlink() or not path.is_dir():
        raise ReviewError("memory root must be a non-symlink directory")
    resolved = path.resolve(strict=True)
    if resolved != path:
        raise ReviewError("memory root must already be canonical")
    return path


def _stable_tuple(st: os.stat_result) -> tuple[int, int, int, int, int, int]:
    return (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns)


def _path_digest(relative_path: str) -> str:
    return hashlib.sha256(relative_path.encode("utf-8")).hexdigest()


def _protected(relative_path: str) -> bool:
    normalized = relative_path.lower().replace("\\", "/")
    return any(token in normalized for token in PROTECTED_PATH_TOKENS)


def _stream_record(root: Path, relative_path: str) -> dict[str, Any]:
    path = root / relative_path
    before = os.lstat(path)
    if stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode):
        raise ReviewError("memory entry must be a regular non-symlink file")

    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(path, flags)
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or _stable_tuple(before)[:2] != _stable_tuple(opened)[:2]:
            raise ReviewError("memory entry changed before safe open")

        digest = hashlib.sha256()
        found: set[str] = set()
        tail = b""
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            while True:
                chunk = stream.read(CHUNK_SIZE)
                if not chunk:
                    break
                digest.update(chunk)
                sample = tail + chunk
                for signal_name, pattern in SIGNAL_PATTERNS.items():
                    if signal_name not in found and pattern.search(sample):
                        found.add(signal_name)
                tail = sample[-512:]
        after_open = os.fstat(descriptor)
    finally:
        os.close(descriptor)
    after = os.lstat(path)
    if _stable_tuple(before) != _stable_tuple(after_open) or _stable_tuple(before) != _stable_tuple(after):
        raise ReviewError("memory entry changed while being reviewed")

    return {
        "path_sha256": _path_digest(relative_path),
        "sha256": digest.hexdigest(),
        "size": before.st_size,
        "mode": f"{stat.S_IMODE(before.st_mode):04o}",
        "secret_signal_types": sorted(found),
    }


def scan_root(raw_root: str) -> dict[str, Any]:
    """Return a redacted inventory keyed internally by relative path."""
    root = _canonical_directory(raw_root)
    records: dict[str, dict[str, Any]] = {}

    def walk(directory: Path, prefix: str) -> None:
        with os.scandir(directory) as entries:
            for entry in sorted(entries, key=lambda item: item.name):
                relative = f"{prefix}/{entry.name}" if prefix else entry.name
                if ".git" in relative.split("/"):
                    continue
                entry_stat = entry.stat(follow_symlinks=False)
                if stat.S_ISLNK(entry_stat.st_mode):
                    raise ReviewError("memory tree contains a symlink")
                if stat.S_ISDIR(entry_stat.st_mode):
                    walk(Path(entry.path), relative)
                elif stat.S_ISREG(entry_stat.st_mode):
                    records[relative] = _stream_record(root, relative)
                else:
                    raise ReviewError("memory tree contains a non-regular entry")

    walk(root, "")
    digest_rows = [
        {
            "path_sha256": record["path_sha256"],
            "sha256": record["sha256"],
            "size": record["size"],
            "mode": record["mode"],
        }
        for _, record in sorted(records.items())
    ]
    inventory_digest = hashlib.sha256(
        json.dumps(digest_rows, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {"records": records, "count": len(records), "inventory_sha256": inventory_digest}


def _side(record: dict[str, Any] | None) -> dict[str, Any]:
    if record is None:
        return {"present": False}
    return {
        "present": True,
        "sha256": record["sha256"],
        "size": record["size"],
        "mode": record["mode"],
        "secret_signal_types": record["secret_signal_types"],
    }


def _recommendation(kind: str, protected: bool, signals: set[str]) -> tuple[str, str]:
    if signals:
        return "BLOCKED_PRIVACY_NO_MUTATION", "blocked_privacy"
    if protected:
        return "REQUIRES_EXACT_PROTECTED_BINDING", "requires_protected_binding"
    if kind == "portable_only":
        return "PORTABLE_TO_LIVE_MIRROR", "approved_candidate"
    if kind == "live_only":
        return "PROMOTE_TO_PORTABLE_THEN_MIRROR", "approved_candidate"
    if kind == "same_path_conflict":
        return "PORTABLE_OVERWRITE_LIVE", "approved_candidate"
    raise ReviewError("unknown difference class")


def review(portable_root: str, live_root: str) -> dict[str, Any]:
    portable = scan_root(portable_root)
    live = scan_root(live_root)
    portable_records: dict[str, dict[str, Any]] = portable["records"]
    live_records: dict[str, dict[str, Any]] = live["records"]
    differences: list[dict[str, Any]] = []
    class_counts = {"portable_only": 0, "live_only": 0, "same_path_conflict": 0}
    decision_counts = {
        "approved_candidate": 0,
        "requires_protected_binding": 0,
        "blocked_privacy": 0,
    }
    protected_count = 0

    for relative_path in sorted(set(portable_records) | set(live_records)):
        portable_record = portable_records.get(relative_path)
        live_record = live_records.get(relative_path)
        if portable_record is None:
            kind = "live_only"
        elif live_record is None:
            kind = "portable_only"
        elif portable_record["sha256"] != live_record["sha256"]:
            kind = "same_path_conflict"
        else:
            continue
        is_protected = _protected(relative_path)
        all_signals = set((portable_record or {}).get("secret_signal_types", [])) | set(
            (live_record or {}).get("secret_signal_types", [])
        )
        recommendation, decision = _recommendation(kind, is_protected, all_signals)
        class_counts[kind] += 1
        decision_counts[decision] += 1
        protected_count += int(is_protected)
        differences.append(
            {
                "target_id": _path_digest(relative_path),
                "difference_class": kind,
                "protected_category": is_protected,
                "portable": _side(portable_record),
                "live": _side(live_record),
                "recommendation": recommendation,
                "decision": decision,
            }
        )

    return {
        "schema": SCHEMA,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "privacy": {
            "raw_memory_output": False,
            "memory_prose_persisted": False,
            "path_names_persisted": False,
            "content_classification": "hash_and_bounded_signal_types_only",
        },
        "snapshots": {
            "portable": {"file_count": portable["count"], "inventory_sha256": portable["inventory_sha256"]},
            "live": {"file_count": live["count"], "inventory_sha256": live["inventory_sha256"]},
        },
        "difference_summary": {
            "total": len(differences),
            "classes": class_counts,
            "protected_categories": protected_count,
            "decisions": decision_counts,
        },
        "targets": differences,
        "closure_gate": {
            "portable_or_live_write_authorized": False,
            "requires_exact_target_bindings": True,
            "requires_platform_permission_for_live_home_write": True,
            "blocked_by_privacy_signal": decision_counts["blocked_privacy"] > 0,
        },
    }


def validate_document(document: dict[str, Any], expected: dict[str, int]) -> None:
    if document.get("schema") != SCHEMA:
        raise ReviewError("unexpected source-review schema")
    summary = document["difference_summary"]
    observed = {
        "difference_count": summary["total"],
        "portable_only": summary["classes"]["portable_only"],
        "live_only": summary["classes"]["live_only"],
        "same_path_conflict": summary["classes"]["same_path_conflict"],
        "protected_categories": summary["protected_categories"],
    }
    for key, value in expected.items():
        if value is not None and observed[key] != value:
            raise ReviewError(f"expected {key}={value}, observed {observed[key]}")
    for target in document["targets"]:
        if set(target) != {
            "target_id",
            "difference_class",
            "protected_category",
            "portable",
            "live",
            "recommendation",
            "decision",
        }:
            raise ReviewError("target record contains a non-redacted field")


def write_exclusive(document: dict[str, Any], output_path: str) -> str:
    output = Path(output_path)
    if not output.is_absolute() or output.parent.is_symlink() or not output.parent.is_dir():
        raise ReviewError("output parent must be an existing non-symlink directory")
    if output.exists() or output.is_symlink():
        raise ReviewError("output path must be absent")
    payload = (json.dumps(document, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portable-root", required=True)
    parser.add_argument("--live-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--expect-differences", type=int)
    parser.add_argument("--expect-portable-only", type=int)
    parser.add_argument("--expect-live-only", type=int)
    parser.add_argument("--expect-conflicts", type=int)
    parser.add_argument("--expect-protected", type=int)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    try:
        document = review(args.portable_root, args.live_root)
        validate_document(
            document,
            {
                "difference_count": args.expect_differences,
                "portable_only": args.expect_portable_only,
                "live_only": args.expect_live_only,
                "same_path_conflict": args.expect_conflicts,
                "protected_categories": args.expect_protected,
            },
        )
        digest = write_exclusive(document, args.output)
    except (OSError, ReviewError, ValueError) as exc:
        print(f"source-review failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"output_sha256": digest, "targets": document["difference_summary"]["total"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
