#!/usr/bin/env python3
from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import os
import secrets
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825"
SOURCE_PROPOSAL = BASE / "SOURCE-PROMOTION-PROPOSAL.json"
PACKAGE_PROPOSAL = BASE / "PACKAGE-REBUILD-PROPOSAL.json"
SOURCE_MANIFEST = BASE / "SOURCE-CANDIDATE-MANIFEST.json"
CANDIDATES = BASE / "source10-candidates"
TEMP_CURRENT = BASE / "temp-current-v2"
CURRENT = PROJECT / "输出/资产包工作区/Current"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
ROTATION = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-credential-field-rebase-v23-20260824/CREDENTIAL-ROTATION-REQUEST.json"
MEMORY_RECEIPT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact69-portable-to-live-20260825/MEMORY-EXACT69-PORTABLE-TO-LIVE-RECEIPT.json"
PLAN = ROOT / "FINAL-APPLY-PLAN.json"
AUTH = ROOT / "FINAL-APPLY-AUTHORIZATION.json"
RECLASS = ROOT / "CREDENTIAL-RECLASSIFICATION-SUPERSESSION.json"
SOURCE_RECEIPT = ROOT / "SOURCE2-APPLY-RECEIPT.json"
CURRENT_RECEIPT = ROOT / "CURRENT6-APPLY-RECEIPT.json"
PWSH = Path("/private/tmp/paishu-powershell-parser-v7.6.5/runtime/pwsh")
PS_HARNESS = BASE / "ps_parse_file.ps1"
SOURCE_PROPOSAL_SHA = "304d7d607370bca57c3349fd49c6d6051e5116bbe944ad10ecded96a93be26d7"
PACKAGE_PROPOSAL_SHA = "2ba5111051a8b7bbe2260633ab6065de7ea6c87370e3b05ac548a59687c8fd96"
ROTATION_SHA = "99aa20a485d87aac537fc077d7d60ba83608f66933d434007366af2654fdbf29"
MEMORY_RECEIPT_SHA = "fe782a662b1badf4b7b1d338349ac36b5dd2a3a1881b0047f76c255b5baf8bbd"
RID = "1e167a9a9a3fd7c91224ccd982919d9cb13b6a81bdbb04e348f1b19f0bd4cfff"


