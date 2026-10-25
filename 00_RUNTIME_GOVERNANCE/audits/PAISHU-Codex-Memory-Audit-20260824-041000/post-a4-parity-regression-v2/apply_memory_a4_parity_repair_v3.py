#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000/post-a4-parity-regression-v2"
INVENTORY = ROOT / "POST-A4-MEMORY-INVENTORY.json"
RECONCILIATION = ROOT / "POST-A4-MEMORY-RECONCILIATION.json"
HOST = ROOT / "POST-A4-HOST-CLASSIFICATION.json"
PROPOSAL = ROOT / "MEMORY-A4-PARITY-REPAIR-V3-PROPOSAL.json"
AUTH = ROOT / "MEMORY-A4-PARITY-REPAIR-V3-AUTHORIZATION.json"
RECEIPT = ROOT / "MEMORY-A4-PARITY-REPAIR-V3-RECEIPT.json"
A3_RECEIPT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000/preservation-review-v3/MEMORY-A3-PORTABLE-RECEIPT.json"
A4_RECEIPT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000/preservation-review-v3/MEMORY-A4-LIVE-RECEIPT.json"
BLOCKER = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2/POST-INDEX-RUNTIME-MEMORY-DRIFT-BLOCKER.json"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
CURRENT_ZIP = PROJECT / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
EXPECTED = {
    "blocker": "9e83ae7029dc54ee8f130b9e7cb7470250e53cd6e88debe25cba201e70abd012",
    "inventory": "e6aad8af79e10c8c0e097635ed85e953beef250e5352b60ebb8cf2ccbf90bb27",
    "reconciliation": "300a51cf136da804fc917a4fd7343664d3e2f5bd2473f25df75f516e65a25877",
    "host": "fd28fd7cdff583324fed5d1dd3770b59bf538a69e550a68be77995ad285a66d0",
    "a3": "ec7408313940a0cd69562f1d829909bc8447a6bab7a3beb670975bb3aed6169d",
    "a4": "ffd101754f708f8da8b4bcc9da749ce5a1bd302563488bfce6dd132cf67b5963",
    "queue": "c6c69f1f5ac2431ef1adb3cd6744588b7572debea69accf43202bd2bf82a5052",
    "current_zip": "211793877ca6ef6d3656d1c5defa73271dbeeef43b87d701b059468fa7948575",
    "portable_digest": "sha256:55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09",
    "new_source": "230ca9509ef86d757a89834832044c103ee6945ae1d9ac998dfc891ea6edcfbb",
}

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def canonical(value: Any) -> bytes:
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()

def regular(path: Path, mode: int | None=None) -> None:
    st=path.lstat()
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode): raise SystemExit("file_identity_drift:"+path.name)
    if mode is not None and stat.S_IMODE(st.st_mode)!=mode: raise SystemExit("file_mode_drift:"+path.name)

def bind() -> dict[str, Any]:
    for path,key in ((BLOCKER,"blocker"),(INVENTORY,"inventory"),(RECONCILIATION,"reconciliation"),(HOST,"host"),(A3_RECEIPT,"a3"),(A4_RECEIPT,"a4"),(QUEUE,"queue"),(CURRENT_ZIP,"current_zip")):
        regular(path)
        if sha(path)!=EXPECTED[key]: raise SystemExit("binding_drift:"+key)
    q=json.loads(QUEUE.read_text())
    if q.get("revision")!=140 or q.get("current_stage")!="VERIFY" or q.get("state")!="RUNNING" or q.get("lease") is not None: raise SystemExit("queue_state_drift")
    reconciliation=json.loads(RECONCILIATION.read_text())
    if reconciliation.get("difference_count")!=64: raise SystemExit("difference_scope_drift")
    return reconciliation

