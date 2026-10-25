#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json"
RESULT_DIR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968"
APPLY_REPORT = RESULT_DIR / "G08-KIMI-V8-MEMORY-APPLY-REPORT.json"
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
TASKS = [
    "REMEDIATE-SLICE-084b01a15005710afcf952e950ccac01",
    "REMEDIATE-SLICE-40867d3c24cb215e26b50ff8632845b8",
]


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    if not path.exists():
        return "missing"
    if path.is_symlink():
        raise RuntimeError(f"refuse symlink target: {path}")
    if path.is_file():
        return sha256_file(path)
    if not path.is_dir():
        raise RuntimeError(f"unsupported target: {path}")
    rows: list[list[str]] = []
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise RuntimeError(f"refuse symlink in tree: {item}")
        if item.is_file():
            rows.append([item.relative_to(path).as_posix(), sha256_file(item)])
    return sha256_bytes(canonical_json(rows))


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def git_blob(rel: str) -> bytes | None:
    try:
        return subprocess.check_output(
            ["git", "-C", str(PORTABLE), "show", f"HEAD:{rel}"],
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        return None


def scan_sources(wanted: set[str]) -> dict[str, list[Path]]:
    found = {item: [] for item in wanted}
    for root in (PROJECT, LIVE):
        if not root.exists():
            continue
        for path in root.rglob("*"):
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                if path.stat().st_size > 8_000_000:
                    continue
                digest = sha256_file(path)
            except (OSError, PermissionError):
                continue
            if digest in found:
                found[digest].append(path)
    return found


def rel_to_portable(path: Path) -> str | None:
    try:
        return path.relative_to(PORTABLE).as_posix()
    except ValueError:
        return None


def build_posthash_map(report: dict[str, Any]) -> dict[str, str]:
    values: dict[str, str] = {}
    for item in report.get("operations", []):
        target = item.get("target")
        post = item.get("target_post_hash")
        if isinstance(target, str) and isinstance(post, str):
            values[target] = post
    return values


def remove_path(path: Path, *, apply: bool) -> str:
    if not path.exists():
        return "already_missing"
    if path.is_symlink():
        raise RuntimeError(f"refuse symlink deletion: {path}")
    if apply:
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
    return "delete_to_missing"


def restore_file_from_bytes(path: Path, data: bytes, *, apply: bool) -> str:
    if path.exists() and path.is_dir():
        raise RuntimeError(f"target is directory, expected file: {path}")
    if apply:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".restore-tmp")
        tmp.write_bytes(data)
        tmp.replace(path)
    return "restore_file"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["dry-run", "apply"], required=True)
    args = parser.parse_args()
    apply = args.mode == "apply"
    queue = load_json(QUEUE)
    report = load_json(APPLY_REPORT)
    posthash = build_posthash_map(report)

    targets: dict[str, str] = {}
    for task_id in TASKS:
        task = queue["tasks"][task_id]
        if task.get("status") != "RUNNING":
            raise RuntimeError(f"{task_id} must be RUNNING for compensation")
        targets.update(task["approval"]["current_pre_hashes"])

    wanted = {value for value in targets.values() if value != "missing"}
    found = scan_sources(wanted)
    operations: list[dict[str, Any]] = []
    errors: list[str] = []

    for raw, expected in targets.items():
        path = Path(raw)
        current = sha256_path(path)
        item: dict[str, Any] = {
            "target": raw,
            "expected_pre_hash": expected,
            "current_hash_before_compensation": current,
        }
        if current == expected:
            item["status"] = "UNCHANGED"
            item["action"] = "none"
            operations.append(item)
            continue
        try:
            if expected == "missing":
                applied_post = posthash.get(raw)
                if applied_post is None:
                    raise RuntimeError("no apply report posthash for missing-state target")
                if current != applied_post:
                    raise RuntimeError(f"current hash does not match apply posthash: {current} != {applied_post}")
                item["action"] = remove_path(path, apply=apply)
            else:
                data: bytes | None = None
                source = None
                rel = rel_to_portable(path)
                if rel is not None:
                    blob = git_blob(rel)
                    if blob is not None and sha256_bytes(blob) == expected:
                        data = blob
                        source = f"git:portable-memory:HEAD:{rel}"
                if data is None:
                    for candidate in found.get(expected, []):
                        if candidate == path:
                            continue
                        if candidate.is_file() and sha256_file(candidate) == expected:
                            data = candidate.read_bytes()
                            source = str(candidate)
                            break
                if data is None:
                    raise RuntimeError("exact preimage source not found")
                item["source"] = source
                item["action"] = restore_file_from_bytes(path, data, apply=apply)
            item["hash_after_compensation"] = sha256_path(path) if apply else "dry-run"
            item["status"] = "COMPENSATED" if apply else "DRY_RUN_OK"
        except Exception as exc:
            item["status"] = "ERROR"
            item["error"] = str(exc)
            errors.append(f"{raw}: {exc}")
        operations.append(item)

    final_mismatches = []
    if apply:
        for raw, expected in targets.items():
            observed = sha256_path(Path(raw))
            if observed != expected:
                final_mismatches.append({"target": raw, "expected": expected, "observed": observed})

    output = {
        "schema_version": "paishu/kimi-v8-g08-compensation-report-v1",
        "generated_at": utc_now(),
        "mode": args.mode,
        "apply_report": str(APPLY_REPORT),
        "counts": {
            "targets": len(targets),
            "unchanged": sum(1 for item in operations if item["status"] == "UNCHANGED"),
            "compensated": sum(1 for item in operations if item["status"] == "COMPENSATED"),
            "dry_run_ok": sum(1 for item in operations if item["status"] == "DRY_RUN_OK"),
            "errors": len(errors),
            "final_mismatches": len(final_mismatches),
        },
        "errors": errors,
        "final_mismatches": final_mismatches,
        "operations": operations,
    }
    out_path = RESULT_DIR / ("G08-KIMI-V8-MEMORY-COMPENSATION-DRY-RUN.json" if not apply else "G08-KIMI-V8-MEMORY-COMPENSATION-APPLY.json")
    write_json(out_path, output)
    print(json.dumps({"ok": not errors and not final_mismatches, "mode": args.mode, "report": str(out_path), "counts": output["counts"]}, ensure_ascii=False, indent=2))
    return 1 if errors or final_mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