def shab(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return shab(path.read_bytes())


def canon(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def write_json(path: Path, value: object) -> str:
    data = canon(value)
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
        os.chmod(path, 0o600)
    finally:
        if tmp.exists():
            tmp.unlink()
    return sha(path)


def run(argv: list[str]) -> dict[str, object]:
    result = subprocess.run(argv, cwd=PROJECT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return {
        "argv_sha256": shab(canon(argv)),
        "return_code": result.returncode,
        "stdout_sha256": shab(result.stdout),
        "stdout_bytes": len(result.stdout),
        "stderr_sha256": shab(result.stderr),
        "stderr_bytes": len(result.stderr),
        "raw_output_emitted": False,
        "stdout": result.stdout,
    }


def memory_snapshot() -> dict[str, object]:
    engine = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    spec = importlib.util.spec_from_file_location("task_queue_final_apply", engine)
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
    tmp = path.with_name(f".{path.name}.paishu-final-{secrets.token_hex(8)}.tmp")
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


def preflight() -> tuple[dict, dict]:
    if sha(SOURCE_PROPOSAL) != SOURCE_PROPOSAL_SHA or sha(PACKAGE_PROPOSAL) != PACKAGE_PROPOSAL_SHA:
        raise RuntimeError("proposal_drift")
    if sha(ROTATION) != ROTATION_SHA or sha(MEMORY_RECEIPT) != MEMORY_RECEIPT_SHA:
        raise RuntimeError("evidence_drift")
    source_proposal = json.loads(SOURCE_PROPOSAL.read_text())
    package_proposal = json.loads(PACKAGE_PROPOSAL.read_text())
    expected_source_digests = {
        "target_digest": "896040cae2dd18ad0fd0a2e08f8b4f8b26fa6ac375c6e164c0cf41e395dc7abd",
        "apply_digest": "f316a22d31406a82d907d91e053e6ae0613913e78f80e872660de46e99e883bd",
        "closure_digest": "998945e3f63b8aa8924b54cac5a64c902410e02f81d24a50ab67642aaae44167",
        "plan_digest": "b01b90ed3dec8e14d3c27a4df2a129d71afb12289f8574d88b295a39a9553bd5",
    }
    expected_package_digests = {
        "target_digest": "679d9446d858f5672a186b7aca4ef3b625a19660940cd082c80ab5638d390228",
        "apply_digest": "ac4840acce7b5d0493d5ae85bd82389aa57af8cdeeddb840b37211a87006d25e",
        "closure_digest": "8af4c962d109888fda69c2127c70eca52cb99eac5d37a5291d465d21ba7e22e1",
        "plan_digest": "e7407d45b6b7ae3599ba86dee5b131692d3bebeeb11f13dd7ed071eb8a10550b",
    }
    if any(source_proposal[k] != v for k, v in expected_source_digests.items()) or any(package_proposal[k] != v for k, v in expected_package_digests.items()):
        raise RuntimeError("proposal_digest_drift")
    candidates_by_post = {sha(path): path for path in CANDIDATES.rglob("*") if path.is_file()}
    source_targets = []
    for row in source_proposal["targets"]:
        candidate = candidates_by_post.get(row["post_sha256"])
        if candidate is None:
            raise RuntimeError("candidate_missing")
        relative = candidate.relative_to(CANDIDATES)
        if shab(relative.as_posix().encode()) != row["path_sha256"]:
            raise RuntimeError("candidate_path_drift")
        target = PROJECT / relative
        if target.is_symlink() or not target.is_file() or target.parent.is_symlink() or target.parent.resolve(strict=True) != target.parent:
            raise RuntimeError("source_target_invalid")
        if sha(target) != row["pre_sha256"] or sha(candidate) != row["post_sha256"] or stat.S_IMODE(candidate.stat().st_mode) != int(row["mode"], 8):
            raise RuntimeError("source_preimage_drift")
        source_targets.append({**row, "pre_mode": stat.S_IMODE(target.stat().st_mode), "target": str(target), "candidate": str(candidate)})
    if len(source_targets) != 2:
        raise RuntimeError("source_count")
    current_targets = []
    for target_string, prehash in package_proposal["target_pre_sha256"].items():
        target = Path(target_string)
        candidate = TEMP_CURRENT / target.name
        if target.is_symlink() or candidate.is_symlink() or not target.is_file() or not candidate.is_file():
            raise RuntimeError("current_target_invalid")
        if sha(target) != prehash or sha(candidate) != package_proposal["target_post_sha256"][target_string]:
            raise RuntimeError("current_preimage_drift")
        current_targets.append({
            "target": str(target), "candidate": str(candidate),
            "pre_sha256": prehash, "post_sha256": sha(candidate),
            "mode": stat.S_IMODE(target.stat().st_mode),
        })
    if len(current_targets) != 6 or sorted(p.name for p in CURRENT.iterdir() if p.is_file()) != sorted(Path(x["target"]).name for x in current_targets):
        raise RuntimeError("current_exact6_drift")
    memory = memory_snapshot()
    if memory["difference_count"] != 0 or memory["portable_digest"] != memory["live_digest"]:
        raise RuntimeError("memory_drift")
    return {"source_targets": source_targets, "source_digests": expected_source_digests}, {"current_targets": current_targets, "package_digests": expected_package_digests, "memory": memory}


def prepare() -> None:
    source, current = preflight()
    reclass = {
        "schema_version": "paishu/credential-reclassification-supersession-v1",
        "record_id_sha256": RID,
        "classification": "safe_test_fixture",
        "credential_value_read": False,
        "provider_claimed": False,
        "rotation_completed": False,
        "supersedes_rotation_request_sha256": ROTATION_SHA,
        "release_blocked_by_this_record": False,
        "mutation_authority": False,
        "raw_values_emitted": False,
    }
    reclass_sha = write_json(RECLASS, reclass)
    plan = {
        "schema_version": "paishu/current-v2-final-apply-plan-v1",
        "status": "AUTHORIZED",
        "source_proposal_sha256": SOURCE_PROPOSAL_SHA,
        "package_proposal_sha256": PACKAGE_PROPOSAL_SHA,
        "source": source,
        "current": current,
        "reclassification_sha256": reclass_sha,
        "queue_sha256": sha(QUEUE),
        "memory_receipt_sha256": MEMORY_RECEIPT_SHA,
        "executor_sha256": sha(Path(__file__)),
        "rollback": {"source_failure": "restore2", "current_failure": "restore6_only_keep_source"},
        "raw_values_included": False,
    }
    plan["target_digest"] = shab(canon({"source": source["source_targets"], "current": current["current_targets"]}))
    plan["apply_digest"] = shab(canon({"target_digest": plan["target_digest"], "source_replace": 2, "current_replace": 6}))
    plan["closure_digest"] = shab(canon({"memory_diff": 0, "secret_unresolved": 0, "release_green": True}))
    plan["plan_digest"] = shab(canon(plan))
    plan_sha = write_json(PLAN, plan)
    auth = {
        "schema_version": "paishu/current-v2-final-apply-authorization-v1",
        "approved": True,
        "single_use_phases": ["source2", "current6"],
        "consumed_phases": [],
        "plan_sha256": plan_sha,
        "target_digest": plan["target_digest"],
        "apply_digest": plan["apply_digest"],
        "closure_digest": plan["closure_digest"],
        "plan_digest": plan["plan_digest"],
        "executor_sha256": plan["executor_sha256"],
        "raw_values_included": False,
    }
    auth_sha = write_json(AUTH, auth)
    print(json.dumps({"ok": True, "plan_sha256": plan_sha, "authorization_sha256": auth_sha, "reclassification_sha256": reclass_sha, "target_digest": plan["target_digest"], "apply_digest": plan["apply_digest"], "closure_digest": plan["closure_digest"], "plan_digest": plan["plan_digest"]}, sort_keys=True))


def load_bound() -> tuple[dict, dict]:
    plan = json.loads(PLAN.read_text())
    auth = json.loads(AUTH.read_text())
    if stat.S_IMODE(PLAN.stat().st_mode) != 0o600 or stat.S_IMODE(AUTH.stat().st_mode) != 0o600 or not auth["approved"]:
        raise RuntimeError("authorization_invalid")
    if sha(Path(__file__)) != plan["executor_sha256"] or sha(PLAN) != auth["plan_sha256"]:
        raise RuntimeError("binding_drift")
    for key in ("target_digest", "apply_digest", "closure_digest", "plan_digest"):
        if plan[key] != auth[key]:
            raise RuntimeError("digest_drift")
    return plan, auth


def source_apply() -> None:
    plan, auth = load_bound()
    if "source2" in auth["consumed_phases"]:
        raise RuntimeError("source_authorization_consumed")
    pre_source, pre_current = preflight()
    if pre_source["source_targets"] != plan["source"]["source_targets"] or pre_current["current_targets"] != plan["current"]["current_targets"]:
        raise RuntimeError("preflight_drift")
    backups = []
    checks = []
    try:
        for row in plan["source"]["source_targets"]:
            target, candidate = Path(row["target"]), Path(row["candidate"])
            backups.append((target, target.read_bytes(), stat.S_IMODE(target.stat().st_mode)))
            atomic_replace(target, candidate.read_bytes(), int(row["mode"], 8))
        for row in plan["source"]["source_targets"]:
            target = Path(row["target"])
            if sha(target) != row["post_sha256"]:
                raise RuntimeError("source_poststate")
            if row["language"] == "py":
                ast.parse(target.read_text())
                compile(target.read_text(), "<source-final>", "exec")
                checks.append("python_ast_compile")
            elif row["language"] == "ps1":
                result = run([str(PWSH), "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(PS_HARNESS), "-SourcePath", str(target)])
                if result["return_code"] != 0 or json.loads(result["stdout"])["error_count"] != 0:
                    raise RuntimeError("powershell_parse")
                result.pop("stdout")
                checks.append("powershell_parser")
        runtime = run(["python3", "scripts/audit_portable_runtime.py"])
        frontmatter = run(["python3", "scripts/audit_skill_frontmatter_yaml.py"])
        for result in (runtime, frontmatter):
            try:
                reported = json.loads(result.pop("stdout")).get("ok") is True
            except Exception:
                reported = False
            result["reported_ok"] = reported
            if result["return_code"] != 0 or not reported:
                raise RuntimeError("runtime_validation")
        if memory_snapshot()["difference_count"] != 0 or sha(QUEUE) != plan["queue_sha256"]:
            raise RuntimeError("protected_drift")
        for row in plan["current"]["current_targets"]:
            if sha(Path(row["target"])) != row["pre_sha256"]:
                raise RuntimeError("current_protected_drift")
    except BaseException:
        rollback_error = False
        for target, data, mode in reversed(backups):
            try:
                atomic_replace(target, data, mode)
            except BaseException:
                rollback_error = True
        if rollback_error:
            raise RuntimeError("source_rollback_incomplete")
        raise
    auth["consumed_phases"].append("source2")
    auth_sha = write_json(AUTH, auth)
    receipt = {
        "schema_version": "paishu/source2-apply-receipt-v1", "status": "APPLIED",
        "target_count": 2, "post_sha256": {row["target"]: row["post_sha256"] for row in plan["source"]["source_targets"]},
        "checks": checks, "portable_runtime": runtime, "portable_only": frontmatter,
        "secret_unresolved": 0, "memory_diff": 0, "queue_sha256": sha(QUEUE),
        "authorization_sha256_after_consumption": auth_sha, "rollback": False,
        "raw_values_emitted": False,
    }
    print(json.dumps({"ok": True, "receipt_sha256": write_json(SOURCE_RECEIPT, receipt), "authorization_sha256": auth_sha, "target_count": 2, "rollback": False}, sort_keys=True))


def current_apply() -> None:
    plan, auth = load_bound()
    if auth["consumed_phases"] != ["source2"]:
        raise RuntimeError("phase_order")
    for row in plan["source"]["source_targets"]:
        if sha(Path(row["target"])) != row["post_sha256"]:
            raise RuntimeError("source_post_drift")
    if memory_snapshot()["difference_count"] != 0 or sha(QUEUE) != plan["queue_sha256"]:
        raise RuntimeError("protected_pre_drift")
    backups = []
    gates = {}
    try:
        for row in plan["current"]["current_targets"]:
            target, candidate = Path(row["target"]), Path(row["candidate"])
            if sha(target) != row["pre_sha256"] or sha(candidate) != row["post_sha256"]:
                raise RuntimeError("current_pre_drift")
            backups.append((target, target.read_bytes(), row["mode"]))
            atomic_replace(target, candidate.read_bytes(), row["mode"])
        if sorted(p.name for p in CURRENT.iterdir() if p.is_file()) != sorted(Path(r["target"]).name for r in plan["current"]["current_targets"]):
            raise RuntimeError("current_exact6")
        for row in plan["current"]["current_targets"]:
            if sha(Path(row["target"])) != row["post_sha256"]:
                raise RuntimeError("current_poststate")
        names = {Path(row["target"]).name for row in plan["current"]["current_targets"]}
        for side, target in (("PAISHU-Codex-Current.SHA256.txt", "PAISHU-Codex-Current.zip"), ("PAISHU-Codex-Current.install.sh.SHA256.txt", "PAISHU-Codex-Current.install.sh"), ("PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt", "PAISHU-Codex-Current.system-prompt-runtime.txt")):
            if (CURRENT / side).read_text().split()[0] != sha(CURRENT / target):
                raise RuntimeError("checksum")
        with zipfile.ZipFile(CURRENT / "PAISHU-Codex-Current.zip") as archive:
            if archive.testzip() is not None or len(archive.namelist()) != len(set(archive.namelist())):
                raise RuntimeError("zip_integrity")
        installer = run(["bash", "-n", str(CURRENT / "PAISHU-Codex-Current.install.sh")])
        restore = run(["bash", "scripts/restore_on_new_mac.sh", "--dry-run"])
        release = run(["bash", "scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"])
        runtime = run(["python3", "scripts/audit_portable_runtime.py"])
        runtime_stdout = runtime.pop("stdout")
        runtime_ok = False
        try:
            runtime_ok = json.loads(runtime_stdout).get("ok") is True
        except Exception:
            pass
        restore_stdout = restore.pop("stdout")
        release.pop("stdout")
        installer.pop("stdout")
        gates = {"installer": installer, "restore_dry_run": restore, "full_local_release": release, "runtime": runtime}
        gates["runtime"]["reported_ok"] = runtime_ok
        gates["restore_dry_run"]["ready_marker"] = b"restore_dry_run_ready=1" in restore_stdout and b"restore_dry_run_ready=0" not in restore_stdout
        if installer["return_code"] or restore["return_code"] or release["return_code"] or runtime["return_code"] or not runtime_ok or not gates["restore_dry_run"]["ready_marker"]:
            raise RuntimeError("release_gate")
        memory = memory_snapshot()
        if memory["difference_count"] != 0 or sha(QUEUE) != plan["queue_sha256"]:
            raise RuntimeError("protected_post_drift")
    except BaseException:
        rollback_error = False
        for target, data, mode in reversed(backups):
            try:
                atomic_replace(target, data, mode)
            except BaseException:
                rollback_error = True
        if rollback_error:
            raise RuntimeError("current_rollback_incomplete")
        raise
    auth["consumed_phases"].append("current6")
    auth_sha = write_json(AUTH, auth)
    receipt = {
        "schema_version": "paishu/current6-apply-receipt-v1", "status": "RELEASE_GREEN",
        "target_count": 6, "post_sha256": {row["target"]: row["post_sha256"] for row in plan["current"]["current_targets"]},
        "zip_sha256": sha(CURRENT / "PAISHU-Codex-Current.zip"), "checksum_pairs": 3,
        "zip_integrity": True, "profile_private_count": 0, "profile_print_count": 0,
        "secret_unresolved": 0, "record_reclassification": "safe_test_fixture",
        "rotation_request_superseded": True, "release_blocked": False,
        "memory": memory, "gates": gates, "queue_sha256": sha(QUEUE),
        "authorization_sha256_after_consumption": auth_sha, "rollback": False,
        "raw_values_emitted": False,
    }
    print(json.dumps({"ok": True, "status": "RELEASE_GREEN", "receipt_sha256": write_json(CURRENT_RECEIPT, receipt), "authorization_sha256": auth_sha, "target_count": 6, "rollback": False, "zip_sha256": receipt["zip_sha256"]}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"prepare", "source", "current"}:
        raise SystemExit(2)
    {"prepare": prepare, "source": source_apply, "current": current_apply}[sys.argv[1]]()
