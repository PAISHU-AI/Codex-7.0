#!/usr/bin/env python3
"""One-use Portable-to-Live mirror for current paishu-ceo-agent governance files.

This mirrors exactly the source files needed by the G01/G10 closure work.  It
does not touch pycache, memories, Current packages, provider config, network, or
any other Home agent file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE_ROOT = PROJECT_ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
RECEIPT_PATH = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/remediation/g10-g01-closure-preplans-20260810/G01-CEO-AGENT-LIVE-MIRROR-RECEIPT.json"
EXPECTED_DISCOVERY_RECEIPT_SHA256 = "c30bbbe0b708e5a2ea5c30779295a825b97051067949971ad76f060cc6eaef6f"

TARGETS = (
    {
        "rel": "contracts/knowledge-governance-contract.md",
        "portable_sha256": "e4d35aadba8edf64a356e0725ff841f84ba3dc3a8e29837c6892cad88f109df5",
        "live_state": "present",
        "live_sha256": "0b1140027d8d61e7ffc397432a9f3c2ea5dcc058e0413d53e7b988ec5bca80e4",
        "mode": 0o644,
    },
    {
        "rel": "scripts/disable_v4_extra_documents.py",
        "portable_sha256": "0718696bf70f691981a92a86725bf2a978bcf49a2501b9fc78ed6750536d11f7",
        "live_state": "absent",
        "mode": 0o644,
    },
    {
        "rel": "scripts/execute_v4_ingest_allowlist.py",
        "portable_sha256": "080268340ccd91b2d8404de8b180b0371b6cef54e74e4e906ed060c4fd3bd371",
        "live_state": "absent",
        "mode": 0o644,
    },
    {
        "rel": "scripts/generate_audit_artifacts.py",
        "portable_sha256": "24e27a69ef84a5f72187929a3b6cdb115d96c7a6d6155395ad50af634f25de2b",
        "live_state": "present",
        "live_sha256": "b6dc450043051b0806964e92e5164443e247d7b76aadcba873f4c81e21fd5e3f",
        "mode": 0o644,
    },
    {
        "rel": "scripts/knowledge_governance.py",
        "portable_sha256": "216e5fef7e198f23f3fa3d0e53c246b164f1b0450cb2631fcce76debaac38dc8",
        "live_state": "present",
        "live_sha256": "bb1e63b84573043d582b71becd9f2a34e1c020d5eb9af3c989136d0a2a86ca83",
        "mode": 0o644,
    },
    {
        "rel": "scripts/prepare_v4_ingest_preflight.py",
        "portable_sha256": "af759d5d7da5ed0f6b7088db5e0b5f1569acd0922a0279537e14a5c20eda31f1",
        "live_state": "absent",
        "mode": 0o644,
    },
    {
        "rel": "tests/test_disable_v4_extra_documents.py",
        "portable_sha256": "8409a2891463c2a1a31994cd564f683d8919e227629bae5db2b32ba1898bed85",
        "live_state": "absent",
        "mode": 0o644,
    },
    {
        "rel": "tests/test_execute_v4_ingest_allowlist.py",
        "portable_sha256": "9edb6f2d0fec2e0bda6f7c6f45f28919f3b954f465b55ada023c5dc3228fd8df",
        "live_state": "absent",
        "mode": 0o644,
    },
    {
        "rel": "tests/test_generate_audit_artifacts.py",
        "portable_sha256": "123dbbd3a50269863ea26820b9ad5cf66ab24a571b4dc6d5896bfe0252dddb12",
        "live_state": "present",
        "live_sha256": "78930cc7bc5b68333dd4278c569afa84c28b46276595b0f87ea082e98fe45b83",
        "mode": 0o644,
    },
    {
        "rel": "tests/test_knowledge_governance.py",
        "portable_sha256": "b2cd6abee7ea76007d3cd9658784d7ddf132d841bfa20f364f357253de5aa5f9",
        "live_state": "absent",
        "mode": 0o644,
    },
    {
        "rel": "tests/test_prepare_v4_ingest_preflight.py",
        "portable_sha256": "7e34184fe26b40a120ef6207e190a2e1ef50cf6ce7132ae1253b6cb3039e129d",
        "live_state": "absent",
        "mode": 0o644,
    },
    {
        "rel": "tests/test_queue_e2e.py",
        "portable_sha256": "fd8a650d3fd51ef38f109736bc01689c8098ebc2e80838008a2a2ad65a072aa6",
        "live_state": "present",
        "live_sha256": "3fb71a2f9b7494cf3bd733143dabda60c13d1b4b4e002624973d06f6bd3d879f",
        "mode": 0o644,
    },
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_regular(path: Path, expected_sha256: str, expected_mode: int) -> bytes:
    if not path.is_absolute() or path.is_symlink() or path.resolve(strict=True) != path:
        raise RuntimeError(f"noncanonical or symlink path: {path}")
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != expected_mode:
        raise RuntimeError(f"type or mode drifted: {path}")
    data = path.read_bytes()
    if sha256_bytes(data) != expected_sha256:
        raise RuntimeError(f"sha256 drifted: {path}")
    return data


def write_temp(destination: Path, data: bytes, mode: int) -> Path:
    if not destination.parent.is_dir() or destination.parent.is_symlink():
        raise RuntimeError(f"target parent unavailable: {destination.parent}")
    descriptor, name = tempfile.mkstemp(prefix=f".{destination.name}.paishu-live-mirror-", dir=destination.parent)
    temporary = Path(name)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if sha256_file(temporary) != sha256_bytes(data):
            raise RuntimeError("temporary hash verification failed")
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


def validate_discovery_receipt() -> None:
    receipt = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/remediation/g10-g01-closure-preplans-20260810/FRESH-HOST-DISCOVERY-RECEIPT-20260810.json"
    if not receipt.is_file() or receipt.is_symlink() or sha256_file(receipt) != EXPECTED_DISCOVERY_RECEIPT_SHA256:
        raise RuntimeError("fresh Host discovery receipt precondition failed")
    payload = json.loads(receipt.read_text(encoding="utf-8"))
    if not (payload.get("host_registry_exposed") is True and payload.get("instantiated") is True and payload.get("parity") is True):
        raise RuntimeError("fresh Host discovery receipt is not successful")


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--apply", action="store_true")
    return root


def main() -> int:
    args = parser().parse_args()
    validate_discovery_receipt()
    if not PORTABLE_ROOT.is_dir() or PORTABLE_ROOT.is_symlink() or not LIVE_ROOT.is_dir() or LIVE_ROOT.is_symlink():
        raise RuntimeError("agent roots unavailable")
    if RECEIPT_PATH.exists() or RECEIPT_PATH.is_symlink():
        raise RuntimeError("receipt target already exists")

    staged: list[tuple[Path, Path, str, str]] = []
    backups: list[tuple[Path, Path | None, bool]] = []
    applied: list[tuple[Path, Path | None, bool]] = []
    try:
        for target in TARGETS:
            rel = target["rel"]
            source = PORTABLE_ROOT / rel
            destination = LIVE_ROOT / rel
            data = read_regular(source, target["portable_sha256"], target["mode"])
            if target["live_state"] == "present":
                read_regular(destination, target["live_sha256"], target["mode"])
            elif target["live_state"] == "absent":
                if destination.exists() or destination.is_symlink():
                    raise RuntimeError(f"live target unexpectedly exists: {rel}")
                if not destination.parent.is_dir() or destination.parent.is_symlink():
                    raise RuntimeError(f"live target parent unavailable: {rel}")
            else:
                raise RuntimeError("invalid live_state")
            if not args.apply:
                continue
            temporary = write_temp(destination, data, target["mode"])
            staged.append((temporary, destination, rel, target["portable_sha256"]))
        if not args.apply:
            print(json.dumps({
                "ok": True,
                "dry_run": True,
                "targets": len(TARGETS),
                "fresh_host_discovery_receipt_sha256": EXPECTED_DISCOVERY_RECEIPT_SHA256,
            }, sort_keys=True))
            return 0
        for temporary, destination, rel, _ in staged:
            backup: Path | None = None
            existed = destination.exists() and not destination.is_symlink()
            if existed:
                backup = write_temp(destination, destination.read_bytes(), stat.S_IMODE(destination.lstat().st_mode))
            os.replace(temporary, destination)
            applied.append((destination, backup, existed))
            fsync_directory(destination.parent)
        for target in TARGETS:
            read_regular(LIVE_ROOT / target["rel"], target["portable_sha256"], target["mode"])
        receipt: dict[str, Any] = {
            "schema_version": "paishu-ceo-agent/live-mirror-current-receipt-v1",
            "applied": True,
            "target_count": len(TARGETS),
            "fresh_host_discovery_receipt_sha256": EXPECTED_DISCOVERY_RECEIPT_SHA256,
            "targets_digest": sha256_bytes(json.dumps(TARGETS, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")),
            "documents_deleted": 0,
            "memory_touched": False,
            "current_touched": False,
            "provider_or_network_used": False,
        }
        payload = json.dumps(receipt, ensure_ascii=True, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        descriptor = os.open(RECEIPT_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        try:
            os.write(descriptor, payload)
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        for _, backup, _ in applied:
            if backup is not None and backup.exists():
                backup.unlink()
        for temporary, _, _, _ in staged:
            if temporary.exists():
                temporary.unlink()
        print(json.dumps({"ok": True, "receipt": str(RECEIPT_PATH), "receipt_sha256": sha256_bytes(payload), "targets": len(TARGETS)}, sort_keys=True))
        return 0
    except Exception:
        for destination, backup, existed in reversed(applied):
            if backup is not None and backup.exists():
                os.replace(backup, destination)
            elif not existed and destination.exists():
                destination.unlink()
        for temporary, _, _, _ in staged:
            if temporary.exists():
                temporary.unlink()
        raise


if __name__ == "__main__":
    raise SystemExit(main())
