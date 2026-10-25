#!/usr/bin/env python3
import hashlib,json,os,stat
from pathlib import Path
TARGET=Path("/Users/hinchamtsang/.codex/skills/hatch-pet");EXPECTED="sha256:63365aa2c61847edd32d7c23faeb1d6478ba35f9341892ace0a3f8a504473067"
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def state(root):
 s=os.lstat(root)
 if stat.S_ISLNK(s.st_mode) or not stat.S_ISDIR(s.st_mode):raise RuntimeError("unsafe_root")
 rows=[];dirs=0
 for p in sorted(root.rglob("*")):
  x=os.lstat(p);rel=p.relative_to(root).as_posix()
  if stat.S_ISLNK(x.st_mode):raise RuntimeError("symlink")
  if stat.S_ISDIR(x.st_mode):dirs+=1
  elif stat.S_ISREG(x.st_mode):
   fd=os.open(p,os.O_RDONLY|getattr(os,"O_NOFOLLOW",0));data=b""
   try:
    while True:
     b=os.read(fd,1<<20)
     if not b:break
     data+=b
   finally:os.close(fd)
   rows.append({"relative_path":rel,"sha256":"sha256:"+hashlib.sha256(data).hexdigest(),"mode":stat.S_IMODE(x.st_mode),"size":len(data)})
  else:raise RuntimeError("special")
 digest="sha256:"+hashlib.sha256(canonical(rows)).hexdigest();return {"digest":digest,"files":len(rows),"dirs":dirs,"symlinks":0,"birthtime_ns":getattr(s,"st_birthtime_ns",int(s.st_birthtime*1e9)),"mtime_ns":s.st_mtime_ns,"rows":rows}
def validate(root,auth):
 if set(auth)!={"approved","platform_permission_verified","target","tree_digest","files","dirs","birthtime_ns","mtime_ns","reference_count","approval_text_path","approval_text_sha256","old_authorization_reuse"}:raise RuntimeError("auth_fields")
 if auth["approved"] is not True or auth["platform_permission_verified"] is not True or auth["old_authorization_reuse"] is not False:raise RuntimeError("auth_gate")
 if Path(auth["target"])!=root or auth["reference_count"]!=0:raise RuntimeError("binding")
 p=Path(auth["approval_text_path"]);x=os.lstat(p)
 if stat.S_ISLNK(x.st_mode) or not stat.S_ISREG(x.st_mode) or x.st_nlink!=1 or stat.S_IMODE(x.st_mode)!=0o600:raise RuntimeError("approval_safety")
 if "sha256:"+hashlib.sha256(p.read_bytes()).hexdigest()!=auth["approval_text_sha256"]:raise RuntimeError("approval_hash")
 now=state(root)
 if (now["digest"],now["files"],now["dirs"],now["birthtime_ns"],now["mtime_ns"])!=(auth["tree_digest"],auth["files"],auth["dirs"],auth["birthtime_ns"],auth["mtime_ns"]):raise RuntimeError("tree_drift")
 if (now["digest"],now["files"],now["dirs"],now["symlinks"])!=(EXPECTED,29,4,0):raise RuntimeError("frozen_tree")
 return now
def apply(root,auth,receipt):
 now=validate(root,auth)
 for p in sorted(root.rglob("*"),key=lambda x:len(x.parts),reverse=True):
  x=os.lstat(p)
  if stat.S_ISREG(x.st_mode) and not stat.S_ISLNK(x.st_mode):os.unlink(p)
  elif stat.S_ISDIR(x.st_mode) and not stat.S_ISLNK(x.st_mode):os.rmdir(p)
  else:raise RuntimeError("entry_drift")
 os.rmdir(root);payload={"state":"REMOVED","target":str(root),"tree_digest":now["digest"],"durable":True};tmp=receipt.parent/("."+receipt.name+".tmp");fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:os.write(fd,json.dumps(payload,sort_keys=True).encode()+b"\n");os.fsync(fd)
 finally:os.close(fd)
 os.link(tmp,receipt);os.unlink(tmp);d=os.open(receipt.parent,os.O_RDONLY|os.O_DIRECTORY);os.fsync(d);os.close(d);return payload
