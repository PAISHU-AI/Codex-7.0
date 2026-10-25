#!/usr/bin/env python3
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
from pathlib import Path
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/partial-closeout-successor-evolution-staging-20260823-160000"
PROPOSAL = STAGE / "PARTIAL-CLOSEOUT-SUCCESSOR-LINK-V1-PORTABLE-PROMOTION-PROPOSAL.json"
CANONICAL = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
CANDIDATE = STAGE / "candidate/paishu-ceo-agent"
REV117 = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json"
EXPECTED = {
    "proposal": "476363735fab892c472b6a5aa1a265ef5c96507934483bef56431c40a82d7076",
    "target_set": "741004f674a75a24ae2d7a01dcde50181d94c156e5671fdcd063424eafaf2275",
    "apply": "4f8d32266c56b2c1cfc5dd3acf11d2676c86bab6263819279ddf63baf48aa958",
    "tree": "2aa9944d34827f5feb4b64be55a3f7b5de7f91ce1fc7a6dc16273fda12f057c5",
    "closure": "e447217c85f3403bb0e21fcfeb5a7fa6e5bb2247641949b312075e2aa2639a83",
    "plan": "f5f7a0f99f534f12104022bb37203b84f02c78a7bdafcc0b4f478d4f01e776fd",
    "rev117": "518dbd74999c96ae008ab410151b51f8e1892e197c66794423b977c514a8f42b",
    "catalog": "fc769a2166a2aef675688eb067279c4e1bd1698cf241483ef4c45b9bb394f283",
    "registry": "080ac175e718d3a06423fef73994d74db634d3a3b7aa4fce7089a3093859b7a3",
    "gap": "8ec99de5d3a4f1b344fe03a1d64934ecfb599e737d69e4edfec371f138970e59",
}


class ApplyError(RuntimeError):
    pass


