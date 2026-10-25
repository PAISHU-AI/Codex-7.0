#!/usr/bin/env python3
import hashlib,os,stat
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate_target_only(root,manifest):
 seen=set()
 for row in manifest["entries"]:
  p=root/row["path"]
  if p.is_symlink():return False,"symlink"
  if not p.exists():return False,"missing"
  s=os.lstat(p);kind="directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "other"
  if kind!=row["type"]:return False,"type"
  if kind=="file" and sha(p)!=row["sha256"]:return False,"hash"
  seen.add(row["path"])
 actual={p.relative_to(root).as_posix() for p in root.rglob("*")}
 if actual!=seen:return False,"unbound_target_only"
 return True,"preserved"
def restore_ready(target_only_ok,conflicts,agent_gate=True,prompt_gate=True):return bool(target_only_ok and not conflicts and agent_gate and prompt_gate)
