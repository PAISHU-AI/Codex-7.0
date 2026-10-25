#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,stat,tempfile
from pathlib import Path
P=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-cleaner-agent/tests");L=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/tests")
ROWS=[("test_agent_definition.py","6807a6c0686f753a0ddaa0a248479310edf5fec22758cfd34db426e897b7c571","46e6df221a0f328933d38f494f534e26e157914ebdbaec583bc4f9cd8b83448f"),("test_cleanup_engine.py","bda540aa5cbf38c23ff407d8f52f822975563c491ecc032c62aa82580a0936f7","f3aa722fe06c5d995cbe4091df395b18b7cb9b1c167d81c12c325e9869484015")]
def h(b):return hashlib.sha256(b).hexdigest()
def atomic(p,b):
 fd,n=tempfile.mkstemp(prefix=".cleaner-tests-sync-",dir=p.parent);t=Path(n);os.fchmod(fd,0o644)
 with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.replace(t,p)
def main():
 checked=[]
 for rel,post,pre in ROWS:
  s=P/rel;t=L/rel
  if s.is_symlink() or t.is_symlink() or h(s.read_bytes())!=post or h(t.read_bytes())!=pre:raise SystemExit("binding drift")
  checked.append((t,s.read_bytes(),t.read_bytes()))
 done=[]
 try:
  for t,new,old in checked:atomic(t,new);done.append((t,old))
 except BaseException:
  for t,old in reversed(done):atomic(t,old)
  raise
 out=Path(__file__).resolve().parent/"RECEIPT.json";data=json.dumps({"schema_version":"paishu/cleaner-test-contract-live-sync-receipt-v1","target_count":2,"mutation_performed":True,"cleanup_performed":False,"posts":[{"path":r,"sha256":p} for r,p,_ in ROWS]},sort_keys=True,separators=(",",":")).encode();fd=os.open(out,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 print(json.dumps({"ok":True,"target_count":2,"receipt":str(out)}));return 0
if __name__=="__main__":raise SystemExit(main())
