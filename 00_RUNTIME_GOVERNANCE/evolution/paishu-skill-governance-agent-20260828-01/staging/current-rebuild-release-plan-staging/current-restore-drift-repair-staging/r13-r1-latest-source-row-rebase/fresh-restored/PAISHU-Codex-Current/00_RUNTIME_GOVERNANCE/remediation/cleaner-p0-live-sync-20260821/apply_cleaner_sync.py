#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,os,stat,tempfile
from pathlib import Path
P=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-cleaner-agent");L=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent");PLAN_SHA="4b7cd9520f1ecb1528c3417d6b1cfe24e8ce8992e5e49fbf50398f4aca3e3fca"
class E(RuntimeError):pass
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,m=None):
 if not p.is_absolute() or p.is_symlink() or p.resolve(strict=True)!=p:raise E("unsafe")
 i=p.stat(follow_symlinks=False)
 if not stat.S_ISREG(i.st_mode) or (m is not None and stat.S_IMODE(i.st_mode)!=m):raise E("mode")
 return p.read_bytes()
def atomic(p,b,m):
 fd,n=tempfile.mkstemp(prefix=".paishu-cleaner-sync-",dir=p.parent);t=Path(n)
 try:
  os.fchmod(fd,m)
  with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
  os.replace(t,p)
 finally:
  if t.exists():t.unlink()
def main():
 a=argparse.ArgumentParser();a.add_argument("--plan",type=Path,required=True);a.add_argument("--authorization",type=Path,required=True);a.add_argument("--receipt",type=Path,required=True);a.add_argument("--apply",action="store_true");x=a.parse_args()
 try:
  pr=read(x.plan);plan=json.loads(pr);ar=read(x.authorization,0o600);auth=json.loads(ar)
  if h(pr)!=PLAN_SHA or auth!={"schema_version":"paishu/cleaner-live-sync-authorization-v1","approved":True,"action_class":"A2","plan_sha256":PLAN_SHA,"cleanup":False,"current":False,"memory":False,"other_agents":False}:raise E("identity")
  if x.receipt.exists() or x.receipt.is_symlink():raise E("receipt")
  rows=[]
  for r in plan["targets"]:
   s=P/r["relative_path"];t=L/r["relative_path"];sb=read(s,r["source_mode"]);tb=read(t,r["target_pre_mode"])
   if h(sb)!=r["source_sha256"] or len(sb)!=r["source_size"] or h(tb)!=r["target_pre_sha256"] or len(tb)!=r["target_pre_size"]:raise E("drift")
   rows.append((r,t,sb,tb))
  if not x.apply:print(json.dumps({"ok":True,"operation":"preflight","target_count":3,"mutation_performed":False,"platform_permission_required":True}));return 0
  done=[]
  try:
   for r,t,sb,tb in rows:atomic(t,sb,r["source_mode"]);done.append((r,t,tb))
  except BaseException:
   for r,t,tb in reversed(done):atomic(t,tb,r["target_pre_mode"])
   raise
  rec={"schema_version":"paishu/cleaner-live-sync-receipt-v1","plan_sha256":PLAN_SHA,"target_count":3,"agent_mutated":True,"cleanup_performed":False,"current_mutated":False,"memory_mutated":False,"posts":[{"relative_path":r["relative_path"],"sha256":r["source_sha256"]} for r,_,_,_ in rows]};b=json.dumps(rec,sort_keys=True,separators=(",",":")).encode();fd=os.open(x.receipt,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
  with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
  print(json.dumps({"ok":True,"operation":"apply","mutation_performed":True,"target_count":3,"receipt":str(x.receipt)}));return 0
 except (E,OSError,ValueError,KeyError,json.JSONDecodeError) as e:print(json.dumps({"ok":False,"error":type(e).__name__,"mutation_performed":False}));return 1
if __name__=="__main__":raise SystemExit(main())
