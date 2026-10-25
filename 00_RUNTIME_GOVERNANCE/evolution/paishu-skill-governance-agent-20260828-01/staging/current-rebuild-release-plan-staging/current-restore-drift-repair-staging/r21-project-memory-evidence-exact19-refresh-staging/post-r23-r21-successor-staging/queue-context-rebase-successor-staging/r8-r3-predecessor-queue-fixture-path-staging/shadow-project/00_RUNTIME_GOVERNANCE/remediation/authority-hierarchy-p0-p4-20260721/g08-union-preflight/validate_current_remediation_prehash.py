#!/usr/bin/env python3
"""Perform the read-only current pre-hash check for immutable remediation slices."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


def load_engine(path: Path):
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_file():
        raise RuntimeError("queue engine is unavailable")
    spec = importlib.util.spec_from_file_location("current_remediation_prehash_engine", resolved)
    if spec is None or spec.loader is None:
        raise RuntimeError("queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_new(path: Path, data: bytes) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("pre-hash result output is unavailable")
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    engine = load_engine(args.engine)
    queue, _ = engine.read_private_json_with_sha(args.queue.resolve())
    record = queue.get("tasks", {}).get("REMEDIATE-PREHASH-CHECK")
    gate = queue.get("tasks", {}).get("REMEDIATE-APPROVAL-GATE")
    if (
        queue.get("target_mode") != "REMEDIATE"
        or not isinstance(record, dict)
        or record.get("status") != "RUNNING"
        or not isinstance(gate, dict)
        or not isinstance(gate.get("approval"), dict)
    ):
        raise SystemExit("Queue is not at the exact approved pre-hash boundary")
    engine.validate_remediation_approval_engine_binding(gate["approval"], queue)
    engine.validate_current_lineage(queue)
    phase_parents = engine.validate_phase_slice_state(queue)
    bindings = queue.get("phase_slice_bindings")
    if not isinstance(bindings, list) or not bindings:
        raise SystemExit("No immutable phase-slice bindings are available")
    a3_target_count = 0
    a4_target_count = 0
    for binding in bindings:
        engine.validate_current_prehashes(binding)
        if binding.get("phase") == "A3":
            a3_target_count += len(binding["target_realpaths"])
        elif binding.get("phase") == "A4":
            a4_target_count += len(binding["target_realpaths"])
        else:
            raise SystemExit("Immutable phase binding contains an invalid action class")
    result = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": "REMEDIATE-PREHASH-CHECK",
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            f"Current audit lineage, approval binding, phase-slice ledger, and all immutable target pre-hashes match: "
            f"{len(phase_parents)} parent Findings, {a3_target_count} A3 targets, and {a4_target_count} A4 targets."
        ),
        "evidence_refs": [
            f"audit:{queue['audit_lineage']['audit_id']}:current-lineage",
            f"phase-slices:{queue['phase_slice_bindings_digest']}",
            "prehash:all-current-targets-match",
        ],
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_result(result, "REMEDIATE-PREHASH-CHECK", record)
    write_new(args.output.resolve(), engine.canonical_json(result))
    print(json.dumps({
        "ok": True,
        "parent_count": len(phase_parents),
        "a3_target_count": a3_target_count,
        "a4_target_count": a4_target_count,
        "revision": queue["revision"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
