#!/usr/bin/env python3
"""Emit a verified success receipt after the exact Current A4 build succeeds."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


def load_engine(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_file():
        raise RuntimeError("queue engine is unavailable")
    spec = importlib.util.spec_from_file_location("current_build_result_engine", resolved)
    if spec is None or spec.loader is None:
        raise RuntimeError("queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_new(path: Path, data: bytes) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("result output is unavailable")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    engine = load_engine(args.engine)
    queue, _ = engine.read_private_json_with_sha(args.queue.resolve(strict=True))
    record = queue.get("tasks", {}).get(args.task_id)
    binding = record.get("definition", {}).get("phase_slice_binding") if isinstance(record, dict) else None
    if (
        not isinstance(record, dict)
        or record.get("status") != "RUNNING"
        or not isinstance(binding, dict)
        or binding.get("phase") != "A4"
    ):
        raise SystemExit("task is not a claimed A4 Current slice")
    project = Path(queue["project_root"]).resolve(strict=True)
    expected = [str((project / name).resolve()) for name in engine.CURRENT_PACKAGE_TARGETS]
    if binding.get("target_realpaths") != expected:
        raise SystemExit("slice does not bind the exact Current target trio")
    prehashes = binding.get("current_pre_hashes")
    if not isinstance(prehashes, dict):
        raise SystemExit("slice pre-hashes are unavailable")
    posthashes = {target: engine.sha256_path(Path(target)) for target in expected}
    if any(value == "missing" for value in posthashes.values()):
        raise SystemExit("Current build left a target missing")
    if any(posthashes[target] == prehashes[target] for target in expected):
        raise SystemExit("Current build did not replace every exact target")
    package = project / "PAISHU-Codex-Current"
    archive = project / "PAISHU-Codex-Current.zip"
    checksum = project / "PAISHU-Codex-Current.SHA256.txt"
    checksum_parts = checksum.read_text(encoding="utf-8").strip().split()
    if len(checksum_parts) != 2 or checksum_parts[1] != archive.name or checksum_parts[0] != file_hash(archive):
        raise SystemExit("Current checksum does not match the rebuilt ZIP")
    portable_mesh = project / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"
    current_mesh = package / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"
    if not portable_mesh.is_file() or not current_mesh.is_file() or file_hash(portable_mesh) != file_hash(current_mesh):
        raise SystemExit("rebuilt Current role mesh does not match Portable")
    result = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": args.task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            "The exact A4 Current slice rebuilt only the approved directory, ZIP, and checksum. "
            "All three post-hashes changed from their approved pre-images; the ZIP checksum and "
            "Current role-mesh source now match the canonical Portable authority."
        ),
        "evidence_refs": [
            "current:exact-target-trio-rebuilt",
            "current:zip-checksum-match",
            "current:portable-role-mesh-match",
        ],
        "verification_evidence": [
            "three-target-posthash-changed",
            "zip-checksum-match",
            "current-role-mesh-equals-portable",
        ],
        "runtime_mutation": True,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_result(result, args.task_id, record)
    write_new(args.output.resolve(), engine.canonical_json(result))
    print(json.dumps({"ok": True, "posthashes": posthashes}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
