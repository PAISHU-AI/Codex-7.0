#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/direct-remediate-rev0-packet-validator-repair-20260824-043000"
PROPOSAL = STAGE / "DIRECT-REMEDIATE-REV0-PACKET-PORTABLE2-PROPOSAL.json"
AUTH = STAGE / "DIRECT-REMEDIATE-REV0-PACKET-PORTABLE2-AUTHORIZATION.json"
PORTABLE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
AUDIT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260824-041500"
POST_AUDIT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260824-041501"
EXPECTED_PROPOSAL = "981135bdceee1b7600de30684711b6a22130693348c3fabaa1c82e817f5d3975"
EXPECTED_PREDECESSOR = "475fe7579119c9df04f71f3b04069f67b88176012bf0f64d606e425bf0e50e84"

class ApplyError(RuntimeError):
    pass

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def strict(path: Path) -> dict:
    def pairs(rows):
        result = {}
        for key, value in rows:
            if key in result:
                raise ApplyError("duplicate JSON key")
            result[key] = value
        return result
    value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)
    if not isinstance(value, dict):
        raise ApplyError("JSON root mismatch")
    return value

def tree(root: Path) -> list[list[str]]:
    rows = []
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        if path.is_symlink():
            rows.append([path.relative_to(root).as_posix(), "symlink", os.readlink(path)])
        elif path.is_file() and "__pycache__" not in path.parts:
            rows.append([path.relative_to(root).as_posix(), f"{stat.S_IMODE(path.stat().st_mode):04o}", sha(path)])
    return rows

def protected() -> dict:
    return {
        "queue_absent": not QUEUE.exists() and not QUEUE.is_symlink(),
        "predecessor": sha(PREDECESSOR),
        "catalog": sha(PORTABLE / "contracts/executable-task-catalog.json"),
        "registry": sha(PORTABLE / "contracts/internal-capability-registry.json"),
        "live": tree(LIVE),
        "current": tree(PROJECT / "输出/资产包工作区/Current"),
        "manifests": tree(PROJECT / "00_RUNTIME_GOVERNANCE/manifests"),
    }

def atomic(path: Path, content: bytes, mode: int) -> None:
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(fd, mode)
        with os.fdopen(fd, "wb") as handle:
            handle.write(content); handle.flush(); os.fsync(handle.fileno())
        os.replace(name, path)
        dfd = os.open(path.parent, os.O_RDONLY)
        try: os.fsync(dfd)
        finally: os.close(dfd)
    finally:
        try: os.unlink(name)
        except FileNotFoundError: pass

def run(argv: list[str], cwd: Path, expected: int | None = None) -> dict:
    result = subprocess.run(argv, cwd=cwd, env={**os.environ, "PYTHONDONTWRITEBYTECODE":"1"}, capture_output=True, text=True)
    if result.returncode != 0:
        raise ApplyError("postgate failed: " + " ".join(argv))
    match = re.search(r"Ran (\d+) tests?", result.stdout + result.stderr)
    count = int(match.group(1)) if match else None
    if expected is not None and count != expected:
        raise ApplyError(f"test count drift: {count} != {expected}")
    return {"count":count,"stdout_sha256":hashlib.sha256(result.stdout.encode()).hexdigest(),"stderr_sha256":hashlib.sha256(result.stderr.encode()).hexdigest()}

def preflight() -> list[dict]:
    proposal = strict(PROPOSAL); auth = strict(AUTH)
    if sha(PROPOSAL) != EXPECTED_PROPOSAL or stat.S_IMODE(AUTH.stat().st_mode) != 0o600:
        raise ApplyError("proposal or authorization drift")
    if (
        auth.get("decision") != "approved"
        or auth.get("proposal_sha256") != EXPECTED_PROPOSAL
        or auth.get("entry_sha256") != sha(Path(__file__).resolve())
    ):
        raise ApplyError("authorization decision drift")
    if sha(PREDECESSOR) != EXPECTED_PREDECESSOR:
        raise ApplyError("predecessor Queue drift")
    if any(path.exists() or path.is_symlink() for path in (QUEUE, AUDIT, POST_AUDIT)):
        raise ApplyError("future Queue or Audit path drift")
    rows = proposal["target_bindings"]
    if auth.get("source_blocker_sha256") != "c4ee83b9a66e14122065b82554b3a5035940dee70f7162657fff4837284aa75f" or auth.get("target_count") != 2:
        raise ApplyError("authorization scope drift")
    for row in rows:
        source=Path(row["source"]); target=Path(row["target"]); mode=int(row["mode"],8)
        if source.is_symlink() or target.is_symlink() or source.resolve()!=source or target.resolve()!=target:
            raise ApplyError("target path drift")
        if sha(source)!=row["post_sha256"] or sha(target)!=row["pre_sha256"]:
            raise ApplyError("target hash drift")
        if stat.S_IMODE(source.stat().st_mode)!=mode or stat.S_IMODE(target.stat().st_mode)!=mode:
            raise ApplyError("target mode drift")
    return rows

def postgates() -> dict:
    focused=[
      "tests.test_validate_ceo_run.ValidateCeoRunTests.test_accepts_strict_direct_remediate_rev0_status_without_lineage",
      "tests.test_validate_ceo_run.ValidateCeoRunTests.test_rejects_direct_remediate_rev0_summary_forgery_matrix",
      "tests.test_validate_ceo_run.ValidateCeoRunTests.test_rejects_direct_remediate_rev0_inherited_raw_task_state",
    ]
    results={
      "focused":run(["python3","-m","unittest",*focused],PORTABLE,3),
      "exact14":run(["python3","-m","unittest","tests.test_queue_engine_exact14"],PORTABLE,18),
      "legacy":run(["python3","-m","unittest","tests.test_historical_predecessor_validator"],PORTABLE,10),
      "full":run(["python3","-m","unittest","discover","-s","tests","-p","test_*.py"],PORTABLE,807),
    }
    validator=subprocess.run(["python3","scripts/validate_paishu_ceo_agent.py","--portable-only"],cwd=PROJECT,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"},capture_output=True,text=True)
    if validator.returncode!=0: raise ApplyError("Portable-only validator failed")
    summary=json.loads(validator.stdout)
    if not (summary.get("ok") is True and summary.get("unit_test_count")==807 and summary.get("executed_eval_pass_count")==35 and summary.get("governance_master_eval_pass_count")==8 and summary.get("warnings")==[] and summary.get("errors")==[]):
        raise ApplyError("Portable-only summary drift")
    results["portable_only"]=summary
    return results

def main() -> int:
    rows=preflight(); before=protected(); preimages={row["target"]:(Path(row["target"]).read_bytes(),int(row["mode"],8)) for row in rows}; changed=[]
    try:
        for row in rows:
            target=Path(row["target"]); atomic(target,Path(row["source"]).read_bytes(),int(row["mode"],8)); changed.append(row)
            if sha(target)!=row["post_sha256"]: raise ApplyError("posthash drift")
        results=postgates()
        if protected()!=before: raise ApplyError("protected state drift")
    except BaseException:
        for row in reversed(changed):
            content,mode=preimages[row["target"]]; atomic(Path(row["target"]),content,mode)
        raise
    print(json.dumps({"ok":True,"status":"PORTABLE_PROMOTED_AWAITING_LIVE","rollback_used":False,"target_count":2,"validation":results},sort_keys=True))
    return 0

if __name__ == "__main__": raise SystemExit(main())
