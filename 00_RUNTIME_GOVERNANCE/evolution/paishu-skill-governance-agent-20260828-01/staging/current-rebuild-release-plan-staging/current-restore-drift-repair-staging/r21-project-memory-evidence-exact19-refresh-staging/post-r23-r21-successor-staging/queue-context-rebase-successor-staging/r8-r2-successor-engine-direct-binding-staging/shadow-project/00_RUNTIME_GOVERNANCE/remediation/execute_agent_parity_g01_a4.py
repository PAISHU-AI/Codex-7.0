#!/usr/bin/env python3
"""Frozen all-or-nothing G01 Portable-to-Live Agent mirror transaction.

This is a one-use A4 executor for exactly the three approved files.  It is
designed to be submitted unchanged through the platform permission boundary.
It never reads memories, accesses a provider or network, touches Current, or
acts on the conditional G15 package slice.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
import tempfile
from pathlib import Path


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE_PATH = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260810-191500-g01-agent-parity-audit-successor.json"
ENGINE_PATH = PROJECT_ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
RESULT_PATH = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/results/queue-28961c860b713acf23e6efca/run-20260810-191500-g01-agent-parity-audit-successor/REMEDIATE-SLICE-9bf545c271cbad6fdb4c26864e58f3c5.json"

EXPECTED_REVISION = 114
EXPECTED_QUEUE_SHA256 = "743b2c0bd1b57598219724adceb2274d1cc3aa673f085d4db481b1af7e362d0d"
TASK_ID = "REMEDIATE-SLICE-9bf545c271cbad6fdb4c26864e58f3c5"
G15_TASK_ID = "REMEDIATE-SLICE-04c9741ff39959e1833aa26501d7f1ea"
EXPECTED_PLAN_DIGEST = "38306acbc9ca3e734f1c0d1f7d76b969d369a6519b2f82919377124a50208bc9"
EXPECTED_BINDINGS_DIGEST = "7bae564e4783bfe3b2d3d5da885c860d4b90e90f1df05f762161ff9d9d2c6b18"
EXPECTED_PHASE_SLICES_DIGEST = "98631d6356e6f7e6d3043103831f06c5e15d1b1ed6ebd6614875a697aef9acfb"

TARGETS = (
    (
        PROJECT_ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/status-audit-remediate-queue.md",
        Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/contracts/status-audit-remediate-queue.md"),
        "4770701403e10e7d943b59706e3605276e0edbf273cc258a8a7e212b70d3bafb",
        "1b49eb3134b3d75faa3ef33349629b99e797396b24271553461680692d6058b1",
        0o644,
    ),
    (
        PROJECT_ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py",
        Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"),
        "f73c63e29ed97d47820c0fc72b208f452794726b70bfbf497a7e00e0ab8b56d6",
        "c9d50af3d447228d96e40aad0290b27289b6ef0f451dc81f9a14ba6d45d74230",
        0o600,
    ),
    (
        PROJECT_ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py",
        Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py"),
        "7736d45437219210682b94b6192e43794c722436e023189ed7665b60a66feb5c",
        "089cdaa8cfe4652b505653d5861a90313067afbf8e6ea8d6db24960d6d325a24",
        0o600,
    ),
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_engine():
    spec = importlib.util.spec_from_file_location("paishu_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_regular_exact(path: Path, expected_sha256: str, expected_mode: int) -> tuple[bytes, os.stat_result]:
    if not path.is_absolute() or path.is_symlink() or path.resolve(strict=True) != path:
        raise RuntimeError("target is noncanonical or a symlink")
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or stat.S_IMODE(before.st_mode) != expected_mode:
        raise RuntimeError("target type or mode drifted")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0))
    try:
        opened = os.fstat(descriptor)
        if (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
            raise RuntimeError("target identity changed before read")
        blocks: list[bytes] = []
        while True:
            block = os.read(descriptor, 1024 * 1024)
            if not block:
                break
            blocks.append(block)
        after = os.fstat(descriptor)
        current = path.lstat()
    finally:
        os.close(descriptor)
    if (
        (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
        != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
        or (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
        != (current.st_dev, current.st_ino, current.st_size, current.st_mtime_ns, current.st_ctime_ns)
        or not stat.S_ISREG(current.st_mode)
    ):
        raise RuntimeError("target changed while being read")
    data = b"".join(blocks)
    if sha256_bytes(data) != expected_sha256:
        raise RuntimeError("target SHA-256 precondition drifted")
    return data, current


def write_temp(destination: Path, data: bytes, mode: int) -> Path:
    if not destination.parent.is_dir() or destination.parent.is_symlink():
        raise RuntimeError("target parent is unavailable")
    descriptor, name = tempfile.mkstemp(prefix=f".{destination.name}.paishu-a4-", dir=destination.parent)
    temporary = Path(name)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if sha256_file(temporary) != sha256_bytes(data) or stat.S_IMODE(temporary.stat().st_mode) != mode:
            raise RuntimeError("temporary mirror verification failed")
        return temporary
    except Exception:
        try:
            os.close(descriptor)
        except OSError:
            pass
        if temporary.exists():
            temporary.unlink()
        raise


def fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def write_result_absent(value: dict) -> str:
    if RESULT_PATH.exists() or RESULT_PATH.is_symlink() or not RESULT_PATH.parent.is_dir() or RESULT_PATH.parent.is_symlink():
        raise RuntimeError("Queue result target is unavailable")
    payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(RESULT_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha256_bytes(payload)


def preflight_queue(engine):
    if QUEUE_PATH.resolve(strict=True) != QUEUE_PATH or not QUEUE_PATH.is_file() or QUEUE_PATH.is_symlink():
        raise RuntimeError("Queue path is invalid")
    lock = QUEUE_PATH.with_name(f"{QUEUE_PATH.name}.lock")
    lock_info = lock.lstat()
    if not stat.S_ISREG(lock_info.st_mode) or stat.S_IMODE(lock_info.st_mode) != 0o600:
        raise RuntimeError("Queue lock is invalid")
    if sha256_file(QUEUE_PATH) != EXPECTED_QUEUE_SHA256:
        raise RuntimeError("Queue SHA-256 precondition drifted")
    queue = engine.load_queue(QUEUE_PATH)
    if (
        queue.get("revision") != EXPECTED_REVISION
        or queue.get("plan_digest") != EXPECTED_PLAN_DIGEST
        or queue.get("target_bindings_digest") != EXPECTED_BINDINGS_DIGEST
        or queue.get("phase_slice_bindings_digest") != EXPECTED_PHASE_SLICES_DIGEST
    ):
        raise RuntimeError("Queue plan or revision precondition drifted")
    g01 = queue["tasks"].get(TASK_ID)
    g15 = queue["tasks"].get(G15_TASK_ID)
    if (
        not isinstance(g01, dict)
        or g01.get("status") != "READY"
        or g01.get("lease") is not None
        or g01.get("attempts") != 0
        or g01.get("result") is not None
        or not isinstance(g01.get("approval"), dict)
        or not isinstance(g15, dict)
        or g15.get("status") != "WAITING_APPROVAL"
        or g15.get("approval") is not None
    ):
        raise RuntimeError("G01 readiness or conditional G15 hold drifted")
    return queue


def main() -> int:
    engine = load_engine()
    queue = preflight_queue(engine)

    # Entire target/source preflight completes before the Queue claim and before
    # any Live target replacement.  A mismatch exits with zero target writes.
    prepared = []
    for source, destination, source_sha, live_sha, mode in TARGETS:
        source_bytes, _ = read_regular_exact(source, source_sha, mode)
        original_bytes, _ = read_regular_exact(destination, live_sha, mode)
        prepared.append((source, destination, source_sha, live_sha, mode, source_bytes, original_bytes))
    if RESULT_PATH.exists() or RESULT_PATH.is_symlink():
        raise RuntimeError("Queue result target already exists")

    claimed = engine.claim_task(QUEUE_PATH, TASK_ID, "paishu-ceo-agent", 180, EXPECTED_REVISION)
    if claimed.get("revision") != EXPECTED_REVISION + 1:
        raise RuntimeError("Queue claim revision is invalid")

    staged: list[Path] = []
    replaced: list[tuple[Path, bytes, int]] = []
    try:
        # Recheck every source and Live target after the claim, then stage all
        # bytes before the first atomic replacement.
        staged_payloads = []
        for source, destination, source_sha, live_sha, mode, _, original_bytes in prepared:
            source_bytes, _ = read_regular_exact(source, source_sha, mode)
            read_regular_exact(destination, live_sha, mode)
            temporary = write_temp(destination, source_bytes, mode)
            staged.append(temporary)
            staged_payloads.append((temporary, destination, original_bytes, mode, source_sha))
        for temporary, destination, original_bytes, mode, _ in staged_payloads:
            os.replace(temporary, destination)
            staged.remove(temporary)
            replaced.append((destination, original_bytes, mode))
            fsync_directory(destination.parent)
        for source, destination, source_sha, _, mode in TARGETS:
            read_regular_exact(destination, source_sha, mode)
        result = {
            "schema_version": engine.RESULT_SCHEMA,
            "task_id": TASK_ID,
            "outcome": "SUCCEEDED",
            "redacted_summary": "All three approved CEO Agent files were atomically mirrored from Portable to Live after complete prehash and posthash verification.",
            "evidence_refs": [
                "agent-parity-a4-targets:3",
                f"queue-plan:{EXPECTED_PLAN_DIGEST}",
                f"phase-slices:{EXPECTED_PHASE_SLICES_DIGEST}",
            ],
            "verification_evidence": [
                "prehash-verified:portable=3;live=3",
                "posthash-verified:live-equals-portable=3",
                "atomic-rollback-capability:prepared",
            ],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": True,
        }
        result_sha = write_result_absent(result)
        completed = engine.complete_task(QUEUE_PATH, TASK_ID, RESULT_PATH, claimed["revision"])
        print(json.dumps({
            "ok": True,
            "queue_revision": completed["revision"],
            "queue_sha256": sha256_file(QUEUE_PATH),
            "result": str(RESULT_PATH),
            "result_sha256": result_sha,
            "targets": 3,
        }, sort_keys=True))
        return 0
    except Exception:
        rollback_ok = True
        for destination, original_bytes, mode in reversed(replaced):
            try:
                temporary = write_temp(destination, original_bytes, mode)
                os.replace(temporary, destination)
                fsync_directory(destination.parent)
            except Exception:
                rollback_ok = False
        for temporary in staged:
            try:
                if temporary.exists():
                    temporary.unlink()
            except OSError:
                rollback_ok = False
        if not RESULT_PATH.exists() and not RESULT_PATH.is_symlink():
            failure = {
                "schema_version": engine.RESULT_SCHEMA,
                "task_id": TASK_ID,
                "outcome": "FAILED",
                "redacted_summary": "The A4 transaction aborted; any completed target replacement was rolled back before queue settlement.",
                "evidence_refs": ["agent-parity-a4-aborted", f"rollback_ok:{str(rollback_ok).lower()}"],
                "verification_evidence": ["no-content-output", "rollback-attempted"],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": bool(replaced),
            }
            try:
                write_result_absent(failure)
                engine.complete_task(QUEUE_PATH, TASK_ID, RESULT_PATH, EXPECTED_REVISION + 1)
            except Exception:
                pass
        raise


if __name__ == "__main__":
    raise SystemExit(main())
