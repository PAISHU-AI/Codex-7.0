#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import secrets
import stat
import subprocess
import sys
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
PRIOR = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-final-apply-20260825"
RETRY = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-current6-retry-20260825"
PLAN = PRIOR / "FINAL-APPLY-PLAN.json"
SOURCE_RECEIPT = PRIOR / "SOURCE2-APPLY-RECEIPT.json"
RETRY_FAILURE = RETRY / "CURRENT6-RETRY-FAILURE.json"
PACKAGE_PROPOSAL = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/PACKAGE-REBUILD-PROPOSAL.json"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
CURRENT = PROJECT / "输出/资产包工作区/Current"
AUTH = ROOT / "FINAL-RELEASE-DIAGNOSTIC-AUTHORIZATION.json"
RESULT = ROOT / "FINAL-RELEASE-DIAGNOSTIC-RESULT.json"
RECEIPT = ROOT / "CURRENT6-FINAL-RECEIPT.json"
BLOCKER = ROOT / "FINAL-RELEASE-DIAGNOSTIC-BLOCKER.json"
BINDINGS = {
    "retry_failure_sha256": "4b12df164cfafcc26af5e3d96781c1b380034c1e0ec5b2efb6c446f4c0248a9c",
    "plan_sha256": "91c18a3416ae1e7b2f35a23f861c27b46194cb6f8bb1b838a400f219c02f52f3",
    "source_receipt_sha256": "68e412c79c61579d8feb2643b7cfdc07bd7bc4ac58a1a3086a8532c5dad8e1b4",
    "package_proposal_sha256": "2ba5111051a8b7bbe2260633ab6065de7ea6c87370e3b05ac548a59687c8fd96",
}


