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
V1_ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-final-release-diagnostic-20260825"
V1_SCRIPT = V1_ROOT / "final_release_diagnostic.py"
PRIOR_RESULT = V1_ROOT / "FINAL-RELEASE-DIAGNOSTIC-RESULT.json"
PRIOR_BLOCKER = V1_ROOT / "FINAL-RELEASE-DIAGNOSTIC-BLOCKER.json"
AUTH = ROOT / "FINAL-RELEASE-DIAGNOSTIC-V2-AUTHORIZATION.json"
RESULT = ROOT / "FINAL-RELEASE-DIAGNOSTIC-V2-RESULT.json"
BLOCKER = ROOT / "FINAL-RELEASE-DIAGNOSTIC-V2-BLOCKER.json"
RECEIPT = ROOT / "CURRENT6-FINAL-RELEASE-RECEIPT.json"
PRIOR_RESULT_SHA = "14136a3c616a4868fbe4fc3b0131729c2062da56e0e5dc35db9fa24130f4e870"
PRIOR_BLOCKER_SHA = "e9db05ffc889ee2a1e6b1ea8def90549deae448ac6f1923bdf2fb6d0c877a45b"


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


def load_v1():
    spec = importlib.util.spec_from_file_location("final_release_diag_v1", V1_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def safe_token(value: str) -> str:
    value = re.sub(r"/Users/[^\s\"']+", "<USER_PATH>", value)
    value = re.sub(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*\S+", r"\1=<REDACTED>", value)
    value = re.sub(r"[^A-Za-z0-9_.:<>()\[\]-]+", "_", value).strip("_")
    return value[:240]


def classify(stdout: bytes, stderr: bytes, rc: int) -> tuple[str, str, str]:
    text = (stderr + b"\n" + stdout).decode("utf-8", "replace")
    patterns = [
        (r"(?m)^(FAIL|ERROR):\s*([^\n(]+)\s*\(([^\n)]+)\)", "UNITTEST_FAILURE"),
        (r"(?m)^FAILED\s+[^\n:]*::([A-Za-z_][A-Za-z0-9_]*)\s+-\s+([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception|Failure))", "PYTEST_FAILURE"),
        (r"(?m)^([A-Za-z_][A-Za-z0-9_.]*(?:AssertionError|Error|Exception|Failure)):\s*", "PYTHON_EXCEPTION"),
        (r"(?m)^FAIL:\s*([^\n]+)", "RELEASE_CONTRACT_FAILURE"),
        (r"(?m)^ERROR:\s*([^\n]+)", "RELEASE_COMMAND_ERROR"),
    ]
    for pattern, error_class in patterns:
        match = re.search(pattern, text)
        if not match:
            continue
        groups = [safe_token(part) for part in match.groups()]
        if error_class == "UNITTEST_FAILURE":
            identity = groups[2] + "." + groups[1]
            detail = groups[0]
        else:
            identity = groups[0]
            detail = groups[-1]
        return identity, error_class, detail
    for line in text.splitlines():
        if any(word in line for word in ("FAIL", "ERROR", "Error", "Exception", "Assertion")):
            sanitized = safe_token(line)
            if sanitized:
                return sanitized, "SANITIZED_FAILURE_LINE", "nonzero"
    return "final_release_check", "NONZERO_UNCLASSIFIED", f"rc_{rc}"


def preflight():
    if sha(PRIOR_RESULT) != PRIOR_RESULT_SHA or sha(PRIOR_BLOCKER) != PRIOR_BLOCKER_SHA:
        raise RuntimeError("prior_diagnostic_drift")
    v1 = load_v1()
    plan = v1.preflight()
    return v1, plan


def prepare() -> None:
    _, plan = preflight()
    auth = {
        "schema_version": "paishu/final-release-diagnostic-v2-authorization-v1",
        "approved": True, "single_use": True, "consumed": False,
        "prior_result_sha256": PRIOR_RESULT_SHA, "prior_blocker_sha256": PRIOR_BLOCKER_SHA,
        "final_plan_sha256": "91c18a3416ae1e7b2f35a23f861c27b46194cb6f8bb1b838a400f219c02f52f3",
        "source_receipt_sha256": "68e412c79c61579d8feb2643b7cfdc07bd7bc4ac58a1a3086a8532c5dad8e1b4",
        "package_proposal_sha256": "2ba5111051a8b7bbe2260633ab6065de7ea6c87370e3b05ac548a59687c8fd96",
        "executor_sha256": sha(Path(__file__)),
        "target_digest": shab(canon(plan["current"]["current_targets"])),
        "argv": ["bash", "scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"],
        "target_count": 6, "rollback": "restore6_keep_source2", "raw_values_included": False,
    }
    auth["authorization_digest"] = shab(canon(auth))
    print(json.dumps({"ok": True, "authorization_sha256": write_json(AUTH, auth), "target_digest": auth["target_digest"], "authorization_digest": auth["authorization_digest"]}, sort_keys=True))


def apply() -> None:
    v1, plan = preflight()
    auth = json.loads(AUTH.read_text())
    if stat.S_IMODE(AUTH.stat().st_mode) != 0o600 or not auth["approved"] or auth["consumed"] or auth["executor_sha256"] != sha(Path(__file__)):
        raise RuntimeError("authorization_invalid")
    backups = []
    for row in plan["current"]["current_targets"]:
        target, candidate = Path(row["target"]), Path(row["candidate"])
        backups.append((target, target.read_bytes(), row["mode"]))
        v1.atomic_replace(target, candidate.read_bytes(), row["mode"])
    try:
        for row in plan["current"]["current_targets"]:
            if sha(Path(row["target"])) != row["post_sha256"]:
                raise RuntimeError("current_poststate")
        argv = ["bash", "scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"]
        run = subprocess.run(argv, cwd=PROJECT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        identity, error_class, safe_summary = classify(run.stdout, run.stderr, run.returncode)
        result = {
            "schema_version": "paishu/final-release-diagnostic-v2-result-v1",
            "argv_sha256": shab(canon(argv)), "return_code": run.returncode,
            "stdout_sha256": shab(run.stdout), "stdout_bytes": len(run.stdout),
            "stderr_sha256": shab(run.stderr), "stderr_bytes": len(run.stderr),
            "first_failure_test": None if run.returncode == 0 else identity,
            "error_class": "NONE" if run.returncode == 0 else error_class,
            "sanitized_summary": "pass" if run.returncode == 0 else safe_summary,
            "raw_output_persisted": False, "raw_output_emitted": False,
        }
        result_sha = write_json(RESULT, result)
        if run.returncode != 0:
            rollback_error = False
            for target, data, mode in reversed(backups):
                try:
                    v1.atomic_replace(target, data, mode)
                except BaseException:
                    rollback_error = True
            blocker = {
                "schema_version": "paishu/final-release-diagnostic-v2-blocker-v1",
                "status": "ROLLED_BACK" if not rollback_error else "ROLLBACK_INCOMPLETE",
                "result_sha256": result_sha, "failed_gate": "final-release",
                "first_failure_test": identity, "error_class": error_class,
                "sanitized_summary": safe_summary,
                "restored_preimages": 6 if not rollback_error else None,
                "source2_kept": True, "raw_output_persisted": False, "raw_output_emitted": False,
            }
            blocker_sha = write_json(BLOCKER, blocker)
            print(json.dumps({"ok": False, "return_code": run.returncode, "first_failure_test": identity, "error_class": error_class, "sanitized_summary": safe_summary, "result_sha256": result_sha, "blocker_sha256": blocker_sha, "rollback": not rollback_error}, sort_keys=True))
            if rollback_error:
                raise RuntimeError("rollback_incomplete")
            return
        auth["consumed"] = True
        auth["consumed_result_sha256"] = result_sha
        auth_sha = write_json(AUTH, auth)
        receipt = {
            "schema_version": "paishu/current6-final-release-receipt-v1", "status": "RELEASE_GREEN",
            "target_count": 6, "result_sha256": result_sha,
            "prior_pass_receipts": {"installer": "6a75a97a01d9d19a2e7164ea75434215bd81b43ace9d2d8f493e18f4b3e883d1", "restore_dry_run": "fda5a6c9b824fbdce35ad46cc624dc3d90353887278c9c55db5e4e5f4b9ea352", "runtime": "8015660430e2dac6c8630da964fc1849b75d9e5a238158cfa685b980461776da"},
            "zip_sha256": sha(v1.CURRENT / "PAISHU-Codex-Current.zip"), "memory_diff": v1.memory_diff(),
            "queue_sha256": sha(v1.QUEUE), "authorization_sha256_after_consumption": auth_sha,
            "rollback": False, "raw_output_persisted": False, "raw_output_emitted": False,
        }
        print(json.dumps({"ok": True, "status": "RELEASE_GREEN", "receipt_sha256": write_json(RECEIPT, receipt), "result_sha256": result_sha, "zip_sha256": receipt["zip_sha256"], "rollback": False}, sort_keys=True))
    except BaseException:
        for target, data, mode in reversed(backups):
            v1.atomic_replace(target, data, mode)
        raise


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"prepare", "apply"}:
        raise SystemExit(2)
    prepare() if sys.argv[1] == "prepare" else apply()
