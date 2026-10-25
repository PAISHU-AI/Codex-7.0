#!/usr/bin/env python3
"""Create a read-only three-way merge plan for a daily asset package."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--delivery-dir", required=True)
    parser.add_argument("--target-root", required=True)
    return parser.parse_args()


def read_json(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"invalid_json={path}: {exc}") from exc
    if not isinstance(value, dict):
        raise SystemExit(f"invalid_json_object={path}")
    return value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_relative(value: object) -> Path:
    if not isinstance(value, str):
        raise SystemExit("invalid_manifest_path")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or "." in path.parts:
        raise SystemExit(f"unsafe_manifest_path={value}")
    return path


def target_hash(root: Path, relative: Path) -> str | None:
    path = root / relative
    if not path.exists():
        return None
    if not path.is_file() or path.is_symlink():
        return "<blocked-non-file>"
    return sha256_file(path)


def main() -> int:
    args = parse_args()
    delivery = Path(args.delivery_dir).resolve()
    target_root = Path(args.target_root).resolve()
    payloads = [path for path in delivery.iterdir() if path.is_dir() and not path.name.startswith(".")] if delivery.is_dir() else []
    if len(payloads) != 1:
        raise SystemExit("payload_directory_required")
    payload = payloads[0]
    profile = read_json(payload / "PACKAGE_PROFILE.json")
    if profile.get("profile") != "daily" or not isinstance(profile.get("merge_plan_id"), str):
        raise SystemExit("daily_profile_required")
    baseline = read_json(payload / "BASE-STATE.json")
    base_files = baseline.get("files") if isinstance(baseline.get("files"), dict) else {}
    manifest = read_json(payload / "MANIFEST.json")
    deletions = read_json(payload / "DELETE-MANIFEST.json")
    entries = manifest.get("entries") if isinstance(manifest.get("entries"), list) else []
    deletes = deletions.get("entries") if isinstance(deletions.get("entries"), list) else []

    plan_entries: list[dict[str, object]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise SystemExit("invalid_manifest_entry")
        relative = safe_relative(entry.get("path"))
        source = payload / "delta" / relative
        source_hash = entry.get("sha256")
        if not isinstance(source_hash, str) or not source.is_file() or sha256_file(source) != source_hash:
            raise SystemExit(f"invalid_delta_entry={relative.as_posix()}")
        baseline_entry = base_files.get(relative.as_posix())
        baseline_hash = baseline_entry.get("sha256") if isinstance(baseline_entry, dict) else None
        current_hash = target_hash(target_root, relative)
        if current_hash == source_hash:
            classification = "already_applied"
        elif baseline_hash is None and current_hash is None:
            classification = "safe_add"
        elif baseline_hash is not None and current_hash == baseline_hash:
            classification = "safe_update"
        elif current_hash == "<blocked-non-file>":
            classification = "blocked_target_non_file"
        elif baseline_hash is None:
            classification = "conflict_target_add"
        else:
            classification = "conflict_diverged"
        plan_entries.append({"path": relative.as_posix(), "operation": "upsert", "classification": classification})

    for entry in deletes:
        if not isinstance(entry, dict):
            raise SystemExit("invalid_delete_entry")
        relative = safe_relative(entry.get("path"))
        baseline_entry = base_files.get(relative.as_posix())
        baseline_hash = baseline_entry.get("sha256") if isinstance(baseline_entry, dict) else None
        current_hash = target_hash(target_root, relative)
        if current_hash is None:
            classification = "already_absent"
        elif baseline_hash is not None and current_hash == baseline_hash:
            classification = "delete_proposed"
        elif current_hash == "<blocked-non-file>":
            classification = "blocked_target_non_file"
        else:
            classification = "conflict_delete_diverged"
        plan_entries.append({"path": relative.as_posix(), "operation": "delete", "classification": classification})

    plan_entries.sort(key=lambda item: (str(item["path"]), str(item["operation"])))
    counts: dict[str, int] = {}
    for entry in plan_entries:
        key = str(entry["classification"])
        counts[key] = counts.get(key, 0) + 1
    print(json.dumps({
        "mode": "dry-run",
        "plan_id": profile["merge_plan_id"],
        "base_state_fingerprint": profile.get("base_state_fingerprint"),
        "result_state_fingerprint": profile.get("result_state_fingerprint"),
        "entries": plan_entries,
        "counts": counts,
        "writes_performed": False,
    }, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
