#!/usr/bin/env python3
import argparse,hashlib,json,os,shutil,stat
from pathlib import Path
TARGET=Path("/Users/hinchamtsang/.codex/skills/hatch-pet")
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(root):
 rows=[]
 if root.is_symlink() or not root.is_dir():raise RuntimeError("root_type")
 for p in sorted(root.rglob("*")):
  s=os.lstat(p);rel=p.relative_to(root).as_posix()
  if stat.S_ISLNK(s.st_mode):raise RuntimeError("symlink")
  kind="directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "other"
  if kind=="other":raise RuntimeError("type")
  rows.append({"path":rel,"type":kind,"sha256":sha(p) if kind=="file" else None,"mode":stat.S_IMODE(s.st_mode)})
 return rows
def digest(root):return hashlib.sha256(canonical(inventory(root))).hexdigest()
def inspect(root=TARGET):
 s=os.lstat(root);rows=inventory(root);return {"ok":True,"target":str(root),"tree_digest":hashlib.sha256(canonical(rows)).hexdigest(),"files":sum(x["type"]=="file" for x in rows),"directories":sum(x["type"]=="directory" for x in rows),"symlinks":0,"birthtime_ns":getattr(s,"st_birthtime_ns",int(s.st_birthtime*1e9)),"mtime_ns":s.st_mtime_ns,"mutation":False}
def validate(root,auth):
 allowed={"approved","platform_permission_verified","target","tree_digest","root_birthtime_ns","root_mtime_ns","reference_count","old_authorization_reuse","approval_text_sha256"}
 if set(auth)!=allowed or auth["approved"] is not True or auth["platform_permission_verified"] is not True:raise RuntimeError("authorization")
 if auth["old_authorization_reuse"] is not False:raise RuntimeError("old_authorization")
 if Path(auth["target"])!=root or not root.is_absolute():raise RuntimeError("target")
 now=inspect(root)
 for k,a in (("tree_digest","tree_digest"),("root_birthtime_ns","birthtime_ns"),("root_mtime_ns","mtime_ns")):
  if auth[k]!=now[a]:raise RuntimeError("drift:"+k)
 if auth["reference_count"]!=0:raise RuntimeError("references")
 return now
def apply(root,auth):
 now=validate(root,auth);shutil.rmtree(root);return {"state":"REMOVED","target":str(root),"pre_tree_digest":now["tree_digest"],"durable":True}
def main():
 p=argparse.ArgumentParser();p.add_argument("command",choices=["inspect","apply"]);p.add_argument("--target",default=str(TARGET));p.add_argument("--authorization");a=p.parse_args();root=Path(a.target)
 if a.command=="inspect":print(json.dumps(inspect(root),sort_keys=True));return
 if not a.authorization:raise SystemExit(2)
 print(json.dumps(apply(root,json.loads(Path(a.authorization).read_text())),sort_keys=True))
if __name__=="__main__":main()
