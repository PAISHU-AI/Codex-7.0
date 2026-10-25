#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, stat, tempfile
from pathlib import Path

PORTABLE=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent")
LIVE=Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
PLAN_SHA="5da60494d8e1fbe54a6a60df18dac9bf4b9cd1829101f1b6848c46d782e3f8ea"

class SyncError(RuntimeError): pass
def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def read(path:Path,mode:int|None=None)->bytes:
    if not path.is_absolute() or path.is_symlink() or path.resolve(strict=True)!=path:raise SyncError("unsafe path")
    info=path.stat(follow_symlinks=False)
    if not stat.S_ISREG(info.st_mode) or (mode is not None and stat.S_IMODE(info.st_mode)!=mode):raise SyncError("mode drift")
    return path.read_bytes()
def atomic(path:Path,data:bytes,mode:int)->None:
    fd,name=tempfile.mkstemp(prefix=".paishu-agent-sync-",dir=path.parent);tmp=Path(name)
    try:
        os.fchmod(fd,mode)
        with os.fdopen(fd,"wb") as h:h.write(data);h.flush();os.fsync(h.fileno())
        os.replace(tmp,path);parent=os.open(path.parent,os.O_RDONLY)
        try:os.fsync(parent)
        finally:os.close(parent)
    finally:
        if tmp.exists():tmp.unlink()
def validate(plan_path:Path,auth_path:Path,receipt:Path):
    pr=read(plan_path);plan=json.loads(pr)
    if sha(pr)!=PLAN_SHA or plan.get("target_count")!=2:raise SyncError("plan drift")
    ar=read(auth_path,0o600);auth=json.loads(ar)
    if auth.get("schema_version")!="paishu/agent-live-sync-authorization-v1" or auth.get("approved") is not True or auth.get("action_class")!="A2" or auth.get("one_time") is not True or auth.get("plan_sha256")!=PLAN_SHA:raise SyncError("authorization drift")
    if any(auth.get(k) is not False for k in ("global_agents","skills","memory","current","cleanup","provider","other_agents")):raise SyncError("scope expansion")
    if receipt.exists() or receipt.is_symlink() or not receipt.is_absolute():raise SyncError("receipt unavailable")
    rows=[]
    for row in plan["targets"]:
        s=PORTABLE/row["relative_path"];t=LIVE/row["relative_path"];sr=read(s,row["source_mode"]);tr=read(t,row["target_pre_mode"])
        if sha(sr)!=row["source_sha256"] or len(sr)!=row["source_size"] or sha(tr)!=row["target_pre_sha256"] or len(tr)!=row["target_pre_size"]:raise SyncError("binding drift")
        rows.append((row,t,sr,tr))
    return plan,ar,rows
def main()->int:
    p=argparse.ArgumentParser();p.add_argument("--plan",type=Path,required=True);p.add_argument("--authorization",type=Path,required=True);p.add_argument("--receipt",type=Path,required=True);p.add_argument("--apply",action="store_true");a=p.parse_args()
    try:
        plan,ar,rows=validate(a.plan,a.authorization,a.receipt)
        if not a.apply:print(json.dumps({"ok":True,"operation":"preflight","target_count":2,"mutation_performed":False,"platform_permission_required":True},sort_keys=True));return 0
        done=[]
        try:
            for row,t,sr,tr in rows:
                atomic(t,sr,row["source_mode"])
                if read(t,row["source_mode"])!=sr:raise SyncError("post drift")
                done.append((row,t,tr))
        except BaseException:
            for row,t,tr in reversed(done):atomic(t,tr,row["target_pre_mode"])
            raise
        receipt={"schema_version":"paishu/agent-live-sync-receipt-v1","agent":plan["agent"],"plan_sha256":PLAN_SHA,"authorization_sha256":sha(ar),"target_count":2,"agent_mutated":True,"global_agents_mutated":False,"skills_mutated":False,"memory_mutated":False,"current_mutated":False,"cleanup_mutated":False,"provider_mutated":False,"delete_performed":False,"posts":[{"relative_path":r["relative_path"],"sha256":r["source_sha256"],"mode":r["source_mode"],"size":r["source_size"]} for r,_,_,_ in rows]};encoded=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode();fd=os.open(a.receipt,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        with os.fdopen(fd,"wb") as h:h.write(encoded);h.flush();os.fsync(h.fileno())
        print(json.dumps({"ok":True,"operation":"apply","target_count":2,"mutation_performed":True,"receipt":str(a.receipt)},sort_keys=True));return 0
    except (SyncError,OSError,ValueError,KeyError,json.JSONDecodeError) as e:print(json.dumps({"ok":False,"error":type(e).__name__,"mutation_performed":False},sort_keys=True));return 1
if __name__=="__main__":raise SystemExit(main())
