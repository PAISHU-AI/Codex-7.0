#!/usr/bin/env python3
"""Exact three-target Portable transaction handler; check-only by default."""
from __future__ import annotations
import argparse, ctypes, hashlib, json, os, shutil, stat, subprocess, sys, tempfile
from pathlib import Path, PurePosixPath
from typing import Callable

AUTH_SCHEMA = "paishu-testing-stage-promotion-authorization/v2"
TARGETS = (
 "portable-runtime/.codex/skills/09-testing",
 "portable-runtime/.codex/skills/40-qa-pro",
 "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
)
EXCLUSIONS = (
 "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
 "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
 "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
 "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
 "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
 "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
 "Live", "Current", "provider", "account", "permission", "cleanup",
 "portable-runtime/.codex/skills/skill-runtime-health-workbench",
)
POSTGATE_ARGV = ("python3", "-B", "00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/promotion-plan-v2/implementation/validate_poststate.py")

class HandlerError(RuntimeError): pass
def canonical(v): return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
def sha_bytes(v): return hashlib.sha256(v).hexdigest()
def sha_file(p): return sha_bytes(p.read_bytes())
def file_mode(p): return stat.S_IMODE(p.stat(follow_symlinks=False).st_mode)
def safe_relative(v):
 p=PurePosixPath(v)
 if p.is_absolute() or not p.parts or "." in p.parts or ".." in p.parts: raise HandlerError("unsafe relative path")
 return p.as_posix()
def resolve_under(root, rel):
 base=root.resolve(strict=True); candidate=base/safe_relative(rel)
 if candidate.is_symlink(): raise HandlerError("symlink rejected")
 resolved=candidate.resolve(strict=True); resolved.relative_to(base); return resolved
def tree_inventory(root):
 if root.is_symlink() or not root.is_dir() or file_mode(root)!=0o755: raise HandlerError("tree root type or mode drift")
 rows=[]
 for p in sorted(root.rglob("*")):
  if p.is_symlink(): raise HandlerError("tree symlink rejected")
  if p.is_dir():
   if file_mode(p)!=0o755: raise HandlerError("tree directory mode drift")
   continue
  if not p.is_file() or "__pycache__" in p.parts or p.suffix in {".pyc",".pyo"}: raise HandlerError("tree special or residue rejected")
  rows.append({"path":p.relative_to(root).as_posix(),"sha256":sha_file(p),"bytes":p.stat().st_size,"mode":f"0o{file_mode(p):03o}"})
 return rows
def tree_hash(root): return "sha256:"+sha_bytes(canonical(tree_inventory(root)))
def directory_inventory(root):
 if root.is_symlink() or not root.is_dir(): raise HandlerError("directory inventory root rejected")
 rows=[{"path":".","mode":f"0o{file_mode(root):03o}"}]
 for p in sorted(x for x in root.rglob("*") if x.is_dir()):
  if p.is_symlink(): raise HandlerError("directory symlink rejected")
  rows.append({"path":p.relative_to(root).as_posix(),"mode":f"0o{file_mode(p):03o}"})
 return rows
def confirmation_token(d):
 if len(d)!=64 or any(c not in "0123456789abcdef" for c in d): raise HandlerError("invalid plan digest")
 return "APPLY_EXACT_THREE_TARGETS_"+d.upper()
def project_from_plan(plan_path): return plan_path.parents[6]

def load_plan(plan_path, handler_path):
 if plan_path.is_symlink() or not plan_path.is_file(): raise HandlerError("plan unavailable or symlinked")
 plan=json.loads(plan_path.read_text(encoding="utf-8")); subject=dict(plan); embedded=subject.pop("plan_sha256",None)
 if embedded!=sha_bytes(canonical(subject)): raise HandlerError("embedded plan digest drift")
 if plan.get("mutation_authority") is not False or plan.get("apply_performed") is not False: raise HandlerError("plan authority drift")
 if tuple(x.get("target") for x in plan.get("targets",[]))!=TARGETS: raise HandlerError("exact target set drift")
 if tuple(plan.get("exclusions",[]))!=EXCLUSIONS: raise HandlerError("exclusion set drift")
 if plan.get("logical_target_count")!=3 or plan.get("target_set_sha256")!=sha_bytes(canonical(plan["targets"])): raise HandlerError("target binding drift")
 hb=plan.get("handler"); plan_root=plan_path.parent.parent
 if not isinstance(hb,dict) or set(hb)!={"path","sha256","mode"} or resolve_under(plan_root,hb["path"])!=handler_path.resolve(strict=True) or hb["sha256"]!=sha_file(handler_path) or hb["mode"]!=f"0o{file_mode(handler_path):03o}" or file_mode(handler_path)!=0o755: raise HandlerError("handler binding drift")
 pg=plan.get("postgate")
 if not isinstance(pg,dict) or tuple(pg.get("argv",[]))!=POSTGATE_ARGV: raise HandlerError("postgate argv drift")
 gp=project_from_plan(plan_path)/POSTGATE_ARGV[-1]
 if gp.is_symlink() or not gp.is_file() or pg.get("sha256")!=sha_file(gp): raise HandlerError("postgate hash drift")
 pm=resolve_under(plan_root,plan.get("preimages_manifest",""))
 if plan.get("preimages_manifest_sha256")!=sha_file(pm): raise HandlerError("preimages manifest drift")
 qm=resolve_under(plan_root,plan.get("postimages_manifest",""))
 if plan.get("postimages_manifest_sha256")!=sha_file(qm): raise HandlerError("postimages manifest drift")
 return plan

