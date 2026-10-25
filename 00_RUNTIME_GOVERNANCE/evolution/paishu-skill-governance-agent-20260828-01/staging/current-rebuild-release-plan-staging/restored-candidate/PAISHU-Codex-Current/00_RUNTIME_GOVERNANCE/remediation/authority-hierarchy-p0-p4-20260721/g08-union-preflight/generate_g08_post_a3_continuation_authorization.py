#!/usr/bin/env python3
"""Generate a hash-bound no-remediation-authority AUDIT continuation record."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


class ContinuationError(RuntimeError):
    """The completed AUDIT queue cannot be safely promoted to REMEDIATE."""


def load_engine(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if not path.is_absolute() or path.is_symlink() or not resolved.is_file():
        raise ContinuationError("Queue engine must be a canonical regular file")
    spec = importlib.util.spec_from_file_location("g08_post_a3_continuation_engine", resolved)
    if spec is None or spec.loader is None:
        raise ContinuationError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def atomic_create(path: Path, data: bytes, post_audit: Path) -> None:
    if (
        not path.is_absolute()
        or path.exists()
        or path.is_symlink()
        or not path.parent.is_dir()
        or post_audit.exists()
        or post_audit.is_symlink()
    ):
        raise ContinuationError("authorization output or post-audit path is unavailable")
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
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--post-audit-directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approver", default="user")
    args = parser.parse_args(argv)

    engine = load_engine(args.engine)
    queue_path = args.queue.resolve(strict=True)
    post_audit = args.post_audit_directory
    if not args.queue.is_absolute() or args.queue.is_symlink() or queue_path != args.queue:
        raise ContinuationError("Queue path must be an absolute canonical regular file")
    queue, _ = engine.read_private_json_with_sha(queue_path)
    if (
        queue.get("state") != "COMPLETE"
        or queue.get("target_mode") != "AUDIT"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not False
        or queue.get("tasks", {}).get("AUDIT-VALIDATE-ARTIFACTS", {}).get("status") != "SUCCEEDED"
        or queue.get("tasks", {}).get("AUDIT-CLOSEOUT", {}).get("status") != "SUCCEEDED"
    ):
        raise ContinuationError("AUDIT source Queue is not ready for continuation")
    bindings = engine.continuation_authorization_bindings(queue, post_audit, queue_path)
    authorization = {
        "schema_version": engine.CONTINUATION_AUTH_SCHEMA,
        "operation": engine.CONTINUATION_OPERATION,
        "decision": "approved",
        "approver": args.approver,
        "rationale": (
            "The validated post-A3 audit may continue on the same Queue only to ingest "
            "its stable findings and create fresh exact remediation bindings."
        ),
        **bindings,
        "remediation_authority": False,
        "plan_digest": None,
        "target_bindings_digest": None,
        "issued_at": engine.now(),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_continuation_authorization(authorization, queue, post_audit, queue_path)
    atomic_create(args.output, engine.canonical_json(authorization), post_audit)
    print(json.dumps({
        "ok": True,
        "queue_id": queue["queue_id"],
        "binding_revision": authorization["binding_revision"],
        "audit_id": authorization["audit_id"],
        "output": str(args.output),
        "remediation_authority": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ContinuationError, OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True))
        raise SystemExit(1)
