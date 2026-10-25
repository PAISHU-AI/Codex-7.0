#!/usr/bin/env python3
"""Plan, preview, and atomically publish one reviewed personal Skill tree."""
from __future__ import annotations
import argparse,ctypes,errno,hashlib,json,os,shutil,stat,sys,tempfile
from pathlib import Path,PurePosixPath

FILES={"MANIFEST.md","SKILL.md","SOURCES.md","agents/openai.yaml","references/industry-size-resolution-table.md","references/layered-poster-workflow.md","references/prepress-gates.md","references/reconstruction-workflow.md"}
DIRS={"agents","references"}; PLAN_SCHEMA="paishu-ceo-agent/portable-skill-tree-plan-v1"; AUTH_SCHEMA="paishu-ceo-agent/portable-skill-tree-authorization-v1"
canon=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
sha=lambda b:hashlib.sha256(b).hexdigest()
fsha=lambda p:sha(p.read_bytes())

class PromotionError(RuntimeError): pass
def _root(p:Path,exists=True):
 p=Path(os.path.abspath(p));
 if p.is_symlink() or (exists and (not p.exists() or not p.is_dir())): raise PromotionError("root unavailable or symlink")
 return p
def _rel(v:str):
 p=PurePosixPath(v)
 if p.is_absolute() or ".." in p.parts or "." in p.parts or not p.parts: raise PromotionError("unsafe member path")
 return p.as_posix()
def inventory(root:Path):
 rows=[]; dirs=set()
 for p in sorted(root.rglob("*")):
  if p.is_symlink(): raise PromotionError("symlink rejected")
  rel=p.relative_to(root).as_posix()
  if p.is_dir(): dirs.add(rel)
  elif p.is_file(): rows.append({"path":rel,"sha256":fsha(p),"bytes":p.stat().st_size,"mode":stat.S_IMODE(p.stat().st_mode)})
  else: raise PromotionError("special entry rejected")
 if dirs!=DIRS or {x["path"] for x in rows}!=FILES: raise PromotionError("extra or missing tree entries")
 if len({x["path"].casefold() for x in rows})!=len(rows): raise PromotionError("case-conflicting member")
 return rows
def tree_digest(rows): return sha(canon([{"path":x["path"],"sha256":x["sha256"],"bytes":x["bytes"]} for x in rows]))
def validate_manifest(value,root):
 if value.get("rights_scope")!="personal-only" or value.get("mutation_authority") is not False: raise PromotionError("rights boundary")
 rows=value.get("files");
 if not isinstance(rows,list) or len(rows)!=8: raise PromotionError("manifest rows")
 seen=set()
 for x in rows:
  if set(x)!={"path","sha256","bytes","mode"}: raise PromotionError("manifest fields")
  rel=_rel(x["path"])
  if rel in seen or rel not in FILES or not isinstance(x["bytes"],int) or x["mode"] not in (0o644,0o755): raise PromotionError("manifest entry")
  seen.add(rel)
 actual=inventory(root)
 if actual!=sorted(rows,key=lambda x:x["path"]): raise PromotionError("manifest content drift")
 if value.get("tree_digest")!=tree_digest(actual): raise PromotionError("tree digest drift")
 return actual
def build_plan(candidate,target,manifest):
 c=_root(candidate); t=Path(os.path.abspath(target)); parent=_root(t.parent)
 if t.exists() or t.is_symlink(): raise PromotionError("target not absent")
 if os.stat(c).st_dev!=os.stat(parent).st_dev: raise PromotionError("cross-filesystem candidate")
 m=json.loads(Path(manifest).read_text()); rows=validate_manifest(m,c)
 core={"schema_version":PLAN_SCHEMA,"candidate_root":str(c),"candidate_tree_digest":tree_digest(rows),"target_root":str(t),"target_pre_sha256":"missing","target_parent":str(parent),"directories":[".","agents","references"],"files":rows,"rights_scope":"personal-only","mutation_authority":False}
 core["plan_id"]="tree-promotion-"+sha(canon(core))[:16]; core["plan_digest"]=sha(canon(core)); return core
