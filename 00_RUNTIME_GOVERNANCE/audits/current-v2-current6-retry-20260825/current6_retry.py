#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import secrets
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
PRIOR = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-final-apply-20260825"
PLAN = PRIOR / "FINAL-APPLY-PLAN.json"
AUTH = PRIOR / "FINAL-APPLY-AUTHORIZATION.json"
SOURCE_RECEIPT = PRIOR / "SOURCE2-APPLY-RECEIPT.json"
BLOCKER = PRIOR / "FINAL-APPLY-COMBINED-BLOCKER.json"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
CURRENT = PROJECT / "输出/资产包工作区/Current"
RETRY_AUTH = ROOT / "CURRENT6-RETRY-AUTHORIZATION.json"
RECEIPT = ROOT / "CURRENT6-RETRY-RECEIPT.json"
BINDINGS = {
    "plan_sha256": "91c18a3416ae1e7b2f35a23f861c27b46194cb6f8bb1b838a400f219c02f52f3",
    "authorization_sha256": "3a4fca7889ed7af9292c612684e9f1a1becdcfe0e2c22e069c978f2afa4e218f",
    "source_receipt_sha256": "68e412c79c61579d8feb2643b7cfdc07bd7bc4ac58a1a3086a8532c5dad8e1b4",
    "blocker_sha256": "29e44320c6fc0c69d8ee2c8026f229a2f51bc4ea9d58b42ad043cd9eccef5009",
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


def memory_snapshot() -> dict[str, object]:
    engine = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    spec = importlib.util.spec_from_file_location("task_queue_retry", engine)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    queue = json.loads(QUEUE.read_text())
    snap = module.current_fresh_memory_snapshot(queue)
    return {
        "portable_count": len(snap["inventory_evidence"]["portable_entries"]),
        "live_count": len(snap["inventory_evidence"]["live_entries"]),
        "portable_digest": snap["portable_digest"],
        "live_digest": snap["live_digest"],
        "difference_count": snap["difference_count"],
    }


def atomic_replace(path: Path, data: bytes, mode: int) -> None:
    tmp = path.with_name(f".{path.name}.paishu-current6-{secrets.token_hex(8)}.tmp")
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


def verify_bindings() -> tuple[dict, dict]:
    for key, path in (("plan_sha256", PLAN), ("authorization_sha256", AUTH), ("source_receipt_sha256", SOURCE_RECEIPT), ("blocker_sha256", BLOCKER)):
        if sha(path) != BINDINGS[key] or path.is_symlink() or not path.is_file():
            raise RuntimeError("binding_drift")
    plan = json.loads(PLAN.read_text())
    auth = json.loads(AUTH.read_text())
    if auth["consumed_phases"] != ["source2"]:
        raise RuntimeError("authorization_state")
    if sha(QUEUE) != plan["queue_sha256"]:
        raise RuntimeError("queue_drift")
    memory = memory_snapshot()
    if memory["difference_count"] != 0 or memory["portable_digest"] != memory["live_digest"]:
        raise RuntimeError("memory_drift")
    for row in plan["source"]["source_targets"]:
        target = Path(row["target"])
        if target.is_symlink() or not target.is_file() or sha(target) != row["post_sha256"]:
            raise RuntimeError("source_post_drift")
    for row in plan["current"]["current_targets"]:
        target, candidate = Path(row["target"]), Path(row["candidate"])
        if target.is_symlink() or candidate.is_symlink() or target.parent.is_symlink() or target.parent.resolve(strict=True) != target.parent:
            raise RuntimeError("current_path_invalid")
        if not target.is_file() or not candidate.is_file() or sha(target) != row["pre_sha256"] or sha(candidate) != row["post_sha256"] or stat.S_IMODE(target.stat().st_mode) != row["mode"]:
            raise RuntimeError("current_preimage_drift")
    expected_names = sorted(Path(row["target"]).name for row in plan["current"]["current_targets"])
    if sorted(path.name for path in CURRENT.iterdir() if path.is_file()) != expected_names:
        raise RuntimeError("current_exact6_drift")
    return plan, auth


def prepare() -> None:
    plan, _ = verify_bindings()
    retry = {
        "schema_version": "paishu/current6-persist-before-decision-retry-authorization-v1",
        "approved": True,
        "single_use": True,
        "consumed": False,
        **BINDINGS,
        "executor_sha256": sha(Path(__file__)),
        "target_count": 6,
        "targets_digest": shab(canon(plan["current"]["current_targets"])),
        "gate_order": ["installer_bash_n", "restore_dry_run", "final_release", "audit_portable_runtime"],
        "rollback": "restore6_preimages_keep_source2",
        "raw_values_included": False,
    }
    retry["authorization_digest"] = shab(canon(retry))
    print(json.dumps({"ok": True, "retry_authorization_sha256": write_json(RETRY_AUTH, retry), "targets_digest": retry["targets_digest"], "authorization_digest": retry["authorization_digest"]}, sort_keys=True))


def execute_gate(name: str, argv: list[str], marker: str) -> dict[str, object]:
    result = subprocess.run(argv, cwd=PROJECT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    receipt = {
        "schema_version": "paishu/current6-gate-result-v1",
        "gate": name,
        "argv_sha256": shab(canon(argv)),
        "return_code": result.returncode,
        "stdout_sha256": shab(result.stdout),
        "stdout_bytes": len(result.stdout),
        "stderr_sha256": shab(result.stderr),
        "stderr_bytes": len(result.stderr),
        "safe_marker": marker,
        "safe_marker_value": False,
        "raw_output_emitted": False,
    }
    if marker == "syntax_ok":
        receipt["safe_marker_value"] = result.returncode == 0
    elif marker == "restore_dry_run_ready":
        receipt["safe_marker_value"] = b"restore_dry_run_ready=1" in result.stdout and b"restore_dry_run_ready=0" not in result.stdout
    elif marker == "final_release_green":
        receipt["safe_marker_value"] = result.returncode == 0
    elif marker == "runtime_ok":
        try:
            receipt["safe_marker_value"] = json.loads(result.stdout).get("ok") is True
        except Exception:
            receipt["safe_marker_value"] = False
    receipt["result_sha256"] = write_json(ROOT / f"GATE-{name}.json", receipt)
    return receipt


def apply() -> None:
    plan, auth = verify_bindings()
    retry = json.loads(RETRY_AUTH.read_text())
    if stat.S_IMODE(RETRY_AUTH.stat().st_mode) != 0o600 or not retry["approved"] or retry["consumed"] or retry["executor_sha256"] != sha(Path(__file__)):
        raise RuntimeError("retry_authorization_invalid")
    backups = []
    gate_results = []
    rollback = False
    try:
        for row in plan["current"]["current_targets"]:
            target, candidate = Path(row["target"]), Path(row["candidate"])
            backups.append((target, target.read_bytes(), row["mode"]))
            atomic_replace(target, candidate.read_bytes(), row["mode"])
        for row in plan["current"]["current_targets"]:
            if sha(Path(row["target"])) != row["post_sha256"]:
                raise RuntimeError("current_poststate")
        for side, target in (("PAISHU-Codex-Current.SHA256.txt", "PAISHU-Codex-Current.zip"), ("PAISHU-Codex-Current.install.sh.SHA256.txt", "PAISHU-Codex-Current.install.sh"), ("PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt", "PAISHU-Codex-Current.system-prompt-runtime.txt")):
            if (CURRENT / side).read_text().split()[0] != sha(CURRENT / target):
                raise RuntimeError("checksum")
        with zipfile.ZipFile(CURRENT / "PAISHU-Codex-Current.zip") as archive:
            if archive.testzip() is not None or len(archive.namelist()) != len(set(archive.namelist())):
                raise RuntimeError("zip_integrity")
        specs = [
            ("installer-bash-n", ["bash", "-n", str(CURRENT / "PAISHU-Codex-Current.install.sh")], "syntax_ok"),
            ("restore-dry-run", ["bash", "scripts/restore_on_new_mac.sh", "--dry-run"], "restore_dry_run_ready"),
            ("final-release", ["bash", "scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"], "final_release_green"),
            ("audit-portable-runtime", ["python3", "scripts/audit_portable_runtime.py"], "runtime_ok"),
        ]
        for name, argv, marker in specs:
            gate_results.append(execute_gate(name, argv, marker))
        failed = [row["gate"] for row in gate_results if row["return_code"] != 0 or row["safe_marker_value"] is not True]
        aggregate = {
            "schema_version": "paishu/current6-gate-aggregate-v1",
            "gate_count": 4,
            "result_sha256": {row["gate"]: row["result_sha256"] for row in gate_results},
            "failed_gates": failed,
            "all_pass": not failed,
            "raw_output_emitted": False,
        }
        aggregate_sha = write_json(ROOT / "CURRENT6-GATE-AGGREGATE.json", aggregate)
        if failed:
            raise RuntimeError("gate_failure:" + ",".join(failed))
        memory = memory_snapshot()
        if memory["difference_count"] != 0 or sha(QUEUE) != plan["queue_sha256"]:
            raise RuntimeError("protected_post_drift")
    except BaseException as exc:
        rollback_error = False
        for target, data, mode in reversed(backups):
            try:
                atomic_replace(target, data, mode)
            except BaseException:
                rollback_error = True
        rollback = True
        failure = {
            "schema_version": "paishu/current6-retry-failure-v1",
            "status": "ROLLED_BACK" if not rollback_error else "ROLLBACK_INCOMPLETE",
            "error_class": str(exc).split(":", 1)[0],
            "failed_gates": [] if not (ROOT / "CURRENT6-GATE-AGGREGATE.json").exists() else json.loads((ROOT / "CURRENT6-GATE-AGGREGATE.json").read_text())["failed_gates"],
            "restored_preimages": 6 if not rollback_error else None,
            "source2_kept": True,
            "raw_output_emitted": False,
        }
        failure_sha = write_json(ROOT / "CURRENT6-RETRY-FAILURE.json", failure)
        print(json.dumps({"ok": False, "failure_sha256": failure_sha, "failed_gates": failure["failed_gates"], "rollback": not rollback_error}, sort_keys=True))
        if rollback_error:
            raise RuntimeError("rollback_incomplete")
        return
    retry["consumed"] = True
    retry["consumed_result_sha256"] = aggregate_sha
    retry_sha = write_json(RETRY_AUTH, retry)
    auth["consumed_phases"].append("current6")
    auth_sha = write_json(AUTH, auth)
    receipt = {
        "schema_version": "paishu/current6-persist-before-decision-retry-receipt-v1",
        "status": "RELEASE_GREEN",
        "target_count": 6,
        "zip_sha256": sha(CURRENT / "PAISHU-Codex-Current.zip"),
        "checksum_pairs": 3,
        "gate_aggregate_sha256": aggregate_sha,
        "gate_result_sha256": {row["gate"]: row["result_sha256"] for row in gate_results},
        "memory": memory,
        "queue_sha256": sha(QUEUE),
        "source_receipt_sha256": BINDINGS["source_receipt_sha256"],
        "authorization_sha256_after_consumption": auth_sha,
        "retry_authorization_sha256_after_consumption": retry_sha,
        "rollback": rollback,
        "raw_values_emitted": False,
    }
    print(json.dumps({"ok": True, "status": "RELEASE_GREEN", "receipt_sha256": write_json(RECEIPT, receipt), "zip_sha256": receipt["zip_sha256"], "authorization_sha256": auth_sha, "retry_authorization_sha256": retry_sha, "rollback": False}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"prepare", "apply"}:
        raise SystemExit(2)
    prepare() if sys.argv[1] == "prepare" else apply()
