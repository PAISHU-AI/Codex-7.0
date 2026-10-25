#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path

ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
AUDIT = ROOT / "00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2/passive-index-v2"
CANDIDATE = AUDIT / "installed-professional-skills-index.md"
PORTABLE = ROOT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md"
LIVE = Path("/Users/hinchamtsang/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md")
QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
BLOCKER = ROOT / "00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2/RUNTIME-PARITY-POST-REMEDIATION-INDEX-BLOCKER.json"
CURRENT_ZIP = ROOT / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
PRE = "d40277d04d6ba6faa7e511e7eb38cac733162fd921d7a279bd4dcd90669da79a"
POST = "0e034e7fa2475c7b273c4d2d6870d1ebd2dfc2fa781901e39c295dac081c1279"
QUEUE_SHA = "c6c69f1f5ac2431ef1adb3cd6744588b7572debea69accf43202bd2bf82a5052"
BLOCKER_SHA = "404ec046d8d27092f07302f4d9c8c6cae5174d1152c5c3918cedfcb72c9b57b3"
ZIP_SHA = "211793877ca6ef6d3656d1c5defa73271dbeeef43b87d701b059468fa7948575"

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def canonical(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()

def regular(path: Path, mode: int) -> None:
    st = path.lstat()
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode) or stat.S_IMODE(st.st_mode) != mode:
        raise SystemExit(f"invalid_file:{path.name}")

def validate_candidate() -> None:
    regular(CANDIDATE, 0o644)
    if sha(CANDIDATE) != POST:
        raise SystemExit("candidate_hash_drift")
    text = CANDIDATE.read_text(encoding="utf-8")
    row = "| `print-image-reconstruction` | `print-image-reconstruction` |"
    if text.count(row) != 1 or "| Version | 2.26 |" not in text:
        raise SystemExit("candidate_semantic_drift")
    if text.count("| Active route | `PAISHU Source Route` |") != 1:
        raise SystemExit("route_drift")

def validate_common() -> None:
    validate_candidate()
    if sha(QUEUE) != QUEUE_SHA or sha(BLOCKER) != BLOCKER_SHA or sha(CURRENT_ZIP) != ZIP_SHA:
        raise SystemExit("protected_binding_drift")
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if queue.get("revision") != 140 or queue.get("current_stage") != "VERIFY" or queue.get("state") != "RUNNING":
        raise SystemExit("queue_state_drift")

def plan(target: Path, action: str) -> dict:
    return {
        "schema_version": "paishu/passive-index-assignment-plan-v1",
        "action": action,
        "target": str(target),
        "pre_sha256": PRE,
        "post_sha256": POST,
        "mode": "0644",
        "candidate": str(CANDIDATE),
        "candidate_sha256": POST,
        "queue_sha256": QUEUE_SHA,
        "blocker_sha256": BLOCKER_SHA,
        "current_zip_sha256": ZIP_SHA,
        "logical_change": "one passive Content / Creative compatibility row plus version/change-log/meta",
        "active_route": "PAISHU Source Route",
        "rollback": "restore exact preimage on postgate failure",
    }

def prepare(target: Path, action: str) -> None:
    validate_common()
    regular(target, 0o644)
    if sha(target) != PRE:
        raise SystemExit("target_prehash_drift")
    value = plan(target, action)
    value["target_digest"] = hashlib.sha256(canonical({k: value[k] for k in ("target", "pre_sha256", "post_sha256", "mode")})).hexdigest()
    value["apply_digest"] = hashlib.sha256(canonical({"action": action, "target_digest": value["target_digest"], "rollback": value["rollback"]})).hexdigest()
    value["closure_digest"] = hashlib.sha256(canonical({"post_sha256": POST, "active_route": value["active_route"], "current_zip_sha256": ZIP_SHA})).hexdigest()
    value["plan_digest"] = hashlib.sha256(canonical(value)).hexdigest()
    proposal = AUDIT / f"{action.upper()}-PASSIVE-INDEX-PROPOSAL.json"
    proposal.write_bytes(canonical(value))
    auth = {
        "schema_version": "paishu/single-use-child-authorization-v1",
        "approved": True,
        "action": action,
        "target": str(target),
        "proposal": str(proposal),
        "proposal_sha256": sha(proposal),
        "plan_digest": value["plan_digest"],
        "expected_pre_sha256": PRE,
        "expected_post_sha256": POST,
        "single_use": True,
    }
    auth_path = AUDIT / f"{action.upper()}-PASSIVE-INDEX-AUTHORIZATION.json"
    auth_path.write_bytes(canonical(auth))
    os.chmod(auth_path, 0o600)
    print(json.dumps({"ok": True, "proposal": str(proposal), "proposal_sha256": sha(proposal), "authorization": str(auth_path), **{k:value[k] for k in ("target_digest","apply_digest","closure_digest","plan_digest")}}, ensure_ascii=False))

def apply(target: Path, action: str) -> None:
    validate_common()
    regular(target, 0o644)
    if sha(target) != PRE:
        raise SystemExit("target_prehash_drift")
    proposal = AUDIT / f"{action.upper()}-PASSIVE-INDEX-PROPOSAL.json"
    auth_path = AUDIT / f"{action.upper()}-PASSIVE-INDEX-AUTHORIZATION.json"
    regular(proposal, 0o644)
    regular(auth_path, 0o600)
    auth = json.loads(auth_path.read_text(encoding="utf-8"))
    if auth.get("approved") is not True or auth.get("proposal_sha256") != sha(proposal) or auth.get("action") != action:
        raise SystemExit("authorization_invalid")
    before = target.read_bytes()
    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(CANDIDATE.read_bytes()); fh.flush(); os.fsync(fh.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
        if sha(target) != POST or stat.S_IMODE(target.stat().st_mode) != 0o644:
            raise RuntimeError("postgate_failed")
    except Exception:
        fd2, restore_name = tempfile.mkstemp(prefix=f".{target.name}.restore.", dir=target.parent)
        with os.fdopen(fd2, "wb") as fh:
            fh.write(before); fh.flush(); os.fsync(fh.fileno())
        os.chmod(restore_name, 0o644); os.replace(restore_name, target)
        raise
    receipt = {"schema_version":"paishu/passive-index-apply-receipt-v1","status":"APPLIED","action":action,"target":str(target),"pre_sha256":PRE,"post_sha256":POST,"mode":"0644","rollback":False,"proposal_sha256":sha(proposal),"authorization_sha256":sha(auth_path),"queue_sha256":QUEUE_SHA,"current_zip_sha256":ZIP_SHA}
    receipt_path = AUDIT / f"{action.upper()}-PASSIVE-INDEX-RECEIPT.json"
    receipt_path.write_bytes(canonical(receipt))
    print(json.dumps({"ok":True,"receipt":str(receipt_path),"receipt_sha256":sha(receipt_path),"post_sha256":sha(target)},ensure_ascii=False))

def main() -> None:
    parser=argparse.ArgumentParser(); parser.add_argument("command",choices=["prepare","apply"]); parser.add_argument("target",choices=["portable","live"]); args=parser.parse_args()
    target = PORTABLE if args.target == "portable" else LIVE
    action = args.target
    (prepare if args.command == "prepare" else apply)(target, action)

if __name__ == "__main__":
    main()
