#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,stat,tempfile
from pathlib import Path
ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");C=ROOT/"00_RUNTIME_GOVERNANCE/evolution/paishu-cleaner-agent/python-cache-directory-governance-v1-20260821/staging/paishu-cleaner-agent";P=ROOT/"portable-runtime/.codex/agents/paishu-cleaner-agent";AUTH=ROOT/"00_RUNTIME_GOVERNANCE/evolution/paishu-cleaner-agent/python-cache-directory-governance-v1-20260821/A2-AUTHORIZATION.json"
ROWS=[("scripts/python_cache_directory.py","3c29fb5004747011ea83a98e42572e01b951e50034de4faf4700c21fa6e4ae27"),("contracts/python-cache-directory-governance.md","a2c73314e03bac2fadbc3bd8dcd17f9abc0f94cbf7e81d3518237e7b4756937b"),("tests/test_python_cache_directory.py","0f0b47b0b80c104d77f784972b51949ffc8c094f1ecf088ec6acd07a32a04a29")]
def h(b):return hashlib.sha256(b).hexdigest()
def main():
 a=json.loads(AUTH.read_text());
 if AUTH.is_symlink() or stat.S_IMODE(AUTH.stat().st_mode)!=0o600 or a.get("approved") is not True or a.get("candidate_id")!="python-cache-directory-governance-v1-20260821":raise SystemExit("authorization drift")
 checked=[]
 for rel,post in ROWS:
  s=C/rel;t=P/rel
  if t.exists() or t.is_symlink() or s.is_symlink() or not s.is_file() or h(s.read_bytes())!=post:raise SystemExit("target/source drift")
  checked.append((s,t,post,stat.S_IMODE(s.stat().st_mode)))
 done=[]
 try:
  for s,t,post,mode in checked:
   fd,n=tempfile.mkstemp(prefix=".paishu-cache-promote-",dir=t.parent);tmp=Path(n);os.fchmod(fd,mode)
   with os.fdopen(fd,"wb") as f:f.write(s.read_bytes());f.flush();os.fsync(f.fileno())
   os.link(tmp,t);tmp.unlink()
   if h(t.read_bytes())!=post:raise RuntimeError("post drift")
   done.append(t)
 except BaseException:
  for t in reversed(done):t.unlink(missing_ok=True)
  raise
 receipt={"schema_version":"paishu/python-cache-directory-portable-promotion-receipt-v1","candidate_id":a["candidate_id"],"target_count":3,"mutation_performed":True,"live_mutated":False,"cleanup_performed":False,"current_mutated":False,"posts":[{"path":rel,"sha256":post} for rel,post in ROWS]};out=AUTH.parent/"A3-RECEIPT.json";data=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode();fd=os.open(out,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 print(json.dumps({"ok":True,"target_count":3,"receipt":str(out)}));return 0
if __name__=="__main__":raise SystemExit(main())