def shab(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return shab(path.read_bytes())


def canon(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def write_json(path: Path, value: object) -> str:
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(canon(value))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
        os.chmod(path, 0o600)
    finally:
        if tmp.exists():
            tmp.unlink()
    return sha(path)


def memory_diff() -> int:
    engine = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    spec = importlib.util.spec_from_file_location("task_queue_final_diag", engine)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    queue = json.loads(QUEUE.read_text())
    return module.current_fresh_memory_snapshot(queue)["difference_count"]


def atomic_replace(path: Path, data: bytes, mode: int) -> None:
    tmp = path.with_name(f".{path.name}.paishu-finaldiag-{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def preflight() -> dict:
    paths = {
        "retry_failure_sha256": RETRY_FAILURE,
        "plan_sha256": PLAN,
        "source_receipt_sha256": SOURCE_RECEIPT,
        "package_proposal_sha256": PACKAGE_PROPOSAL,
    }
    for key, path in paths.items():
        if path.is_symlink() or not path.is_file() or sha(path) != BINDINGS[key]:
            raise RuntimeError("binding_drift")
    plan = json.loads(PLAN.read_text())
    if sha(QUEUE) != plan["queue_sha256"] or memory_diff() != 0:
        raise RuntimeError("protected_drift")
    for row in plan["source"]["source_targets"]:
        target = Path(row["target"])
        if target.is_symlink() or not target.is_file() or sha(target) != row["post_sha256"]:
            raise RuntimeError("source_post_drift")
    for row in plan["current"]["current_targets"]:
        target, candidate = Path(row["target"]), Path(row["candidate"])
        if target.is_symlink() or candidate.is_symlink() or target.parent.is_symlink() or target.parent.resolve(strict=True) != target.parent:
            raise RuntimeError("path_invalid")
        if not target.is_file() or not candidate.is_file() or sha(target) != row["pre_sha256"] or sha(candidate) != row["post_sha256"] or stat.S_IMODE(target.stat().st_mode) != row["mode"]:
            raise RuntimeError("current_preimage_drift")
    if len(plan["current"]["current_targets"]) != 6:
        raise RuntimeError("target_count")
    return plan


def prepare() -> None:
    plan = preflight()
    auth = {
        "schema_version": "paishu/final-release-diagnostic-authorization-v1",
        "approved": True, "single_use": True, "consumed": False,
        **BINDINGS,
        "executor_sha256": sha(Path(__file__)),
        "target_digest": shab(canon(plan["current"]["current_targets"])),
        "argv": ["bash", "scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"],
        "target_count": 6, "rollback": "restore6_keep_source2",
        "raw_values_included": False,
    }
    auth["authorization_digest"] = shab(canon(auth))
    print(json.dumps({"ok": True, "authorization_sha256": write_json(AUTH, auth), "target_digest": auth["target_digest"], "authorization_digest": auth["authorization_digest"]}, sort_keys=True))


def safe_identity(stdout: bytes, stderr: bytes, rc: int) -> tuple[str, str]:
    text = (stderr + b"\n" + stdout).decode("utf-8", "replace")
    patterns = [
        (r"(?m)^([A-Za-z_][A-Za-z0-9_.-]*test[A-Za-z0-9_.-]*)\s+\([^\n]*\)\s+\.\.\.\s+(FAIL|ERROR)$", "TEST_ASSERTION_FAILURE"),
        (r"(?m)^FAIL:\s*([A-Za-z0-9_.-]+)", "RELEASE_CONTRACT_FAILURE"),
        (r"(?m)^ERROR:\s*([A-Za-z0-9_.-]+)", "RELEASE_COMMAND_ERROR"),
        (r"(?m)^(FAILED|ERROR)(?:\s+\([^)]*\))?", "TEST_RUN_FAILURE"),
    ]
    for pattern, error_class in patterns:
        match = re.search(pattern, text)
        if match:
            token = match.group(1)
            return shab(token.encode()), error_class
    return shab(f"rc:{rc}".encode()), "NONZERO_UNCLASSIFIED"


def apply() -> None:
    plan = preflight()
    auth = json.loads(AUTH.read_text())
    if stat.S_IMODE(AUTH.stat().st_mode) != 0o600 or not auth["approved"] or auth["consumed"] or auth["executor_sha256"] != sha(Path(__file__)):
        raise RuntimeError("authorization_invalid")
    backups = []
    try:
        for row in plan["current"]["current_targets"]:
            target, candidate = Path(row["target"]), Path(row["candidate"])
            backups.append((target, target.read_bytes(), row["mode"]))
            atomic_replace(target, candidate.read_bytes(), row["mode"])
        for row in plan["current"]["current_targets"]:
            if sha(Path(row["target"])) != row["post_sha256"]:
                raise RuntimeError("current_poststate")
        argv = ["bash", "scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"]
        run = subprocess.run(argv, cwd=PROJECT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        identity_sha, error_class = safe_identity(run.stdout, run.stderr, run.returncode)
        result = {
            "schema_version": "paishu/final-release-diagnostic-result-v1",
            "argv_sha256": shab(canon(argv)), "return_code": run.returncode,
            "stdout_sha256": shab(run.stdout), "stdout_bytes": len(run.stdout),
            "stderr_sha256": shab(run.stderr), "stderr_bytes": len(run.stderr),
            "first_failure_identity_sha256": None if run.returncode == 0 else identity_sha,
            "error_class": "NONE" if run.returncode == 0 else error_class,
            "raw_output_emitted": False,
        }
        result_sha = write_json(RESULT, result)
        if run.returncode != 0:
            rollback_error = False
            for target, data, mode in reversed(backups):
                try:
                    atomic_replace(target, data, mode)
                except BaseException:
                    rollback_error = True
            blocker = {
                "schema_version": "paishu/final-release-diagnostic-blocker-v1",
                "status": "ROLLED_BACK" if not rollback_error else "ROLLBACK_INCOMPLETE",
                "result_sha256": result_sha, "failed_gate": "final-release",
                "error_class": error_class, "first_failure_identity_sha256": identity_sha,
                "restored_preimages": 6 if not rollback_error else None,
                "source2_kept": True, "raw_output_emitted": False,
            }
            blocker_sha = write_json(BLOCKER, blocker)
            print(json.dumps({"ok": False, "return_code": run.returncode, "error_class": error_class, "first_failure_identity_sha256": identity_sha, "result_sha256": result_sha, "blocker_sha256": blocker_sha, "rollback": not rollback_error}, sort_keys=True))
            if rollback_error:
                raise RuntimeError("rollback_incomplete")
            return
        auth["consumed"] = True
        auth["consumed_result_sha256"] = result_sha
        auth_sha = write_json(AUTH, auth)
        receipt = {
            "schema_version": "paishu/current6-final-receipt-v1", "status": "RELEASE_GREEN",
            "target_count": 6, "result_sha256": result_sha,
            "prior_pass_receipts": {
                "installer": "6a75a97a01d9d19a2e7164ea75434215bd81b43ace9d2d8f493e18f4b3e883d1",
                "restore_dry_run": "fda5a6c9b824fbdce35ad46cc624dc3d90353887278c9c55db5e4e5f4b9ea352",
                "runtime": "8015660430e2dac6c8630da964fc1849b75d9e5a238158cfa685b980461776da",
            },
            "zip_sha256": sha(CURRENT / "PAISHU-Codex-Current.zip"),
            "memory_diff": memory_diff(), "queue_sha256": sha(QUEUE),
            "authorization_sha256_after_consumption": auth_sha,
            "rollback": False, "raw_output_emitted": False,
        }
        print(json.dumps({"ok": True, "status": "RELEASE_GREEN", "receipt_sha256": write_json(RECEIPT, receipt), "result_sha256": result_sha, "zip_sha256": receipt["zip_sha256"], "rollback": False}, sort_keys=True))
    except BaseException:
        for target, data, mode in reversed(backups):
            atomic_replace(target, data, mode)
        raise


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"prepare", "apply"}:
        raise SystemExit(2)
    prepare() if sys.argv[1] == "prepare" else apply()
