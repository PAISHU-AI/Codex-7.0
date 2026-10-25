"""Pure byte-preserving pair decisions; explicit CLI inputs yield metadata only."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
from typing import Any
from uuid import UUID

REVIEW_TRUST = "caller_declared_semantic_review_not_independently_verified"
VALIDITIES = {"verified_valid", "verified_invalid", "unknown"}
_META_LINE = re.compile(rb"[a-z][a-z0-9_]*: [^\r\n]+(?:\r?\n)?\Z")
_ROLLOUT_LINE = re.compile(rb"(rollout_path: )([^\r\n]+)(\r?\n)?\Z")
_ROLLOUT_KEYS = re.compile(rb"(?m)^[ \t]*(?:-[ \t]+)?rollout_path[ \t]*:")
_TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})\Z")


def _hash(value: bytes | None) -> str | None:
    return hashlib.sha256(value).hexdigest() if value is not None else None


def _path_identity(value: str) -> None:
    if (not isinstance(value, str) or not value or "\x00" in value or "\\" in value
            or PurePosixPath(value).is_absolute() or ".." in PurePosixPath(value).parts
            or str(PurePosixPath(value)) != value or value == "."):
        raise ValueError("relative_path must be an exact normalized relative identifier")


def _rollout_comparison_bytes(relative_path: str, raw: bytes) -> bytes | None:
    """Mask one opening metadata value, preserving every other byte and newline."""
    path = PurePosixPath(relative_path)
    if path.parts[0] != "rollout_summaries" or len(path.parts) != 2 or path.suffix != ".md":
        return None
    if len(_ROLLOUT_KEYS.findall(raw)) != 1:
        return None
    lines = raw.splitlines(keepends=True)
    fields = {}
    rollout_index = None
    for index, line in enumerate(lines):
        if line in (b"\n", b"\r\n"):
            break
        if not _META_LINE.fullmatch(line):
            return None
        key, value = line.rstrip(b"\r\n").split(b": ", 1)
        key_text = key.decode("ascii")
        if (key_text in fields or not value or b"\x00" in value
                or key not in (b"cwd", b"rollout_path") and value != value.strip()):
            return None
        try:
            fields[key_text] = value.decode("utf-8")
        except UnicodeDecodeError:
            return None
        if key == b"rollout_path":
            rollout_index = index
    else:
        return None  # An opening header needs a blank separator from the body.
    ids = {"thread_id", "rollout_id"}.intersection(fields)
    if len(ids) != 1 or set(fields) != ids | {"updated_at", "rollout_path", "cwd"}:
        return None
    try:
        identifier = fields[next(iter(ids))]
        if str(UUID(identifier)) != identifier.lower():
            return None
        _instant(fields["updated_at"])
    except (ValueError, TypeError):
        return None
    if not fields["cwd"].startswith("/") or not fields["rollout_path"].startswith("/"):
        return None
    match = _ROLLOUT_LINE.fullmatch(lines[rollout_index])
    # This comparison view is never returned as an active document.
    lines[rollout_index] = match[1] + b"<rollout-path-comparison-only>" + (match[3] or b"")
    return b"".join(lines)


def _instant(value: Any) -> datetime:
    if not isinstance(value, str) or not _TIMESTAMP.fullmatch(value):
        raise ValueError("review timestamps require timezone-aware ISO-8601")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _review_selection(relative_path: str, hashes: dict, review: Any) -> tuple[str | None, str]:
    if not isinstance(review, dict) or set(review) != {"relative_path", "scope", "as_of", "left", "right"}:
        raise ValueError("review fields must be relative_path, scope, as_of, left, right")
    scope = review["scope"]
    if review["relative_path"] != relative_path or not isinstance(scope, str) or not scope.strip():
        raise ValueError("review path and declared scope must bind this pair")
    as_of = _instant(review["as_of"])
    sides = {}
    fields = {"sha256", "scope", "validity", "effective_at", "reviewed_at", "evidence_id", "reason"}
    for name in ("left", "right"):
        row = review[name]
        if not isinstance(row, dict) or set(row) != fields:
            raise ValueError("each review side requires exact SHA, scope, validity, dates, evidence_id, reason")
        if hashes[name] is None or row["sha256"] != hashes[name] or row["scope"] != scope:
            raise ValueError("review SHA or same-scope binding mismatch")
        if not isinstance(row["validity"], str) or row["validity"] not in VALIDITIES:
            raise ValueError("review validity is invalid")
        valid = row["validity"] != "unknown"
        if valid and any(not isinstance(row[key], str) or not row[key].strip() for key in ("evidence_id", "reason")):
            raise ValueError("verified validity needs caller-declared evidence_id and reason")
        if not valid and any(row[key] is not None and not isinstance(row[key], str)
                             for key in ("evidence_id", "reason")):
            raise ValueError("unknown review evidence must be text or None")
        effective = _instant(row["effective_at"]) if row["effective_at"] is not None else None
        reviewed = _instant(row["reviewed_at"]) if row["reviewed_at"] is not None else None
        if valid and reviewed is None or row["validity"] == "verified_valid" and effective is None:
            raise ValueError("verified validity requires reviewed_at; valid evidence requires effective_at")
        if effective is not None and reviewed is None:
            raise ValueError("effective_at requires reviewed_at")
        if reviewed is not None and (reviewed > as_of or effective is not None and effective > reviewed):
            raise ValueError("review dates must satisfy effective_at <= reviewed_at <= as_of")
        sides[name] = (row["validity"], effective)
    left, right = sides["left"], sides["right"]
    if "unknown" in (left[0], right[0]):
        return None, "hold_unknown_validity"
    if left[0] == right[0] == "verified_invalid":
        return None, "hold_both_invalid"
    if left[0] != right[0]:
        return ("left" if left[0] == "verified_valid" else "right"), "declared_valid_over_invalid"
    if left[1] == right[1]:
        return None, "hold_equal_effective_at_conflict"
    return ("left" if left[1] > right[1] else "right"), "declared_strictly_newer_valid_evidence"


def resolve_pair(relative_path: str, left_bytes: bytes | None, right_bytes: bytes | None,
                 review: dict | None = None) -> dict:
    """Classify and optionally select unchanged input bytes; never merge or apply.

    Every provided original remains complete in retained_inputs. Semantic review
    is a bound caller assertion, not authenticated evidence or write authority.
    """
    _path_identity(relative_path)
    if any(value is not None and not isinstance(value, bytes) for value in (left_bytes, right_bytes)):
        raise TypeError("pair inputs must each be bytes or None")
    if left_bytes is None and right_bytes is None:
        raise ValueError("at least one original input is required")
    hashes = {"left": _hash(left_bytes), "right": _hash(right_bytes)}
    raw_equal = left_bytes is not None and right_bytes is not None and left_bytes == right_bytes
    selected, reason, review_status = None, "hold_review_required", "not_provided"
    if raw_equal:
        classification, selected, reason = "raw_identical", "left", "raw_bytes_identical"
        review_status = "not_needed"
    elif right_bytes is None:
        classification, selected, reason = "left_only", "left", "single_input_preserved"
        review_status = "not_needed"
    elif left_bytes is None:
        classification, selected, reason = "right_only", "right", "single_input_preserved"
        review_status = "not_needed"
    else:
        left_comparison = _rollout_comparison_bytes(relative_path, left_bytes)
        right_comparison = _rollout_comparison_bytes(relative_path, right_bytes)
        classification = ("metadata_only_rollout_path" if left_comparison is not None
                          and left_comparison == right_comparison else "content_conflict")
        if review is not None:
            try:
                selected, reason = _review_selection(relative_path, hashes, review)
                review_status = "caller_declared_structure_and_binding_valid"
            except (ValueError, TypeError, KeyError) as exc:
                reason, review_status = "hold_invalid_review: " + str(exc), "invalid"
    retained = {"left": left_bytes, "right": right_bytes}
    return {"relative_path": relative_path, "classification": classification, "raw_equal": raw_equal,
            "sha256": hashes, "decision": "select" if selected is not None else "hold",
            "selected_side": selected, "selected_bytes": retained[selected] if selected is not None else None,
            "retained_inputs": retained, "decision_reason": reason, "review_status": review_status,
            "review_trust": REVIEW_TRUST, "semantic_merge_verified": False,
            "preservation": "bytes_retained_only", "mutation_authority": False}


def _unique_object(rows):
    result = {}
    for key, value in rows:
        if key in result:
            raise ValueError("duplicate review JSON key: " + key)
        result[key] = value
    return result


def _input_identity(info: os.stat_result) -> tuple[int, ...]:
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def _read_regular(path: Path, bindings: list | None = None) -> bytes:
    """Read one stable observed identity, without final symlinks or FIFO blocking."""
    if not hasattr(os, "O_NOFOLLOW"):
        raise ValueError("regular-input nofollow support is unavailable")
    named_before = _input_identity(path.lstat())
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        before = os.fstat(fd)
        identity = _input_identity(before)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("CLI inputs must be regular files")
        if identity != named_before:
            raise ValueError("CLI input identity changed before read")
        chunks = []
        while chunk := os.read(fd, 1024 * 1024):
            chunks.append(chunk)
        raw = b"".join(chunks)
        if (_input_identity(os.fstat(fd)) != identity
                or _input_identity(path.lstat()) != identity or len(raw) != before.st_size):
            raise ValueError("CLI input identity changed during read")
        if bindings is not None:
            bindings.append((path, identity))
        return raw
    finally:
        os.close(fd)


def _recheck_inputs(bindings: list) -> None:
    # Preserve every observation, including repeated paths and aliases.
    for path, identity in bindings:
        if _input_identity(path.lstat()) != identity:
            raise ValueError("CLI input identity changed before preview output")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Explicit-input memory-pair metadata preview only")
    parser.add_argument("--relative-path", required=True)
    parser.add_argument("--left", type=Path)
    parser.add_argument("--right", type=Path)
    parser.add_argument("--review", type=Path)
    args = parser.parse_args(argv)
    if args.left is None and args.right is None:
        parser.error("provide at least one explicit --left or --right input")
    try:
        bindings = []
        review = json.loads(_read_regular(args.review, bindings), object_pairs_hook=_unique_object) if args.review else None
        if review is not None and isinstance(review, dict) and "as_of" in review:
            if _instant(review["as_of"]) > datetime.now(timezone.utc):
                raise ValueError("CLI review as_of cannot be later than current UTC")
        left = _read_regular(args.left, bindings) if args.left else None
        right = _read_regular(args.right, bindings) if args.right else None
        result = resolve_pair(args.relative_path, left, right, review)
        preview = {key: value for key, value in result.items() if key not in ("selected_bytes", "retained_inputs")}
        preview["input_sizes"] = {"left": len(left) if left is not None else None,
                                  "right": len(right) if right is not None else None}
        preview["writes_performed"] = False
        output = json.dumps(preview, ensure_ascii=False, sort_keys=True)
        _recheck_inputs(bindings)
        print(output)
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print(json.dumps({"status": "rejected", "reason": str(exc), "writes_performed": False}), file=__import__("sys").stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
