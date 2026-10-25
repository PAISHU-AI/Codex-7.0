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
STAGE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/partial-successor-verify-transition-repair-staging-20260824-020000"
PROPOSAL = STAGE / "VERIFY-TRANSITION-PACKET-PORTABLE2-V2-PROPOSAL.json"
AUTH = STAGE / "VERIFY-TRANSITION-PACKET-PORTABLE2-V2-AUTHORIZATION.json"
PORTABLE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
PREDECESSOR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json"
EXPECTED_PROPOSAL = "e50168be8c9e8073df53274ab8ffebf4267f86cb52ee350611ede9b2d25155f0"
EXPECTED_QUEUE = "e0ee4af3e48e6a5909ff1bf23f80a88e418d3dbd31125d03543a61bbb4369428"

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
        "queue": sha(QUEUE),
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
    if sha(QUEUE) != EXPECTED_QUEUE or strict(QUEUE).get("revision") != 21:
        raise ApplyError("successor Queue drift")
    rows = proposal["target_bindings"]
    if auth.get("queue_sha256") != EXPECTED_QUEUE or auth.get("target_count") != 2:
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
      "tests.test_validate_ceo_run.ValidateCeoRunTests.test_accepts_partial_closeout_successor_with_strict_raw_binding",
      "tests.test_validate_ceo_run.ValidateCeoRunTests.test_accepts_partial_closeout_successor_verify_and_closeout_history",
      "tests.test_validate_ceo_run.ValidateCeoRunTests.test_rejects_partial_closeout_successor_forgery_matrix",
    ]
    results={
      "focused":run(["python3","-m","unittest",*focused],PORTABLE,3),
      "exact14":run(["python3","-m","unittest","tests.test_queue_engine_exact14"],PORTABLE,18),
      "legacy":run(["python3","-m","unittest","tests.test_historical_predecessor_validator"],PORTABLE,10),
      "full":run(["python3","-m","unittest","discover","-s","tests","-p","test_*.py"],PORTABLE,804),
    }
    validator=subprocess.run(["python3","scripts/validate_paishu_ceo_agent.py","--portable-only"],cwd=PROJECT,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"},capture_output=True,text=True)
    if validator.returncode!=0: raise ApplyError("Portable-only validator failed")
    summary=json.loads(validator.stdout)
    if not (summary.get("ok") is True and summary.get("unit_test_count")==804 and summary.get("executed_eval_pass_count")==35 and summary.get("governance_master_eval_pass_count")==8 and summary.get("warnings")==[] and summary.get("errors")==[]):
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
