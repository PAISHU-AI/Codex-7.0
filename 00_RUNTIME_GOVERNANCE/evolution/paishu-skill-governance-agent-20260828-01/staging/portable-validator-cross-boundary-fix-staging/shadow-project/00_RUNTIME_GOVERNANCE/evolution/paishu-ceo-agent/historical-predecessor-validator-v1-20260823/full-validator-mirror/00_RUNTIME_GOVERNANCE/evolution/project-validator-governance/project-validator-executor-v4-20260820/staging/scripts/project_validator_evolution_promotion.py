#!/usr/bin/env python3
"""Staged exact project-validator repair executor; no implicit authority."""
from __future__ import annotations
import argparse, hashlib, json, os, tempfile
from pathlib import Path
ALLOWED={"scripts/validate_paishu_ceo_agent.py","tests/test_validate_paishu_ceo_agent_preservation.py"}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def atomic(path,data,mode):
 fd,name=tempfile.mkstemp(prefix='.project-validator-',dir=path.parent)
 try:
  os.fchmod(fd,mode)
  with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
  os.replace(name,path);d=os.open(path.parent,os.O_RDONLY);os.fsync(d);os.close(d)
 finally:
  if os.path.exists(name):os.unlink(name)
def main():
 p=argparse.ArgumentParser();p.add_argument('--plan',type=Path,required=True);p.add_argument('--apply',action='store_true');a=p.parse_args();v=json.loads(a.plan.read_text())
 if v.get('approved') is not True or v.get('mutation_authority') is not True: raise SystemExit('exact approval required')
 rows=v.get('targets');root=Path(v.get('project_root','')).resolve()
 if not root.is_dir() or not isinstance(rows,list) or len(rows)!=2: raise SystemExit('invalid plan')
 originals=[]
 for row in rows:
  rel=row.get('path');src=Path(row.get('staged_source',''))
  if rel not in ALLOWED or not src.is_file():raise SystemExit('target escape')
  dst=root/rel
  if not dst.is_file() or sha(dst)!=row.get('pre_sha256') or sha(src)!=row.get('post_sha256'):raise SystemExit('prehash drift')
  originals.append((dst,dst.read_bytes(),dst.stat().st_mode & 0o777,src.read_bytes()))
 if not a.apply: print(json.dumps({'ok':True,'mutation_performed':False}));return
 done=[]
 try:
  for dst,old,mode,new in originals:atomic(dst,new,mode);done.append((dst,old,mode))
 except BaseException:
  for dst,old,mode in reversed(done):atomic(dst,old,mode)
  raise
 receipt={'schema_version':'paishu/project-validator-evolution-receipt-v1','approved':True,'mutation_performed':True,'targets':[x[0].as_posix() for x in originals],'compensated':False}
 print(json.dumps(receipt))
if __name__=='__main__':main()
