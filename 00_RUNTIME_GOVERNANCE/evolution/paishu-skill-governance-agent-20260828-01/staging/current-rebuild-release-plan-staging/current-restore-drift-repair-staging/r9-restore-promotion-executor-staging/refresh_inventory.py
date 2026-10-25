#!/usr/bin/env python3
import hashlib,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;SOURCE=R.parents[2]/"restored-candidate/PAISHU-Codex-Current/portable-runtime/.codex/memories";LIVE=Path("/Users/hinchamtsang/.codex/memories");EX={".git","__pycache__"}
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def inv(root):
 rows=[]
 for p in sorted(root.rglob("*")):
  rel=p.relative_to(root).as_posix()
  if any(x in EX for x in Path(rel).parts):continue
  s=os.lstat(p);kind="symlink" if stat.S_ISLNK(s.st_mode) else "directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "other"
  rows.append({"path":rel,"type":kind,"mode":stat.S_IMODE(s.st_mode),"size":s.st_size if kind=="file" else 0,"sha256":sha(p) if kind=="file" else None})
 return rows
def digest(rows):return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
src=inv(SOURCE);live=inv(LIVE);sp={x["path"] for x in src};only=[x for x in live if x["path"] not in sp];out={"count":len(only),"source_inventory_digest":digest(src),"target_only_digest":digest(only),"entries":only};n=len(list(R.glob("SNAPSHOT-*.json")))+1;(R/f"SNAPSHOT-{n}.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print(json.dumps({"snapshot":n,"count":out["count"],"digest":out["target_only_digest"]},sort_keys=True))