def rows_from_current(reconciliation: dict[str,Any]) -> list[dict[str,Any]]:
    rows=[]
    for item in reconciliation["differences"]:
        rel=item["path"]
        source=PORTABLE/rel; target=LIVE/rel
        regular(source)
        p=item["portable"]
        if p is None or sha(source)!=p["sha256"] or f"{stat.S_IMODE(source.stat().st_mode):04o}"!=p["mode"]: raise SystemExit("portable_source_drift")
        cls=item["classification"]
        if cls in {"a4_target_missing","preexisting_unbound_live_missing_host_side_effect"}:
            if target.exists() or target.is_symlink(): raise SystemExit("create_target_drift")
            operation="create"
            pre_sha=None; pre_mode=None
        elif cls=="a4_target_byte_drift":
            regular(target)
            l=item["live"]
            if l is None or sha(target)!=l["sha256"] or f"{stat.S_IMODE(target.stat().st_mode):04o}"!=l["mode"]: raise SystemExit("replacement_prehash_drift")
            operation="replace"
            pre_sha=l["sha256"];pre_mode=l["mode"]
        else: raise SystemExit("unexpected_classification")
        rows.append({"relative_path":rel,"source":str(source),"target":str(target),"operation":operation,"pre_sha256":pre_sha,"pre_mode":pre_mode,"post_sha256":p["sha256"],"post_mode":p["mode"],"a4_receipt_sha256":EXPECTED["a4"] if item["a4_target"] else None})
    rows.sort(key=lambda x:x["relative_path"])
    if len(rows)!=64 or sum(x["operation"]=="create" for x in rows)!=57 or sum(x["operation"]=="replace" for x in rows)!=7: raise SystemExit("operation_count_drift")
    new=[x for x in rows if x["a4_receipt_sha256"] is None]
    if len(new)!=1 or new[0]["post_sha256"]!=EXPECTED["new_source"] or new[0]["post_mode"]!="0644": raise SystemExit("new_target_binding_drift")
    return rows

def atomic_write(path:Path,payload:bytes,mode:int) -> None:
    fd,name=tempfile.mkstemp(prefix=f".{path.name}.",dir=path.parent)
    try:
        os.fchmod(fd,mode)
        with os.fdopen(fd,"wb") as f: f.write(payload);f.flush();os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        try: os.unlink(name)
        except FileNotFoundError: pass

def prepare() -> None:
    reconciliation=bind(); rows=rows_from_current(reconciliation)
    proposal={"schema_version":"paishu-rule-governor/memory-a4-parity-repair-v3","status":"waiting_native_home_permission","action_class":"A2","portable_write":False,"live_write":True,"queue_sha256":EXPECTED["queue"],"current_zip_sha256":EXPECTED["current_zip"],"inventory_sha256":EXPECTED["inventory"],"reconciliation_sha256":EXPECTED["reconciliation"],"host_classification_sha256":EXPECTED["host"],"a3_receipt_sha256":EXPECTED["a3"],"a4_receipt_sha256":EXPECTED["a4"],"portable_digest":EXPECTED["portable_digest"],"target_count":64,"create_count":57,"replace_count":7,"matching_a4_targets_excluded":4,"targets":rows,"rollback":"restore seven exact preimages and remove fifty-seven transaction-created files; do not delete parents"}
    proposal["target_digest"]=hashlib.sha256(canonical(rows)).hexdigest()
    proposal["apply_digest"]=hashlib.sha256(canonical({"target_digest":proposal["target_digest"],"create":57,"replace":7,"rollback":proposal["rollback"]})).hexdigest()
    proposal["closure_digest"]=hashlib.sha256(canonical({"portable_digest":EXPECTED["portable_digest"],"difference_count":0,"current_zip_sha256":EXPECTED["current_zip"]})).hexdigest()
    proposal["plan_digest"]=hashlib.sha256(canonical(proposal)).hexdigest()
    atomic_write(PROPOSAL,canonical(proposal),0o600)
    auth={"schema_version":"paishu/single-use-a2-authorization-v1","decision":"approved","single_use":True,"proposal":str(PROPOSAL),"proposal_sha256":sha(PROPOSAL),"entry_sha256":sha(Path(__file__).resolve()),"queue_sha256":EXPECTED["queue"],"target_digest":proposal["target_digest"],"apply_digest":proposal["apply_digest"],"closure_digest":proposal["closure_digest"],"plan_digest":proposal["plan_digest"],"target_realpaths":[x["target"] for x in rows]}
    atomic_write(AUTH,canonical(auth),0o600)
    print(json.dumps({"ok":True,"proposal_sha256":sha(PROPOSAL),"authorization_sha256":sha(AUTH),**{k:proposal[k] for k in ["target_digest","apply_digest","closure_digest","plan_digest","target_count","create_count","replace_count"]}},sort_keys=True))

