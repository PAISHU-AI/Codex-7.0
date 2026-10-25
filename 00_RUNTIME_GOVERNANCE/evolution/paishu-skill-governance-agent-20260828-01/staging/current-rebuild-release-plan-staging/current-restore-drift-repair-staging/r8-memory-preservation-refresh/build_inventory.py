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
  s=os.lstat(p)
  if stat.S_ISLNK(s.st_mode):kind="symlink"
  elif stat.S_ISDIR(s.st_mode):kind="directory"
  elif stat.S_ISREG(s.st_mode):kind="file"
  else:kind="other"
  rows.append({"path":rel,"type":kind,"mode":stat.S_IMODE(s.st_mode),"size":s.st_size if kind=="file" else 0,"sha256":sha(p) if kind=="file" else None})
 return rows
def digest(rows):return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
source=inv(SOURCE);live=inv(LIVE);source_paths={x["path"] for x in source};only=[x for x in live if x["path"] not in source_paths];snap={"schema_version":"paishu/memory-inventory-snapshot-v1","source_inventory_digest":digest(source),"live_realpath":str(LIVE.resolve()),"count":len(only),"entries":only,"digest":digest(only)}
index=len(list(R.glob("SNAPSHOT-*.json")))+1;(R/f"SNAPSHOT-{index}.json").write_text(json.dumps(snap,sort_keys=True,indent=2)+"\n");print(json.dumps({"snapshot":index,"count":snap["count"],"digest":snap["digest"],"source_digest":snap["source_inventory_digest"]},sort_keys=True))
