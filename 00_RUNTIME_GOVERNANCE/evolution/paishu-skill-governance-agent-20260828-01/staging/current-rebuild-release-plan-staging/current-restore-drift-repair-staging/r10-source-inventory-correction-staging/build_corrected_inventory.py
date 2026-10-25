#!/usr/bin/env python3
import hashlib,json,os,stat,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent;ZIP=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/candidate-current/PAISHU-Codex-Current.zip");LIVE=Path("/Users/hinchamtsang/.codex/memories");PREFIX="PAISHU-Codex-Current/portable-runtime/.codex/memories/";EX={".git","__pycache__"}
def digest(rows):return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def zip_inv():
 if hashlib.sha256(ZIP.read_bytes()).hexdigest()!="610699eb433599899257e2e02e17d24fee8103db82c1398cdc3a5debfe23b066":raise SystemExit("zip_drift")
 rows=[]
 with zipfile.ZipFile(ZIP) as z:
  for i in sorted(z.infolist(),key=lambda x:x.filename):
   if not i.filename.startswith(PREFIX) or i.is_dir():continue
   rel=i.filename[len(PREFIX):]
   if not rel or any(x in EX for x in Path(rel).parts):continue
   data=z.read(i);rows.append({"path":rel,"type":"file","mode":(i.external_attr>>16)&0o777,"size":len(data),"sha256":hashlib.sha256(data).hexdigest()})
 return rows
def live_inv():
 rows=[]
 for p in sorted(LIVE.rglob("*")):
  rel=p.relative_to(LIVE).as_posix()
  if any(x in EX for x in Path(rel).parts):continue
  s=os.lstat(p);kind="symlink" if stat.S_ISLNK(s.st_mode) else "directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "other";h=None
  if kind=="file":
   x=hashlib.sha256();
   with p.open("rb") as f:
    for b in iter(lambda:f.read(1<<20),b""):x.update(b)
   h=x.hexdigest()
  rows.append({"path":rel,"type":kind,"mode":stat.S_IMODE(s.st_mode),"size":s.st_size if kind=="file" else 0,"sha256":h})
 return rows
src=zip_inv();live=live_inv();sp={x["path"] for x in src};only=[x for x in live if x["path"] not in sp];n=len(list(R.glob("SOURCE-TARGET-SNAPSHOT-*.json")))+1;out={"zip_sha256":"610699eb433599899257e2e02e17d24fee8103db82c1398cdc3a5debfe23b066","prefix":PREFIX,"source_entries":src,"source_inventory_digest":digest(src),"target_only_count":len(only),"target_only_entries":only,"target_only_digest":digest(only)};(R/f"SOURCE-TARGET-SNAPSHOT-{n}.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print(json.dumps({"snapshot":n,"source_digest":out["source_inventory_digest"],"count":len(only),"target_digest":out["target_only_digest"]},sort_keys=True))
