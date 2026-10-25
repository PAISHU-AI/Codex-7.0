#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,tempfile
from pathlib import Path
S=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-cleaner-agent/tests/test_cleanup_engine.py");T=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/tests/test_cleanup_engine.py");PRE="bda540aa5cbf38c23ff407d8f52f822975563c491ecc032c62aa82580a0936f7";POST="617d45ef1341acb94dc046b4227a60280002ff680fa5bfe43dcbc08f7eea3b0e"
def h(b):return hashlib.sha256(b).hexdigest()
def main():
 if h(S.read_bytes())!=POST or h(T.read_bytes())!=PRE:raise SystemExit("binding drift")
 old=T.read_bytes();new=S.read_bytes();fd,n=tempfile.mkstemp(prefix=".cleaner-final-test-",dir=T.parent);tmp=Path(n);os.fchmod(fd,0o644)
 with os.fdopen(fd,"wb") as f:f.write(new);f.flush();os.fsync(f.fileno())
 os.replace(tmp,T)
 print(json.dumps({"ok":True,"post_sha256":POST,"mutation_performed":True}));return 0
if __name__=="__main__":raise SystemExit(main())
