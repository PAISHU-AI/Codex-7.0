#!/usr/bin/env python3
import argparse,hashlib,json,os,stat
from pathlib import Path
EX={".git","__pycache__"}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(path,expected,root):
 s=os.lstat(path)
 if not path.is_absolute() or not root.is_absolute() or path.is_symlink() or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or sha(path)!=expected:return False,"manifest_binding"
 d=json.loads(path.read_text());bound={x["path"]:x for x in d["entries"]};actual={}
 for p in root.rglob("*"):
  rel=p.relative_to(root).as_posix()
  if any(x in EX for x in Path(rel).parts):continue
  if p.is_symlink():return False,"symlink"
  st=os.lstat(p);kind="directory" if stat.S_ISDIR(st.st_mode) else "file" if stat.S_ISREG(st.st_mode) else "other";actual[rel]={"type":kind,"mode":stat.S_IMODE(st.st_mode),"sha256":sha(p) if kind=="file" else None}
 if set(actual)!=set(bound):return False,"unbound_target_only"
 for k,v in actual.items():
  if any(v[x]!=bound[k][x] for x in ("type","mode","sha256")):return False,"entry_drift"
 return True,"accepted"
def main():
 p=argparse.ArgumentParser();p.add_argument("--skills-manifest",type=Path,required=True);p.add_argument("--skills-sha256",required=True);p.add_argument("--skills-root",type=Path,required=True);p.add_argument("--memory-manifest",type=Path,required=True);p.add_argument("--memory-sha256",required=True);p.add_argument("--memory-root",type=Path,required=True);p.add_argument("--conflicts",type=int,required=True);a=p.parse_args();s,se=validate(a.skills_manifest,a.skills_sha256,a.skills_root);m,me=validate(a.memory_manifest,a.memory_sha256,a.memory_root);ready=bool(s and m and a.conflicts==0);print(json.dumps({"skills":se,"memories":me,"conflicts":a.conflicts,"restore_dry_run_ready":int(ready),"agent_preservation_gate":"unchanged","active_prompt_gate":"unchanged","rsync_delete":False},sort_keys=True));raise SystemExit(0 if ready else 1)
if __name__=="__main__":main()
