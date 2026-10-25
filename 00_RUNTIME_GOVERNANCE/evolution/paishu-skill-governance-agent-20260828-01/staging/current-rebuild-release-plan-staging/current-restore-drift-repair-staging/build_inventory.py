#!/usr/bin/env python3
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parent;PROJECT=ROOT.parents[5];LIVE=Path("/Users/hinchamtsang/.codex")
def sha(p):
 h=hashlib.sha256();
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def tree(root):
 rows=[]
 for p in sorted(root.rglob("*")):
  s=os.lstat(p);rel=p.relative_to(root).as_posix();kind="symlink" if stat.S_ISLNK(s.st_mode) else "directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "other";rows.append({"path":rel,"type":kind,"sha256":sha(p) if kind=="file" else None,"mode":stat.S_IMODE(s.st_mode)})
 return rows
def digest(rows):return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
h=LIVE/"skills/hatch-pet";hs=os.lstat(h);hrows=tree(h);refs=[]
for base in (PROJECT/"portable-runtime",PROJECT/"00_RUNTIME_GOVERNANCE/manifests",PROJECT/"scripts"):
 for p in base.rglob("*") if base.exists() else []:
  if p.is_file() and not p.is_symlink() and p.stat().st_size<2_000_000:
   try:
    if b"hatch-pet" in p.read_bytes():refs.append(str(p.relative_to(PROJECT)))
   except OSError:pass
audit={"schema_version":"paishu/hatch-pet-host-redelivery-audit-v1","root":str(h),"tree_digest":digest(hrows),"file_count":sum(x["type"]=="file" for x in hrows),"directory_count":sum(x["type"]=="directory" for x in hrows),"symlink_count":sum(x["type"]=="symlink" for x in hrows),"root_birthtime_ns":getattr(hs,"st_birthtime_ns",int(hs.st_birthtime*1e9)),"root_mtime_ns":hs.st_mtime_ns,"references":sorted(refs),"classification":"host_side_effect_observed","mutation_authority":False}
(ROOT/"HATCH-PET-AUDIT.json").write_text(json.dumps(audit,sort_keys=True,indent=2)+"\n")
# Hash-only memory preservation inventory. Never store file bytes.
source=PROJECT/"portable-runtime/.codex/memories";target=LIVE/"memories";src={x.relative_to(source).as_posix() for x in source.rglob("*")};rows=[]
for p in sorted(target.rglob("*")):
 rel=p.relative_to(target).as_posix()
 if rel in src:continue
 s=os.lstat(p);kind="symlink" if stat.S_ISLNK(s.st_mode) else "directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "other";rows.append({"path":rel,"type":kind,"sha256":sha(p) if kind=="file" else None,"mode":stat.S_IMODE(s.st_mode)})
memory={"schema_version":"paishu/restore-memory-preservation-v1","count":len(rows),"entries":rows,"content_copied":False,"mutation_authority":False};(ROOT/"MEMORY-PRESERVATION.json").write_text(json.dumps(memory,sort_keys=True,indent=2)+"\n")
print(json.dumps({"hatch":audit,"memory_count":len(rows)},sort_keys=True))