def verify_image(path,b,prefix):
 if b["kind"]=="tree":
  if tree_inventory(path)!=b[prefix+"_inventory"] or directory_inventory(path)!=b[prefix+"_directories"] or tree_hash(path)!=b[prefix+"_tree_sha256"]: raise HandlerError(prefix+" tree drift")
 else:
  if path.is_symlink() or not path.is_file() or file_mode(path)!=int(b[prefix+"_mode"],8): raise HandlerError(prefix+" file type/mode drift")
  if path.stat().st_size!=b[prefix+"_bytes"] or sha_file(path)!=b[prefix+"_sha256"]: raise HandlerError(prefix+" file drift")
def preflight(plan,plan_root,project_root):
 project=project_root.resolve(strict=True); states=[]
 for b in plan["targets"]:
  pre=resolve_under(plan_root,b["preimage"]); post=resolve_under(plan_root,b["postimage"]); verify_image(pre,b,"pre"); verify_image(post,b,"post")
  target=project/safe_relative(b["target"]); target.parent.resolve(strict=True).relative_to(project)
  if target.is_symlink(): raise HandlerError("target symlink rejected")
  try: verify_image(target,b,"pre"); states.append("pre")
  except HandlerError: verify_image(target,b,"post"); states.append("post")
 if len(set(states))!=1: raise HandlerError("partial publish state rejected")
 return {"status":"ready" if states[0]=="pre" else "noop","target_count":3,"targets":list(TARGETS)}
def validate_authorization(auth_path,plan_path,plan,project_root,handler_path,flag):
 expected_flag=confirmation_token(plan["plan_sha256"])
 if flag!=expected_flag or auth_path.is_symlink() or not auth_path.is_file() or file_mode(auth_path)!=0o600: raise HandlerError("authorization flag/type/mode rejected")
 expected={"schema":AUTH_SCHEMA,"approved":True,"apply":True,"plan_id":plan["plan_id"],"plan_file_sha256":sha_file(plan_path),"plan_sha256":plan["plan_sha256"],"handler_sha256":sha_file(handler_path),"target_set_sha256":plan["target_set_sha256"],"targets":list(TARGETS),"exclusions":list(EXCLUSIONS),"project_root":str(project_root.resolve(strict=True)),"authorization_flag":expected_flag}
 if json.loads(auth_path.read_text(encoding="utf-8"))!=expected: raise HandlerError("authorization binding mismatch")
def copy_file(src,dst,mode):
 dst.parent.mkdir(parents=True,exist_ok=True,mode=0o755); fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),mode)
 try: data=src.read_bytes(); os.write(fd,data); os.fchmod(fd,mode); os.fsync(fd)
 finally: os.close(fd)
def copy_tree(src,dst,inventory):
 dst.mkdir(mode=0o755)
 for row in inventory: (dst/Path(row["path"]).parent).mkdir(parents=True,exist_ok=True,mode=0o755); copy_file(src/row["path"],dst/row["path"],int(row["mode"],8))
 if tree_inventory(dst)!=inventory: raise HandlerError("staged tree mismatch")
def exchange(a,b):
 libc=ctypes.CDLL(None,use_errno=True)
 if sys.platform=="darwin" and hasattr(libc,"renamex_np"): result=libc.renamex_np(os.fsencode(a),os.fsencode(b),0x2)
 elif sys.platform.startswith("linux") and hasattr(libc,"renameat2"): result=libc.renameat2(-100,os.fsencode(a),-100,os.fsencode(b),2)
 else: raise HandlerError("atomic exchange unavailable")
 if result: e=ctypes.get_errno(); raise OSError(e,os.strerror(e))
