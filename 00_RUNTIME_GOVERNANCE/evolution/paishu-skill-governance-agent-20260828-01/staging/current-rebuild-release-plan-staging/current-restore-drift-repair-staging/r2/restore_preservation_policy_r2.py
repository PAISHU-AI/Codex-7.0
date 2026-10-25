#!/usr/bin/env python3
import hashlib,os,stat
from pathlib import Path
EXCLUDED={".git","__pycache__"}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(root,manifest):
 bound={row["path"]:row for row in manifest["entries"]};actual={}
 for p in root.rglob("*"):
  rel=p.relative_to(root).as_posix()
  if any(x in EXCLUDED for x in Path(rel).parts):continue
  if p.is_symlink():return False,"symlink"
  s=os.lstat(p);kind="directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "other";actual[rel]=(kind,stat.S_IMODE(s.st_mode),sha(p) if kind=="file" else None)
 if set(actual)!=set(bound):return False,"unbound_target_only"
 for rel,(kind,mode,digest) in actual.items():
  row=bound[rel]
  if (kind,mode,digest)!=(row["type"],row["mode"],row["sha256"]):return False,"drift"
 return True,"preserved"
def ready(target_only_ok,conflicts,agent_gate=True,prompt_gate=True):return bool(target_only_ok and not conflicts and agent_gate and prompt_gate)