def pairs(rows: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in rows:
        if key in result:
            raise ApplyError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)
    if not isinstance(value, dict):
        raise ApplyError("JSON root must be an object")
    return value


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def digest(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8") + b"\n"
    return hashlib.sha256(payload).hexdigest()


def regular_canonical(path: Path, *, mode: int | None = None) -> None:
    if not path.is_absolute() or path.is_symlink() or not path.is_file() or path.resolve() != path:
        raise ApplyError(f"noncanonical file: {path}")
    current = stat.S_IMODE(path.stat().st_mode)
    if mode is not None and current != mode:
        raise ApplyError(f"mode drift: {path}: {current:o}")
    cursor = path.parent
    while cursor != cursor.parent:
        if cursor.is_symlink():
            raise ApplyError(f"symlink ancestor: {cursor}")
        cursor = cursor.parent


def inventory(root: Path) -> list[dict[str, Any]]:
    if not root.exists():
        return []
    rows: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        if path.is_symlink():
            raise ApplyError(f"protected inventory contains symlink: {path}")
        if path.is_file():
            rows.append({
                "path": path.relative_to(root).as_posix(),
                "sha256": sha(path),
                "mode": f"{stat.S_IMODE(path.stat().st_mode):04o}",
            })
    return rows


def protected_snapshot() -> dict[str, Any]:
    queue = read_json(REV117)
    audit = Path(queue["audit_directory"])
    roots = {
        "live_agent": Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent"),
        "current": PROJECT / "输出/资产包工作区/Current",
        "manifests": PROJECT / "00_RUNTIME_GOVERNANCE/manifests",
        "audit": audit,
    }
    return {
        "roots": {name: inventory(path) for name, path in roots.items()},
        "files": {
            "rev117": sha(REV117),
            "catalog": sha(CANONICAL / "contracts/executable-task-catalog.json"),
            "registry": sha(CANONICAL / "contracts/internal-capability-registry.json"),
            "gap": sha(STAGE / "PARTIAL-CLOSEOUT-SUCCESSOR-CONTRACT-GAP.json"),
            "runtime_version": sha(PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"),
        },
    }


def verify_protected_expected(snapshot: dict[str, Any]) -> None:
    for key in ("rev117", "catalog", "registry", "gap"):
        if snapshot["files"][key] != EXPECTED[key]:
            raise ApplyError(f"protected prehash drift: {key}")
    queue = read_json(REV117)
    lineage = queue.get("audit_lineage") or {}
    audit = Path(queue["audit_directory"])
    expected_hashes = lineage.get("artifact_hashes") or {}
    for name, expected in expected_hashes.items():
        if sha(audit / name) != expected:
            raise ApplyError(f"Audit artifact drift: {name}")
    if expected_hashes.get("FINDINGS.jsonl") != queue.get("finding_snapshot_sha256"):
        raise ApplyError("Finding snapshot lineage drift")
    if lineage.get("artifact_set_sha256") != "ac83835068bdeb6332d57eeda8ccc535b8633c3e7ad62c8c2aa659d9802587ab":
        raise ApplyError("Audit artifact-set lineage drift")


def verify_proposal(value: dict[str, Any]) -> list[dict[str, Any]]:
    if sha(PROPOSAL) != EXPECTED["proposal"]:
        raise ApplyError("proposal SHA drift")
    rows = value.get("target_bindings")
    if not isinstance(rows, list) or len(rows) != 6:
        raise ApplyError("proposal target count drift")
    if digest([{key: row[key] for key in ("target", "pre_sha256", "post_sha256", "mode")} for row in rows]) != EXPECTED["target_set"]:
        raise ApplyError("target-set digest drift")
    if digest({"target_bindings": rows, "apply_contract": value["apply_contract"], "prohibited": value["prohibited"]}) != EXPECTED["apply"]:
        raise ApplyError("apply digest drift")
    if digest([{"source": row["source"], "post_sha256": row["post_sha256"]} for row in rows]) != EXPECTED["tree"]:
        raise ApplyError("candidate-tree digest drift")
    if digest(value["validation"]) != EXPECTED["closure"]:
        raise ApplyError("closure digest drift")
    plan_value = {
        "source_lineage": value["source_lineage"],
        "target_bindings": rows,
        "validation": value["validation"],
        "apply_contract": value["apply_contract"],
        "prohibited": value["prohibited"],
        "digests": {key: value["digests"][key] for key in (
            "target_set_sha256", "apply_sha256", "candidate_tree_sha256", "closure_sha256",
        )},
    }
    if digest(plan_value) != EXPECTED["plan"]:
        raise ApplyError("plan digest drift")
    expected_rel = {
        "scripts/task_queue.py", "scripts/validate_ceo_run.py",
        "tests/test_queue_e2e.py", "tests/test_queue_persistence_safety.py",
        "tests/test_validate_ceo_run.py", "contracts/control-plane-contract.md",
    }
    seen: set[str] = set()
    for row in rows:
        target = Path(row["target"])
        source = Path(row["source"])
        try:
            relative = target.relative_to(CANONICAL).as_posix()
            source_relative = source.relative_to(CANDIDATE).as_posix()
        except ValueError as exc:
            raise ApplyError("target/source escapes frozen roots") from exc
        if relative != source_relative or relative not in expected_rel or relative in seen:
            raise ApplyError("target/source set drift")
        seen.add(relative)
        mode = int(row["mode"], 8)
        regular_canonical(target, mode=mode)
        regular_canonical(source, mode=mode)
        if sha(target) != row["pre_sha256"] or sha(source) != row["post_sha256"]:
            raise ApplyError(f"target prehash or candidate posthash drift: {relative}")
        if row.get("operation") != "atomic-replace":
            raise ApplyError("operation drift")
    if seen != expected_rel:
        raise ApplyError("incomplete target set")
    return rows


def atomic_bytes(path: Path, payload: bytes, mode: int) -> None:
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        try:
            os.unlink(name)
        except FileNotFoundError:
            pass


def run_command(argv: list[str], cwd: Path, expected_count: int | None = None) -> dict[str, Any]:
    environment = dict(os.environ)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    result = subprocess.run(argv, cwd=cwd, env=environment, capture_output=True, text=True)
    combined = result.stdout + "\n" + result.stderr
    if result.returncode != 0:
        raise ApplyError(f"postgate failed: {' '.join(argv)}")
    count = None
    match = re.search(r"Ran (\d+) tests?", combined)
    if match:
        count = int(match.group(1))
    if expected_count is not None and count != expected_count:
        raise ApplyError(f"postgate test count drift: expected {expected_count}, got {count}")
    return {"argv": argv, "count": count, "stdout_sha256": hashlib.sha256(result.stdout.encode()).hexdigest(), "stderr_sha256": hashlib.sha256(result.stderr.encode()).hexdigest()}


def postgates() -> dict[str, Any]:
    python = "python3"
    focused = [
        "tests.test_queue_e2e.UnifiedQueueE2E.test_partial_closeout_successor_rebuilds_104_and_only_g15_exact14",
        "tests.test_queue_e2e.UnifiedQueueE2E.test_partial_closeout_successor_negative_contract_matrix",
        "tests.test_queue_persistence_safety.QueuePersistenceSafetyTests.test_partial_closeout_successor_fails_before_publish_on_reused_run_id",
        "tests.test_validate_ceo_run.ValidateCeoRunTests.test_accepts_partial_closeout_successor_with_strict_raw_binding",
        "tests.test_validate_ceo_run.ValidateCeoRunTests.test_rejects_partial_closeout_successor_forgery_matrix",
    ]
    results = {
        "focused": run_command([python, "-m", "unittest", *focused], CANONICAL, 5),
        "combined": run_command([python, "-m", "unittest", "tests.test_queue_persistence_safety", "tests.test_validate_ceo_run", "tests.test_queue_e2e"], CANONICAL, 108),
        "exact14": run_command([python, "-m", "unittest", "tests.test_queue_engine_exact14"], CANONICAL, 17),
        "legacy": run_command([python, "-m", "unittest", "tests.test_historical_predecessor_validator"], CANONICAL, 10),
        "full": run_command([python, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"], CANONICAL, 796),
    }
    portable_process = subprocess.run(
        [python, "scripts/validate_paishu_ceo_agent.py", "--portable-only"],
        cwd=PROJECT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
    )
    if portable_process.returncode != 0:
        raise ApplyError("Portable-only validator failed")
    portable_json = json.loads(portable_process.stdout)
    expected_portable = (
        portable_json.get("ok") is True
        and portable_json.get("unit_test_count") == 796
        and portable_json.get("executed_eval_pass_count") == 35
        and portable_json.get("governance_master_eval_pass_count") == 8
        and portable_json.get("queue_task_count") == 104
        and portable_json.get("internal_capability_count") == 5
        and portable_json.get("warnings") == []
        and portable_json.get("errors") == []
    )
    if not expected_portable:
        raise ApplyError("Portable-only summary drift")
    results["portable_only"] = {
        "argv": [python, "scripts/validate_paishu_ceo_agent.py", "--portable-only"],
        "count": portable_json.get("unit_test_count"),
        "stdout_sha256": hashlib.sha256(portable_process.stdout.encode()).hexdigest(),
        "stderr_sha256": hashlib.sha256(portable_process.stderr.encode()).hexdigest(),
        "summary": portable_json,
    }
    for path in [
        CANONICAL / "scripts/task_queue.py",
        CANONICAL / "scripts/validate_ceo_run.py",
        CANONICAL / "tests/test_queue_e2e.py",
        CANONICAL / "tests/test_queue_persistence_safety.py",
        CANONICAL / "tests/test_validate_ceo_run.py",
    ]:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    high_risk = re.compile(
        r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|AKIA[0-9A-Z]{16}|(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}"
    )
    for row in read_json(PROPOSAL)["target_bindings"]:
        if high_risk.search(Path(row["target"]).read_text(encoding="utf-8")):
            raise ApplyError("high-risk credential pattern detected")
    results["syntax"] = "PASS"
    results["secret_scan"] = "PASS"
    return results


def main() -> int:
    with PROPOSAL.open("rb") as proposal_handle:
        fcntl.flock(proposal_handle.fileno(), fcntl.LOCK_EX)
        proposal = read_json(PROPOSAL)
        rows = verify_proposal(proposal)
        before_protected = protected_snapshot()
        verify_protected_expected(before_protected)
        preimages = {
            row["target"]: {
                "bytes": Path(row["target"]).read_bytes(),
                "mode": int(row["mode"], 8),
                "pre": row["pre_sha256"],
                "post": row["post_sha256"],
            }
            for row in rows
        }
        replaced: list[dict[str, Any]] = []
        rollback_used = False
        try:
            for row in rows:
                target = Path(row["target"])
                if sha(target) != row["pre_sha256"]:
                    raise ApplyError("prehash drift immediately before replace")
                atomic_bytes(target, Path(row["source"]).read_bytes(), int(row["mode"], 8))
                if sha(target) != row["post_sha256"]:
                    raise ApplyError("posthash mismatch after replace")
                replaced.append(row)
            results = postgates()
            after_protected = protected_snapshot()
            if after_protected != before_protected:
                raise ApplyError("protected state changed during promotion")
        except BaseException:
            rollback_used = bool(replaced)
            for row in reversed(replaced):
                target = Path(row["target"])
                current = sha(target)
                if current not in {row["pre_sha256"], row["post_sha256"]}:
                    raise ApplyError("COMPENSATION_BLOCKED by third-party target drift")
                original = preimages[row["target"]]
                atomic_bytes(target, original["bytes"], original["mode"])
                if sha(target) != original["pre"]:
                    raise ApplyError("rollback preimage verification failed")
            raise
        output = {
            "ok": True,
            "status": "PORTABLE_PROMOTED_AWAITING_LIVE_A2",
            "proposal_sha256": sha(PROPOSAL),
            "target_count": len(rows),
            "targets": [
                {"path": row["target"], "pre_sha256": row["pre_sha256"], "post_sha256": row["post_sha256"], "mode": row["mode"]}
                for row in rows
            ],
            "validation": results,
            "rollback_used": rollback_used,
            "live_sync_performed": False,
            "successor_created": False,
        }
        print(json.dumps(output, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
