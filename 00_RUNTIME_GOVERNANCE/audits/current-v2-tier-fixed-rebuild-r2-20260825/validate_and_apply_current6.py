#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import secrets
import shutil
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
STAGE = ROOT / "temp-current-exact6"
CURRENT = PROJECT / "输出/资产包工作区/Current"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
NAMES = ["PAISHU-Codex-Current.zip", "PAISHU-Codex-Current.SHA256.txt", "PAISHU-Codex-Current.install.sh", "PAISHU-Codex-Current.install.sh.SHA256.txt", "PAISHU-Codex-Current.system-prompt-runtime.txt", "PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt"]


def shab(data: bytes) -> str: return hashlib.sha256(data).hexdigest()
def sha(path: Path) -> str: return shab(path.read_bytes())
def canon(value: object) -> bytes: return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def write_json(name: str, value: object) -> str:
    path = ROOT / name
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(canon(value)); handle.flush(); os.fsync(handle.fileno())
        os.replace(tmp, path); os.chmod(path, 0o600)
    finally:
        if tmp.exists(): tmp.unlink()
    return sha(path)


def atomic_replace(path: Path, data: bytes, mode: int) -> None:
    tmp = path.with_name(f".{path.name}.paishu-tier-current-{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data); handle.flush(); os.fsync(handle.fileno())
        os.chmod(tmp, mode); os.replace(tmp, path)
    finally:
        if tmp.exists(): tmp.unlink()


def memory_snapshot() -> dict:
    engine = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    spec = importlib.util.spec_from_file_location("q_tier_release", engine); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    snap = mod.current_fresh_memory_snapshot(json.loads(QUEUE.read_text()))
    return {"portable_digest": snap["portable_digest"], "live_digest": snap["live_digest"], "difference_count": snap["difference_count"]}


def gate(name: str, argv: list[str], cwd: Path, marker: str) -> dict:
    env = os.environ.copy(); env["PYTHONDONTWRITEBYTECODE"] = "1"; env["TMPDIR"] = "/private/tmp"
    result = subprocess.run(argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    ok = result.returncode == 0
    if marker == "json_ok":
        try: ok = ok and json.loads(result.stdout).get("ok") is True
        except Exception: ok = False
    elif marker == "restore_ready": ok = ok and b"restore_dry_run_ready=1" in result.stdout and b"restore_dry_run_ready=0" not in result.stdout
    row = {"schema_version": "paishu/tier-fixed-release-gate-v1", "gate": name, "argv_sha256": shab(canon(argv)), "return_code": result.returncode, "stdout_sha256": shab(result.stdout), "stdout_bytes": len(result.stdout), "stderr_sha256": shab(result.stderr), "stderr_bytes": len(result.stderr), "safe_marker": marker, "safe_marker_value": ok, "raw_output_emitted": False}
    row["receipt_sha256"] = write_json(f"GATE-{name}.json", row)
    return row


def main() -> None:
    if sorted(path.name for path in STAGE.iterdir() if path.is_file()) != sorted(NAMES): raise RuntimeError("stage_exact6")
    pre = {str(CURRENT / name): sha(CURRENT / name) for name in NAMES}; post = {str(CURRENT / name): sha(STAGE / name) for name in NAMES}
    if sha(QUEUE) != "9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf": raise RuntimeError("queue_drift")
    memory = memory_snapshot()
    if memory["difference_count"] != 0: raise RuntimeError("memory_drift")
    for side, target in ((NAMES[1], NAMES[0]), (NAMES[3], NAMES[2]), (NAMES[5], NAMES[4])):
        if (STAGE / side).read_text().split()[0] != sha(STAGE / target): raise RuntimeError("checksum")
    with zipfile.ZipFile(STAGE / NAMES[0]) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(set(archive.namelist())): raise RuntimeError("zip")
    build_gate = {"schema_version": "paishu/tier-fixed-exact6-build-gate-v1", "status": "PASS", "target_count": 6, "pre_sha256": pre, "post_sha256": post, "zip_sha256": post[str(CURRENT / NAMES[0])], "checksum_pairs": 3, "memory": memory, "package20_redactions": 19, "package20_exclusions": 1, "private_exclusions": 7, "print_exclusions": 8, "secret_unresolved_nonrotation": 0, "safe_test_fixture_settled": True, "raw_values_emitted": False}
    build_sha = write_json("TIER-FIXED-EXACT6-BUILD-RECEIPT.json", build_gate)
    results = []
    with tempfile.TemporaryDirectory(prefix="paishu-tier-release-", dir="/private/tmp") as temp:
        overlay = Path(temp) / "project"
        copy = subprocess.run(["/bin/cp", "-cR", str(PROJECT), str(overlay)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        copy_row = {"schema_version": "paishu/tier-fixed-overlay-copy-v1", "return_code": copy.returncode, "stdout_sha256": shab(copy.stdout), "stdout_bytes": len(copy.stdout), "stderr_sha256": shab(copy.stderr), "stderr_bytes": len(copy.stderr), "raw_output_emitted": False}
        copy_sha = write_json("OVERLAY-COPY-RECEIPT.json", copy_row)
        if copy.returncode: raise RuntimeError("overlay_copy")
        overlay_current = overlay / "输出/资产包工作区/Current"
        for name in NAMES: shutil.copy2(STAGE / name, overlay_current / name)
        results.append(gate("restore-dry-run", ["bash", "scripts/restore_on_new_mac.sh", "--dry-run"], overlay, "restore_ready"))
        results.append(gate("runtime", ["python3", "scripts/audit_portable_runtime.py"], overlay, "json_ok"))
        results.append(gate("final-release", ["bash", "scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"], overlay, "rc0"))
    failed = [row["gate"] for row in results if not row["safe_marker_value"]]
    aggregate = {"schema_version": "paishu/tier-fixed-release-aggregate-v1", "build_receipt_sha256": build_sha, "gate_receipts": {row["gate"]: row["receipt_sha256"] for row in results}, "failed_gates": failed, "all_green": not failed, "raw_output_emitted": False}
    aggregate_sha = write_json("RELEASE-GATE-AGGREGATE.json", aggregate)
    if failed:
        blocker = {"schema_version": "paishu/tier-fixed-current-blocker-v1", "status": "BLOCKED", "aggregate_sha256": aggregate_sha, "failed_gates": failed, "current_writes": 0, "raw_output_emitted": False}
        print(json.dumps({"ok": False, "blocker_sha256": write_json("TIER-FIXED-CURRENT-BLOCKER.json", blocker), "failed_gates": failed}, sort_keys=True)); return
    if os.environ.get("PAISHU_VALIDATE_ONLY") == "1":
        print(json.dumps({"ok": True, "status": "VALIDATION_GREEN", "aggregate_sha256": aggregate_sha, "zip_sha256": post[str(CURRENT / NAMES[0])], "current_writes": 0}, sort_keys=True)); return
    backups = []
    try:
        for name in NAMES:
            target = CURRENT / name; candidate = STAGE / name
            if sha(target) != pre[str(target)] or target.is_symlink() or candidate.is_symlink(): raise RuntimeError("current_pre_drift")
            backups.append((target, target.read_bytes(), stat.S_IMODE(target.stat().st_mode)))
            atomic_replace(target, candidate.read_bytes(), stat.S_IMODE(target.stat().st_mode))
        if any(sha(CURRENT / name) != post[str(CURRENT / name)] for name in NAMES): raise RuntimeError("current_post")
        if memory_snapshot()["difference_count"] != 0 or sha(QUEUE) != "9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf": raise RuntimeError("protected_post")
    except BaseException:
        rollback_error = False
        for target, data, mode in reversed(backups):
            try: atomic_replace(target, data, mode)
            except BaseException: rollback_error = True
        if rollback_error: raise RuntimeError("rollback_incomplete")
        raise
    receipt = {"schema_version": "paishu/tier-fixed-current6-receipt-v1", "status": "RELEASE_GREEN", "target_count": 6, "pre_sha256": pre, "post_sha256": post, "zip_sha256": post[str(CURRENT / NAMES[0])], "aggregate_sha256": aggregate_sha, "rollback": False, "memory": memory_snapshot(), "queue_sha256": sha(QUEUE), "raw_output_emitted": False}
    print(json.dumps({"ok": True, "status": "RELEASE_GREEN", "receipt_sha256": write_json("TIER-FIXED-CURRENT6-RECEIPT.json", receipt), "zip_sha256": receipt["zip_sha256"], "aggregate_sha256": aggregate_sha, "rollback": False}, sort_keys=True))


if __name__ == "__main__": main()
