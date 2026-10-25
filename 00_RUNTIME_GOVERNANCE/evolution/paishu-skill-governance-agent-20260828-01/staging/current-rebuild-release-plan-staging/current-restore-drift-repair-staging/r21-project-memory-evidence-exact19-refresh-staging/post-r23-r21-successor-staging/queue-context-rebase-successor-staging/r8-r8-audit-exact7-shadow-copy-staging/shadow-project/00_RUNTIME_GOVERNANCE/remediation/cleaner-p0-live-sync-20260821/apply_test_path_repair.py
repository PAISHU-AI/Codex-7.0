#!/usr/bin/env python3
from __future__ import annotations
import hashlib,os,stat,tempfile,json
from pathlib import Path
S=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-cleaner-agent/tests/test_cleanup_engine.py");T=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/tests/test_cleanup_engine.py");PRE="5e6c00466351c280141a067b5b2ba4d45c78b25f4152c6c2767e6a6126e682da";POST="f3aa722fe06c5d995cbe4091df395b18b7cb9b1c167d81c12c325e9869484015"
def h(b):return hashlib.sha256(b).hexdigest()
def main():
 if S.is_symlink() or T.is_symlink() or h(S.read_bytes())!=POST or h(T.read_bytes())!=PRE:raise SystemExit("binding drift")
 old=T.read_bytes();new=S.read_bytes();fd,n=tempfile.mkstemp(prefix=".cleaner-test-repair-",dir=T.parent);tmp=Path(n)
 try:
  os.fchmod(fd,0o644)
  with os.fdopen(fd,"wb") as f:f.write(new);f.flush();os.fsync(f.fileno())
  os.replace(tmp,T)
  if h(T.read_bytes())!=POST:raise RuntimeError("post drift")
 except BaseException:
  fd2,n2=tempfile.mkstemp(prefix=".cleaner-test-restore-",dir=T.parent);t2=Path(n2)
  with os.fdopen(fd2,"wb") as f:f.write(old);f.flush();os.fsync(f.fileno())
  os.replace(t2,T);raise
 finally:
  if tmp.exists():tmp.unlink()
 print(json.dumps({"ok":True,"post_sha256":POST,"mutation_performed":True}));return 0
if __name__=="__main__":raise SystemExit(main())
