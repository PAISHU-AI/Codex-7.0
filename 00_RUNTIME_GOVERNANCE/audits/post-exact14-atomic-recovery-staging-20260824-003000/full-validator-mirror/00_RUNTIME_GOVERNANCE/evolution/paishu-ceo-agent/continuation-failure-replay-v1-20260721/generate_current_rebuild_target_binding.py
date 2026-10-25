#!/usr/bin/env python3
"""Freeze only the three canonical Current rebuild targets for fresh G15."""

from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


FINDING_ID = "G15-CURRENT-PACKAGE-REBUILD-PENDING"
TASK_ID = "REMEDIATE-TARGET-BINDINGS"


def load_engine(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_file():
        raise RuntimeError("queue engine is unavailable")
    spec = importlib.util.spec_from_file_location("fresh_current_rebuild_engine", resolved)
    if spec is None or spec.loader is None:
        raise RuntimeError("queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_new(path: Path, data: bytes) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("target-binding result output is unavailable")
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
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine)
    queue_path = args.queue.resolve(strict=True)
    queue, _ = engine.read_private_json_with_sha(queue_path)
    record = queue.get("tasks", {}).get(TASK_ID)
    parent = queue.get("tasks", {}).get(f"REMEDIATE-FINDING-{FINDING_ID}")
    binding = parent.get("definition", {}).get("finding_binding") if isinstance(parent, dict) else None
    if (
        queue.get("target_mode") != "REMEDIATE"
        or not isinstance(record, dict)
        or record.get("status") != "RUNNING"
        or not isinstance(binding, dict)
        or binding.get("finding_id") != FINDING_ID
        or binding.get("finding_action") != "approval_required"
        or binding.get("targets_bound") is not False
        or queue.get("phase_slice_bindings") != []
    ):
        raise SystemExit("Queue is not at the fresh G15 target-binding boundary")

    project = Path(queue["project_root"]).resolve(strict=True)
    targets = [str((project / name).resolve()) for name in engine.CURRENT_PACKAGE_TARGETS]
    if len(targets) != 3 or any(Path(target).parent != project for target in targets):
        raise SystemExit("Current target contract is not the exact three project targets")
    prehashes = {target: engine.sha256_path(Path(target)) for target in targets}
    if any(value == "missing" for value in prehashes.values()):
        raise SystemExit("Current package target is unavailable for an exact replacement binding")
    result = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": TASK_ID,
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            "Bound exactly three existing Current delivery targets for replacement: "
            "the Current directory, ZIP, and checksum. Portable, Live, memory, cleanup, "
            "and all non-Current project targets remain outside the binding."
        ),
        "evidence_refs": [
            f"finding:{FINDING_ID}",
            "prehash:three-current-targets",
            "boundary:current-only-a4",
        ],
        "finding_bindings": [{
            "finding_id": FINDING_ID,
            "target_realpaths": targets,
            "current_pre_hashes": prehashes,
            "compensation_scope": (
                "G15 Current-only A4: replace only the exact Current directory, ZIP, and "
                "checksum through the governed builder; no rollback package, Live write, "
                "Portable write, deletion outside these targets, or cleanup is authorized."
            ),
        }],
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_result(result, TASK_ID, record)
    engine.apply_target_bindings(copy.deepcopy(queue), result["finding_bindings"])
    write_new(args.output.resolve(), engine.canonical_json(result))
    print(json.dumps({
        "ok": True,
        "queue_id": queue["queue_id"],
        "binding_revision": queue["revision"],
        "target_count": len(targets),
        "prehashes": prehashes,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
