#!/usr/bin/env python3
import argparse,hashlib,json,os,stat,time,zipfile
from pathlib import Path
ZIP_SHA="610699eb433599899257e2e02e17d24fee8103db82c1398cdc3a5debfe23b066";PREFIX="PAISHU-Codex-Current/portable-runtime/.codex/memories/";EX={".git","__pycache__"};SOURCE_DIGEST="de719eaff3e71d3a3cc851745f1f11c5b7839b774dab03129dec59a0dc585a93"
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def digest(v):return hashlib.sha256(canonical(v)).hexdigest()
def filehash(p):
 h=hashlib.sha256();
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def source(zip_path):
 s=os.lstat(zip_path)
 if zip_path.is_symlink() or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or filehash(zip_path)!=ZIP_SHA:raise RuntimeError("zip_drift")
 rows=[]
 with zipfile.ZipFile(zip_path) as z:
  for i in sorted(z.infolist(),key=lambda x:x.filename):
   if i.filename.startswith(PREFIX) and not i.is_dir():
    rel=i.filename[len(PREFIX):]
    if rel and not any(x in EX for x in Path(rel).parts):
     data=z.read(i);rows.append({"path":rel,"type":"file","mode":(i.external_attr>>16)&0o777,"size":len(data),"sha256":hashlib.sha256(data).hexdigest()})
 if digest(rows)!=SOURCE_DIGEST or rows!=[{"path":"CURRENT_PACKAGE_RUNTIME.md","type":"file","mode":420,"size":695,"sha256":"60230c5caf289c29fdda1f5ab7b867c1de31bd5e9d7bc019799a835fd1b44a53"}]:raise RuntimeError("source_row_drift")
 return rows
def live(root):
 rs=os.lstat(root)
 if root.is_symlink() or not stat.S_ISDIR(rs.st_mode):raise RuntimeError("memory_root")
 rows=[]
 for p in sorted(root.rglob("*")):
  rel=p.relative_to(root).as_posix()
  if any(x in EX for x in Path(rel).parts):continue
  s=os.lstat(p)
  if stat.S_ISLNK(s.st_mode):raise RuntimeError("symlink")
  if stat.S_ISREG(s.st_mode):
   if s.st_nlink!=1:raise RuntimeError("hardlink")
   kind="file";h=filehash(p);size=s.st_size
  elif stat.S_ISDIR(s.st_mode):kind="directory";h=None;size=0
  else:raise RuntimeError("special")
  rows.append({"path":rel,"type":kind,"mode":stat.S_IMODE(s.st_mode),"size":size,"sha256":h})
 return rows
def main():
 p=argparse.ArgumentParser();p.add_argument("--zip",type=Path,required=True);p.add_argument("--memory-root",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--pause-ms",type=int,default=0);a=p.parse_args();src=source(a.zip);first=live(a.memory_root);time.sleep(max(0,a.pause_ms)/1000);second=live(a.memory_root)
 if first!=second:raise RuntimeError("snapshot_race")
 sp={x["path"] for x in src};only=[x for x in second if x["path"] not in sp];payload={"schema_version":"paishu/restore-dynamic-memory-preservation-v1","entries":only,"source_inventory_digest":SOURCE_DIGEST,"target_only_digest":digest(only),"mutation_authority":False};fd=os.open(a.manifest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600)
 try:os.write(fd,json.dumps(payload,sort_keys=True).encode()+b"\n");os.fsync(fd)
 finally:os.close(fd)
 s=os.lstat(a.manifest)
 if a.manifest.is_symlink() or s.st_nlink!=1 or stat.S_IMODE(s.st_mode)!=0o600:raise RuntimeError("manifest_safety")
 mh=filehash(a.manifest);print(json.dumps({"count":len(only),"source_digest":SOURCE_DIGEST,"target_only_digest":payload["target_only_digest"],"manifest_sha256":mh},sort_keys=True))
if __name__=="__main__":main()