def apply() -> None:
    reconciliation=bind(); current_rows=rows_from_current(reconciliation)
    regular(PROPOSAL,0o600);regular(AUTH,0o600)
    proposal=json.loads(PROPOSAL.read_text());auth=json.loads(AUTH.read_text())
    if auth.get("decision")!="approved" or auth.get("proposal_sha256")!=sha(PROPOSAL) or auth.get("entry_sha256")!=sha(Path(__file__).resolve()) or proposal.get("targets")!=current_rows: raise SystemExit("authorization_or_plan_drift")
    created=[];replaced=[];preimages={}
    try:
        for row in current_rows:
            target=Path(row["target"]);source=Path(row["source"]);mode=int(row["post_mode"],8)
            if row["operation"]=="replace": preimages[str(target)]=(target.read_bytes(),stat.S_IMODE(target.stat().st_mode));replaced.append(target)
            else: created.append(target)
            fd,name=tempfile.mkstemp(prefix=f".{target.name}.",dir=target.parent)
            try:
                os.fchmod(fd,mode)
                with os.fdopen(fd,"wb") as out,source.open("rb") as incoming:
                    for block in iter(lambda:incoming.read(1024*1024),b""):out.write(block)
                    out.flush();os.fsync(out.fileno())
                if row["operation"]=="create": os.link(name,target,follow_symlinks=False);os.unlink(name)
                else: os.replace(name,target)
            finally:
                try: os.unlink(name)
                except FileNotFoundError: pass
        for row in current_rows:
            target=Path(row["target"]);regular(target)
            if sha(target)!=row["post_sha256"] or f"{stat.S_IMODE(target.stat().st_mode):04o}"!=row["post_mode"]: raise RuntimeError("poststate_drift")
        import importlib.util
        spec=importlib.util.spec_from_file_location("memory_repair_queue",ENGINE);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        q=json.loads(QUEUE.read_text());snapshot=module.current_fresh_memory_snapshot(q)
        if snapshot["portable_digest"]!=EXPECTED["portable_digest"] or snapshot["live_digest"]!=EXPECTED["portable_digest"] or snapshot["difference_count"]!=0: raise RuntimeError("final_parity_failed")
    except BaseException:
        for target in reversed(created):
            try: target.unlink()
            except FileNotFoundError: pass
        for target in reversed(replaced):
            payload,mode=preimages[str(target)];atomic_write(target,payload,mode)
        raise
    receipt={"schema_version":"paishu-rule-governor/memory-a4-parity-repair-receipt-v3","status":"APPLIED","proposal_sha256":sha(PROPOSAL),"authorization_sha256":sha(AUTH),"target_digest":proposal["target_digest"],"target_count":64,"create_count":57,"replace_count":7,"matching_a4_targets_untouched":4,"portable_digest":EXPECTED["portable_digest"],"live_digest":EXPECTED["portable_digest"],"difference_count":0,"rollback":False,"parent_delete":False,"queue_sha256":EXPECTED["queue"],"current_zip_sha256":EXPECTED["current_zip"]}
    atomic_write(RECEIPT,canonical(receipt),0o600)
    print(json.dumps({"ok":True,"receipt_sha256":sha(RECEIPT),**receipt},sort_keys=True))

def main() -> None:
    parser=argparse.ArgumentParser();parser.add_argument("command",choices=["prepare","apply"]);args=parser.parse_args();(prepare if args.command=="prepare" else apply)()

if __name__=="__main__":raise SystemExit(main())
