#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent;AUTH=BASE/"A2-AUTHORIZATION.json";ENGINE=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py");ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
def h(b):return hashlib.sha256(b).hexdigest()
def load():
 s=importlib.util.spec_from_file_location("final_p0_engine",ENGINE);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def main():
 a=argparse.ArgumentParser();a.add_argument("--apply",action="store_true");x=a.parse_args();auth=json.loads(AUTH.read_text());
 if AUTH.is_symlink() or stat.S_IMODE(AUTH.stat().st_mode)!=0o600 or auth.get("approved") is not True or auth.get("target_count")!=2:raise SystemExit("auth drift")
 m=load();rs=os.lstat(ROOT);ctx=m.RootContext(str(ROOT),str(ROOT.resolve()),rs.st_dev,rs.st_ino,None);checked=[]
 for row in auth["targets"]:
  p=Path(row["path"]);s=os.lstat(p);data=p.read_bytes()
  if p.is_symlink() or not stat.S_ISREG(s.st_mode) or s.st_ino!=row["inode"] or s.st_size!=row["size"] or h(data)!=row["sha256"] or s.st_nlink!=1 or m._default_open_checker(str(p)).get("status")!="closed":raise SystemExit("target drift")
  rec={"relative":".","device":s.st_dev,"inode":s.st_ino,"mode":s.st_mode,"nlink":s.st_nlink,"size":s.st_size,"mtime_ns":s.st_mtime_ns,"content_sha256":h(data)};checked.append((p,rec))
 if not x.apply:print(json.dumps({"ok":True,"operation":"preflight","targets":2,"mutation_performed":False,"platform_permission_required":True}));return 0
 results=[]
 for p,rec in checked:
  result=m._delete_manifest(str(p),[rec],ctx);results.append(result)
  if result.get("status")!="deleted":break
 status="SUCCEEDED" if len(results)==2 and all(r.get("status")=="deleted" for r in results) else "PARTIAL";out=BASE/"RECEIPT.json";data=json.dumps({"schema_version":"paishu/final-two-ds-store-receipt-v1","status":status,"deleted_count":sum(r.get("status")=="deleted" for r in results),"results":results,"current_mutated":False},sort_keys=True,separators=(",",":")).encode();fd=os.open(out,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 print(json.dumps({"ok":status=="SUCCEEDED","status":status,"deleted":sum(r.get("status")=="deleted" for r in results),"receipt":str(out)}));return 0 if status=="SUCCEEDED" else 1
if __name__=="__main__":raise SystemExit(main())