def validate_plan(p):
 d=p.get("plan_digest"); q=dict(p); q.pop("plan_digest",None)
 if p.get("schema_version")!=PLAN_SCHEMA or d!=sha(canon(q)): raise PromotionError("plan digest")
 c=_root(Path(p["candidate_root"])); t=Path(p["target_root"]); parent=_root(Path(p["target_parent"]))
 if t.parent!=parent or t.exists() or t.is_symlink(): return "already_applied" if t.is_dir() and tree_digest(inventory(t))==p["candidate_tree_digest"] else "drifted"
 rows=inventory(c)
 if rows!=p["files"] or tree_digest(rows)!=p["candidate_tree_digest"]: return "drifted"
 return "ready"
def _publish(src:Path,dst:Path):
 libc=ctypes.CDLL(None,use_errno=True); a=os.fsencode(src); b=os.fsencode(dst)
 if sys.platform=="darwin" and hasattr(libc,"renamex_np"): rc=libc.renamex_np(a,b,0x4)
 elif sys.platform.startswith("linux") and hasattr(libc,"renameat2"): rc=libc.renameat2(-100,a,-100,b,1)
 else: raise PromotionError("atomic no-replace unavailable")
 if rc!=0: raise OSError(ctypes.get_errno(),os.strerror(ctypes.get_errno()))
def apply(plan_path,auth_path):
 pp=Path(plan_path).resolve(); ap=Path(auth_path).resolve()
 if stat.S_IMODE(ap.stat().st_mode)!=0o600 or ap.is_symlink(): raise PromotionError("authorization mode")
 p=json.loads(pp.read_text()); a=json.loads(ap.read_text())
 if a!={"schema_version":AUTH_SCHEMA,"approved":True,"plan_id":p.get("plan_id"),"plan_sha256":fsha(pp),"target_root":p.get("target_root"),"rights_scope":"personal-only"}: raise PromotionError("authorization binding")
 if validate_plan(p)!="ready": raise PromotionError("plan not ready")
 c=Path(p["candidate_root"]); t=Path(p["target_root"]); parent=Path(p["target_parent"]); stage=Path(tempfile.mkdtemp(prefix=".tree-promotion-",dir=parent))
 published=False
 try:
  for d in DIRS: (stage/d).mkdir(mode=0o755)
  for row in p["files"]:
   src=c/row["path"]; dst=stage/row["path"]; fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,row["mode"])
   try: os.write(fd,src.read_bytes()); os.fchmod(fd,row["mode"]); os.fsync(fd)
   finally: os.close(fd)
  for d in [stage/"agents",stage/"references",stage]:
   fd=os.open(d,os.O_RDONLY); os.fsync(fd); os.close(fd)
  if inventory(stage)!=p["files"] or tree_digest(inventory(stage))!=p["candidate_tree_digest"]: raise PromotionError("staging drift")
  _publish(stage,t); published=True
  if inventory(t)!=p["files"] or tree_digest(inventory(t))!=p["candidate_tree_digest"]: raise PromotionError("post-publish drift")
  return {"status":"applied","target_root":str(t),"tree_digest":p["candidate_tree_digest"],"file_count":8,"preexisting_deleted":False}
 finally:
  if not published and stage.exists(): shutil.rmtree(stage)
def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
 x=sub.add_parser("plan"); x.add_argument("--candidate-root",type=Path,required=True); x.add_argument("--target-root",type=Path,required=True); x.add_argument("--manifest",type=Path,required=True); x.add_argument("--output",type=Path,required=True)
 x=sub.add_parser("preview"); x.add_argument("--plan",type=Path,required=True)
 x=sub.add_parser("apply"); x.add_argument("--plan",type=Path,required=True); x.add_argument("--authorization",type=Path,required=True)
 a=ap.parse_args()
 try:
  if a.cmd=="plan":
   p=build_plan(a.candidate_root,a.target_root,a.manifest); fd=os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600); os.write(fd,json.dumps(p,ensure_ascii=False,indent=2).encode()+b"\n"); os.close(fd); out={"status":"planned","plan_id":p["plan_id"],"plan_digest":p["plan_digest"]}
  elif a.cmd=="preview": out={"status":validate_plan(json.loads(a.plan.read_text()))}
  else: out=apply(a.plan,a.authorization)
  print(json.dumps(out,sort_keys=True)); return 0
 except (PromotionError,OSError,ValueError,json.JSONDecodeError) as e: print(json.dumps({"status":"blocked","error":type(e).__name__},sort_keys=True)); return 1
if __name__=="__main__": raise SystemExit(main())
