#!/usr/bin/env python3
"""Queue-bound, no-overwrite promotion of exactly seven Live memory files."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
BINDING_PATH = HERE / "LIVE_TO_PORTABLE_MEMORY_PROMOTION_BINDING.json"
QUEUE_PATH = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260726-memory-union-content-file-design.json")
SCHEMA = "paishu-ceo-agent/queue-live-to-portable-memory-promotion-binding-v1"
SAFE_CLASSES = {"redacted-user-preference", "redacted-rollout-summary"}
SAFE_SUFFIXES = {".md"}
DENIED_PARTS = {".env", "auth", "browser-profile", "cookie", "cookies", "credential", "credentials", "id_rsa", "keychain", "oauth", "private-key", "secret", "secrets", "session", "sessions", "token", "tokens"}
SECRET_PATTERNS = (re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), re.compile(rb"(?i)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)\s*[:=]\s*['\"]?[A-Za-z0-9_./+\-=]{16,}"), re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"), re.compile(rb"\bgh[opusr]_[A-Za-z0-9]{20,}\b"))
MAX_BYTES = 2 * 1024 * 1024

class PromotionError(RuntimeError): pass

def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PromotionError(f"cannot load required JSON: {path.name}") from exc

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def safe_root(path: Path, label: str) -> Path:
    if not path.is_absolute() or not path.is_dir() or path.is_symlink():
        raise PromotionError(f"{label} is not an existing non-symlink directory")
    return path.resolve(strict=True)

def safe_relative(value: str) -> str:
    pure = PurePosixPath(value)
    if not value or pure.is_absolute() or value != pure.as_posix() or any(p in {"", ".", ".."} for p in pure.parts):
        raise PromotionError("unsafe relative path")
    if ".git" in {p.casefold() for p in pure.parts} or {p.casefold() for p in pure.parts} & DENIED_PARTS or pure.suffix.casefold() not in SAFE_SUFFIXES:
        raise PromotionError("privacy-denied path")
    return value

def privacy_check(source: Path, row: dict) -> None:
    if row.get("content_class") not in SAFE_CLASSES:
        raise PromotionError("unapproved content class")
    safe_relative(row.get("relative_path", ""))
    if not source.is_file() or source.is_symlink() or source.stat().st_size > MAX_BYTES:
        raise PromotionError("source is not an eligible regular file")
    payload = source.read_bytes()
    try: payload.decode("utf-8")
    except UnicodeDecodeError as exc: raise PromotionError("source is not UTF-8") from exc
    if any(p.search(payload) for p in SECRET_PATTERNS):
        raise PromotionError("privacy scan rejected source")

def queue_slice(queue: dict, binding: dict, *, apply: bool = False) -> dict:
    required = ("queue_id", "catalog_sha256", "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest", "task_id", "slice_id", "phase", "source_root", "target_root", "targets")
    if binding.get("schema_version") != SCHEMA or any(k not in binding for k in required):
        raise PromotionError("binding schema mismatch")
    for key in ("queue_id", "catalog_sha256", "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest"):
        if queue.get(key) != binding[key]: raise PromotionError(f"queue {key} drift")
    task = (queue.get("tasks") or {}).get(binding["task_id"])
    expected_status = "RUNNING" if apply else "READY"
    if not isinstance(task, dict) or task.get("status") != expected_status or not isinstance(task.get("approval"), dict):
        raise PromotionError(f"A3 slice is not currently approved and {expected_status}")
    if apply and not isinstance(task.get("lease"), dict):
        raise PromotionError("A3 slice is not Queue-claimed")
    found = [x for x in queue.get("phase_slice_bindings", []) if x.get("slice_id") == binding["slice_id"]]
    if len(found) != 1 or found[0].get("phase") != "A3": raise PromotionError("A3 slice binding is unavailable")
    return found[0]

def preflight(binding: dict, queue: dict, live_root: Path, portable_root: Path, *, apply: bool = False) -> list[tuple[Path, Path, dict]]:
    live_root, portable_root = safe_root(live_root, "live root"), safe_root(portable_root, "portable root")
    if str(live_root) != binding["source_root"] or str(portable_root) != binding["target_root"]: raise PromotionError("root binding drift")
    slice_ = queue_slice(queue, binding, apply=apply)
    bound = slice_.get("current_pre_hashes")
    rows = binding["targets"]
    if not isinstance(rows, list) or len(rows) != 7: raise PromotionError("exactly seven targets are required")
    if {str(portable_root / safe_relative(r.get("relative_path", ""))) for r in rows} != set(slice_.get("target_realpaths", [])):
        raise PromotionError("binding targets do not exactly match the A3 slice")
    result = []
    for row in rows:
        relative = safe_relative(row["relative_path"]); source, target = live_root / relative, portable_root / relative
        if not str(target).startswith(str(portable_root) + os.sep) or bound.get(str(target)) != "missing": raise PromotionError("target prehash is not frozen as missing")
        if target.exists() or target.is_symlink() or not target.parent.is_dir() or target.parent.is_symlink(): raise PromotionError("target must remain absent under an existing regular parent")
        privacy_check(source, row)
        if digest(source) != row.get("source_sha256"): raise PromotionError("source hash drift")
        result.append((source, target, row))
    return result

def apply(entries: list[tuple[Path, Path, dict]]) -> list[dict]:
    staged = []
    try:
        for source, target, row in entries:
            fd, temp = tempfile.mkstemp(prefix=".paishu-promote-", dir=target.parent)
            temp_path = Path(temp)
            with os.fdopen(fd, "wb") as out, source.open("rb") as inp:
                for chunk in iter(lambda: inp.read(1024 * 1024), b""): out.write(chunk)
                out.flush(); os.fsync(out.fileno())
            os.chmod(temp_path, stat.S_IMODE(source.stat().st_mode)); staged.append((temp_path, target, row))
        for temp, target, row in staged:
            if target.exists() or target.is_symlink(): raise PromotionError("target appeared during staging")
            os.replace(temp, target)
            if digest(target) != row["source_sha256"]: raise PromotionError("post-copy hash mismatch")
        return [{"relative_path": r["relative_path"], "sha256": r["source_sha256"]} for _, _, r in staged]
    except Exception:
        # Never delete or overwrite. Any partially renamed target is reported for manual handling.
        raise

def main(argv=None) -> int:
    p = argparse.ArgumentParser(); p.add_argument("--apply", action="store_true"); args = p.parse_args(argv)
    binding, queue = load_json(BINDING_PATH), load_json(QUEUE_PATH)
    entries = preflight(binding, queue, Path(binding["source_root"]), Path(binding["target_root"]), apply=args.apply)
    result = {"schema_version":"paishu-ceo-agent/queue-live-to-portable-memory-promotion-result-v1", "queue_id":binding["queue_id"], "task_id":binding["task_id"], "validated_targets":len(entries), "mutation_performed":False}
    if args.apply:
        result["promoted"] = apply(entries); result["mutation_performed"] = True
    print(json.dumps(result, ensure_ascii=False, sort_keys=True)); return 0

if __name__ == "__main__":
    try: raise SystemExit(main())
    except PromotionError as exc: print(json.dumps({"ok":False,"error":str(exc)}), file=sys.stderr); raise SystemExit(2)
