#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,os,stat,tempfile
from pathlib import Path
P=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-cleaner-agent");L=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent");A=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/cleaner-python-cache-live-sync-20260821/A2-AUTHORIZATION.json")
ROWS=[("scripts/python_cache_directory.py","3c29fb5004747011ea83a98e42572e01b951e50034de4faf4700c21fa6e4ae27"),("contracts/python-cache-directory-governance.md","a2c73314e03bac2fadbc3bd8dcd17f9abc0f94cbf7e81d3518237e7b4756937b"),("tests/test_python_cache_directory.py","0f0b47b0b80c104d77f784972b51949ffc8c094f1ecf088ec6acd07a32a04a29")]
def h(b):return hashlib.sha256(b).hexdigest()
def main():
 parser=argparse.ArgumentParser();parser.add_argument("--apply",action="store_true");args=parser.parse_args()
 a=json.loads(A.read_text())
 if A.is_symlink() or stat.S_IMODE(A.stat().st_mode)!=0o600 or a.get("approved") is not True or a.get("target_count")!=3:raise SystemExit("authorization drift")
 checked=[]
 for rel,post in ROWS:
  s=P/rel;t=L/rel
  if s.is_symlink() or not s.is_file() or h(s.read_bytes())!=post or t.exists() or t.is_symlink():raise SystemExit("source/target drift")
  checked.append((s,t,post,stat.S_IMODE(s.stat().st_mode)))
 if not args.apply:
  print(json.dumps({"ok":True,"operation":"preflight","target_count":3,"mutation_performed":False,"platform_permission_required":True}));return 0
 done=[]
 try:
  for s,t,post,mode in checked:
   fd,n=tempfile.mkstemp(prefix=".paishu-cache-live-",dir=t.parent);tmp=Path(n);os.fchmod(fd,mode)
   with os.fdopen(fd,"wb") as f:f.write(s.read_bytes());f.flush();os.fsync(f.fileno())
   os.link(tmp,t);tmp.unlink()
   if h(t.read_bytes())!=post:raise RuntimeError("post drift")
   done.append(t)
 except BaseException:
  for t in reversed(done):t.unlink(missing_ok=True)
  raise
 receipt={"schema_version":"paishu/python-cache-directory-live-sync-receipt-v1","target_count":3,"mutation_performed":True,"cleanup_performed":False,"current_mutated":False,"posts":[{"path":r,"sha256":s} for r,s in ROWS]};out=A.parent/"A2-RECEIPT.json";data=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode();fd=os.open(out,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 print(json.dumps({"ok":True,"target_count":3,"receipt":str(out)}));return 0
if __name__=="__main__":raise SystemExit(main())
