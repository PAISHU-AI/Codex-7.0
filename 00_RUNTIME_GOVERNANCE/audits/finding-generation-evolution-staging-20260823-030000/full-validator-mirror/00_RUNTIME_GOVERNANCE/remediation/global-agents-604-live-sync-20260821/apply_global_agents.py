#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,os,stat,tempfile
from pathlib import Path
PLAN_SHA="65f8c6a63b683c65101adb00c92f0e3f60268f987f035278b18c5dc303487d07"
class ApplyError(RuntimeError):pass
def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def read(p:Path,mode:int|None=None)->bytes:
    if not p.is_absolute() or p.is_symlink() or p.resolve(strict=True)!=p:raise ApplyError("unsafe path")
    i=p.stat(follow_symlinks=False)
    if not stat.S_ISREG(i.st_mode) or (mode is not None and stat.S_IMODE(i.st_mode)!=mode):raise ApplyError("mode drift")
    return p.read_bytes()
def atomic(p:Path,b:bytes,mode:int)->None:
    fd,n=tempfile.mkstemp(prefix=".paishu-global-agents-",dir=p.parent);t=Path(n)
    try:
        os.fchmod(fd,mode)
        with os.fdopen(fd,"wb") as h:h.write(b);h.flush();os.fsync(h.fileno())
        os.replace(t,p);d=os.open(p.parent,os.O_RDONLY)
        try:os.fsync(d)
        finally:os.close(d)
    finally:
        if t.exists():t.unlink()
def main()->int:
    a=argparse.ArgumentParser();a.add_argument("--plan",type=Path,required=True);a.add_argument("--authorization",type=Path,required=True);a.add_argument("--receipt",type=Path,required=True);a.add_argument("--apply",action="store_true");x=a.parse_args()
    try:
        pr=read(x.plan);plan=json.loads(pr);ar=read(x.authorization,0o600);auth=json.loads(ar)
        if sha(pr)!=PLAN_SHA or auth.get("schema_version")!="paishu/global-agents-live-sync-authorization-v1" or auth.get("approved") is not True or auth.get("action_class")!="A2" or auth.get("plan_sha256")!=PLAN_SHA:raise ApplyError("identity drift")
        if any(auth.get(k) is not False for k in ("skills","memory","agents","current","cleanup","provider")):raise ApplyError("scope drift")
        if x.receipt.exists() or x.receipt.is_symlink() or not x.receipt.is_absolute():raise ApplyError("receipt unavailable")
        s=Path(plan["source_realpath"]);t=Path(plan["target_realpath"]);sb=read(s,plan["source_mode"]);tb=read(t,plan["target_pre_mode"])
        if sha(sb)!=plan["source_sha256"] or len(sb)!=plan["source_size"] or sha(tb)!=plan["target_pre_sha256"] or len(tb)!=plan["target_pre_size"]:raise ApplyError("binding drift")
        if not x.apply:print(json.dumps({"ok":True,"operation":"preflight","mutation_performed":False,"platform_permission_required":True}));return 0
        try:
            atomic(t,sb,plan["source_mode"])
            if read(t,plan["source_mode"])!=sb:raise ApplyError("post drift")
        except BaseException:
            atomic(t,tb,plan["target_pre_mode"]);raise
        receipt={"schema_version":"paishu/global-agents-live-sync-receipt-v1","plan_sha256":PLAN_SHA,"authorization_sha256":sha(ar),"post_sha256":sha(sb),"global_agents_mutated":True,"skills_mutated":False,"memory_mutated":False,"agents_mutated":False,"current_mutated":False,"cleanup_mutated":False,"provider_mutated":False,"delete_performed":False};b=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode();fd=os.open(x.receipt,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        with os.fdopen(fd,"wb") as h:h.write(b);h.flush();os.fsync(h.fileno())
        print(json.dumps({"ok":True,"operation":"apply","mutation_performed":True,"receipt":str(x.receipt)}));return 0
    except (ApplyError,OSError,ValueError,KeyError,json.JSONDecodeError) as e:print(json.dumps({"ok":False,"error":type(e).__name__,"mutation_performed":False}));return 1
if __name__=="__main__":raise SystemExit(main())