def stage_items(plan,plan_root,project,stage):
 items=[]
 for i,b in enumerate(plan["targets"]):
  ps=resolve_under(plan_root,b["preimage"]); qs=resolve_under(plan_root,b["postimage"]); pre=stage/f"pre-{i}"; post=stage/f"post-{i}"
  if b["kind"]=="tree": copy_tree(ps,pre,b["pre_inventory"]); copy_tree(qs,post,b["post_inventory"])
  else: copy_file(ps,pre,int(b["pre_mode"],8)); copy_file(qs,post,int(b["post_mode"],8))
  target=project/b["target"]
  if target.parent.stat().st_dev!=stage.stat().st_dev: raise HandlerError("cross-filesystem staging rejected")
  items.append({"binding":b,"target":target,"pre":pre,"post":post})
 return items
def rollback(items,committed):
 errors=[]
 for item in reversed(items[:committed]):
  try:
   if item["binding"]["kind"]=="tree": exchange(item["post"],item["target"])
   else: os.replace(item["pre"],item["target"]); os.chmod(item["target"],int(item["binding"]["pre_mode"],8))
  except Exception as exc: errors.append(type(exc).__name__)
 if errors: raise HandlerError("rollback incomplete:"+",".join(errors))
def run_postgate(project):
 c=subprocess.run(POSTGATE_ARGV,cwd=project,capture_output=True,timeout=120,check=False); output=c.stdout+c.stderr
 if c.returncode: raise HandlerError("fixed postgate failed")
 return {"returncode":0,"output_sha256":sha_bytes(output),"output_bytes":len(output)}
def apply_transaction(plan,plan_root,project_root,*,authorization_validated=False,test_fail_after=None,test_postgate:Callable[[],None]|None=None,run_external_postgate=True):
 if not authorization_validated: raise HandlerError("validated authorization required")
 state=preflight(plan,plan_root,project_root)
 if state["status"]=="noop": return {"status":"noop","target_count":3,"rollback_performed":False}
 project=project_root.resolve(strict=True); stage=Path(tempfile.mkdtemp(prefix=".paishu-testing-promotion-",dir=project)); committed=0; items=[]
 try:
  items=stage_items(plan,plan_root,project,stage)
  for index,item in enumerate(items,1):
   if item["binding"]["kind"]=="tree": exchange(item["post"],item["target"])
   else: os.replace(item["post"],item["target"]); os.chmod(item["target"],int(item["binding"]["post_mode"],8))
   committed=index
   if test_fail_after==index: raise HandlerError("injected publish failure")
  for b in plan["targets"]: verify_image(project/b["target"],b,"post")
  gate=run_postgate(project) if run_external_postgate else {"test_surface":True}
  if test_postgate: test_postgate()
  return {"status":"applied","target_count":3,"postgate":gate,"rollback_performed":False}
 except Exception:
  rollback(items,committed)
  if preflight(plan,plan_root,project)["status"]!="ready": raise HandlerError("rollback verification failed")
  raise
 finally: shutil.rmtree(stage)
def main():
 p=argparse.ArgumentParser(); p.add_argument("--plan",type=Path,required=True); p.add_argument("--project-root",type=Path,required=True); p.add_argument("--apply",action="store_true"); p.add_argument("--authorization",type=Path); p.add_argument("--authorization-flag"); a=p.parse_args()
 try:
  handler=Path(__file__).resolve(strict=True); pp=a.plan.resolve(strict=True); plan_root=pp.parent.parent; plan=load_plan(pp,handler); result=preflight(plan,plan_root,a.project_root)
  if a.apply:
   if not a.authorization or not a.authorization_flag: raise HandlerError("apply authorization missing")
   validate_authorization(a.authorization,pp,plan,a.project_root,handler,a.authorization_flag); result=apply_transaction(plan,plan_root,a.project_root,authorization_validated=True)
  elif a.authorization or a.authorization_flag: raise HandlerError("authorization rejected in check mode")
  print(json.dumps(result,sort_keys=True)); return 0
 except (HandlerError,OSError,ValueError,json.JSONDecodeError,subprocess.TimeoutExpired) as exc: print(json.dumps({"status":"blocked","error_class":type(exc).__name__},sort_keys=True)); return 1
if __name__=="__main__": raise SystemExit(main())
