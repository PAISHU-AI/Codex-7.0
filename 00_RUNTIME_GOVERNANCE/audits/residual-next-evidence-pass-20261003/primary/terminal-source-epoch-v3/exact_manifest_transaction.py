#!/usr/bin/env python3
from __future__ import annotations
import argparse,contextlib,hashlib,importlib.util,io,json,os,shutil,stat,tempfile
from pathlib import Path,PurePosixPath
EXPECTED={"00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json","00_RUNTIME_GOVERNANCE/manifests/installed-skills-live.json","00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json","00_RUNTIME_GOVERNANCE/manifests/custom-agents-live.json","00_RUNTIME_GOVERNANCE/manifests/custom-agents-portable.json","00_RUNTIME_GOVERNANCE/manifests/skill-sources.json","00_RUNTIME_GOVERNANCE/manifests/prompts-manifest.md","00_RUNTIME_GOVERNANCE/manifests/rules-manifest.md","00_RUNTIME_GOVERNANCE/manifests/memories-manifest.md","00_RUNTIME_GOVERNANCE/manifests/installed-skills-manifest.md","00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md","00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Engineering/README.md","00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Content Creative/README.md","00_RUNTIME_GOVERNANCE/README.md"};LEGACY="00_RUNTIME_GOVERNANCE/skills/installed-by-route";SCHEMA="paishu-ceo-agent/exact14-manifest-plan-v1";AUTH="paishu-ceo-agent/exact14-manifest-authorization-v1"
canon=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode();sha=lambda b:hashlib.sha256(b).hexdigest();fsha=lambda p:sha(p.read_bytes())
class TxError(RuntimeError):pass
def _project(p):
 p=Path(os.path.abspath(p));r=p.resolve(strict=True)
 if r!=p or p.is_symlink() or not p.is_dir() or not (p/"AGENTS.md").is_file():raise TxError("unsafe project")
 return p
def _check(project,generator,targets):
 project=_project(project);generator=Path(os.path.abspath(generator))
 if generator.is_symlink() or not generator.is_file() or generator.resolve(strict=True)!=generator:raise TxError("generator")
 try:generator.relative_to(project)
 except ValueError as exc:raise TxError("generator outside project") from exc
 if (project/LEGACY).exists() or (project/LEGACY).is_symlink():raise TxError("legacy path present")
 if not isinstance(targets,list) or {x.get("relative_path") for x in targets}!=EXPECTED or len(targets)!=14:raise TxError("target set")
 for x in targets:
  if set(x)!={"relative_path","pre_sha256","pre_mode"}:raise TxError("target fields")
  rel=PurePosixPath(x["relative_path"])
  if rel.is_absolute() or ".." in rel.parts:raise TxError("target path")
  p=project/x["relative_path"]
  if p.is_symlink() or not p.is_file() or p.parent.is_symlink() or not p.parent.is_dir():raise TxError("target identity")
  if fsha(p)!=x["pre_sha256"] or stat.S_IMODE(p.stat().st_mode)!=x["pre_mode"]:raise TxError("target prehash")
def make_plan(project,generator,targets,generator_sha,queue_binding):
 project=_project(project);generator=Path(os.path.abspath(generator));_check(project,generator,targets);generator=generator.resolve(strict=True)
 if fsha(generator)!=generator_sha:raise TxError("generator hash")
 required={"queue_id","queue_path","binding_revision","queue_sha256","catalog_sha256","engine_sha256","audit_id","artifact_set_sha256","task_id","target_set_digest"}
 if not isinstance(queue_binding,dict) or set(queue_binding)!=required or queue_binding.get("task_id")!="REMEDIATE-REFRESH-MANIFESTS":raise TxError("queue binding")
 core={"schema_version":SCHEMA,"project_root":str(project),"generator_path":str(generator),"generator_sha256":generator_sha,"targets":sorted(targets,key=lambda x:x["relative_path"]),"legacy_path":str(project/LEGACY),"legacy_precondition":"absent","queue_binding":queue_binding,"mutation_authority":False};core["plan_id"]="manifest14-"+sha(canon(core))[:16];core["plan_digest"]=sha(canon(core));return core
def validate_plan(p):
 q=dict(p);d=q.pop("plan_digest",None)
 if p.get("schema_version")!=SCHEMA or d!=sha(canon(q)):raise TxError("plan digest")
 try:_check(Path(p["project_root"]),Path(p["generator_path"]),p["targets"])
 except TxError:return "drifted"
 return "ready" if fsha(Path(p["generator_path"]))==p["generator_sha256"] else "drifted"
def _inventory(root):
 files=set();dirs=set()
 for p in root.rglob("*"):
  if p.is_symlink():raise TxError("staging symlink")
  rel=p.relative_to(root).as_posix()
  if p.is_file():files.add("00_RUNTIME_GOVERNANCE/"+rel)
  elif p.is_dir():dirs.add(rel)
  else:raise TxError("staging special")
 if files!=EXPECTED:raise TxError("unexpected staging output")
 allowed={str(PurePosixPath(x.removeprefix("00_RUNTIME_GOVERNANCE/")).parent) for x in EXPECTED};allowed|={"manifests","skills","skills/installed-by-compatibility-group","skills/installed-by-compatibility-group/Engineering","skills/installed-by-compatibility-group/Content Creative","."}
 if any(d not in allowed for d in dirs):raise TxError("unexpected staging directory")
 for rel in files:
  p=root/rel.removeprefix("00_RUNTIME_GOVERNANCE/")
  if not p.read_bytes():raise TxError("empty output")
  if p.suffix==".json":json.loads(p.read_text())
 return files
def _replace(dst,data,mode):
 fd,tmp=tempfile.mkstemp(prefix='.'+dst.name+'.',dir=dst.parent)
 try:os.write(fd,data);os.fchmod(fd,mode);os.fsync(fd);os.close(fd);fd=-1;os.replace(tmp,dst);dfd=os.open(dst.parent,os.O_RDONLY);os.fsync(dfd);os.close(dfd)
 finally:
  if fd>=0:os.close(fd)
  if os.path.exists(tmp):os.unlink(tmp)
def apply(plan_path,auth_path):
 pp=Path(plan_path).resolve();ap=Path(auth_path).resolve();p=json.loads(pp.read_text());a=json.loads(ap.read_text())
 expected_auth={"schema_version":AUTH,"approved":True,"plan_id":p.get("plan_id"),"plan_sha256":fsha(pp),"queue_binding":p.get("queue_binding"),"target_realpaths":[str(Path(p["project_root"])/x["relative_path"]) for x in p["targets"]]}
 if ap.is_symlink() or stat.S_IMODE(ap.stat().st_mode)!=0o600 or a!=expected_auth:raise TxError("authorization")
 if validate_plan(p)!="ready":raise TxError("not ready")
 project=Path(p["project_root"]);pre={str(project/x["relative_path"]):(project/x["relative_path"]).read_bytes() for x in p["targets"]};modes={str(project/x["relative_path"]):x["pre_mode"] for x in p["targets"]};temp=Path(tempfile.mkdtemp(prefix="manifest-exact14-"));out=temp/"00_RUNTIME_GOVERNANCE"
 touched=[]
 try:
  with contextlib.redirect_stdout(io.StringIO()):
   spec=importlib.util.spec_from_file_location("manifest_generator",p["generator_path"]);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.OUT=out;module.main()
  _inventory(out)
  _check(project,Path(p["generator_path"]),p["targets"])
  if (project/LEGACY).exists() or (project/LEGACY).is_symlink():raise TxError("legacy appeared")
  staged={x["relative_path"]:(out/x["relative_path"].removeprefix("00_RUNTIME_GOVERNANCE/")).read_bytes() for x in p["targets"]}
  for x in p["targets"]:
   dst=project/x["relative_path"];touched.append(str(dst));_replace(dst,staged[x["relative_path"]],x["pre_mode"])
  posts=[]
  for x in p["targets"]:
   dst=project/x["relative_path"];expected=sha(staged[x["relative_path"]])
   if fsha(dst)!=expected:raise TxError("posthash")
   posts.append({"path":str(dst),"pre_sha256":x["pre_sha256"],"post_sha256":expected,"mode":x["pre_mode"]})
  return {"schema_version":"paishu-ceo-agent/exact14-manifest-receipt-v1","status":"applied","plan_id":p["plan_id"],"plan_digest":p["plan_digest"],"authorization_sha256":fsha(ap),"queue_binding":p["queue_binding"],"target_count":14,"targets":posts,"rollback_used":False,"legacy_deleted":False,"extra_outputs":0}
 except Exception:
  for path in touched:_replace(Path(path),pre[path],modes[path])
  raise
 finally:shutil.rmtree(temp)
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);x=s.add_parser("plan");x.add_argument("--project-root",type=Path,required=True);x.add_argument("--generator",type=Path,required=True);x.add_argument("--targets",type=Path,required=True);x.add_argument("--generator-sha256",required=True);x.add_argument("--queue-binding",type=Path,required=True);x.add_argument("--output",type=Path,required=True);x=s.add_parser("preview");x.add_argument("--plan",type=Path,required=True);x=s.add_parser("apply");x.add_argument("--plan",type=Path,required=True);x.add_argument("--authorization",type=Path,required=True);a=p.parse_args()
 try:
  if a.cmd=="plan":
   plan=make_plan(a.project_root,a.generator,json.loads(a.targets.read_text()),a.generator_sha256,json.loads(a.queue_binding.read_text()));fd=os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,json.dumps(plan,ensure_ascii=False,indent=2).encode()+b"\n");os.close(fd);r={"status":"planned","plan_digest":plan["plan_digest"]}
  elif a.cmd=="preview":r={"status":validate_plan(json.loads(a.plan.read_text()))}
  else:r=apply(a.plan,a.authorization)
  print(json.dumps(r,sort_keys=True));return 0
 except Exception as e:print(json.dumps({"status":"blocked","error":type(e).__name__},sort_keys=True));return 1
FORWARD_PLAN_SCHEMA="paishu-ceo-agent/exact14-manifest-plan-v2-forward";FORWARD_AUTH_SCHEMA="paishu-ceo-agent/exact14-manifest-authorization-v2-forward"
def make_forward_plan(queue_identity,authority_digest,project_root,generator_path,generator_sha256,targets):
 if not isinstance(queue_identity,dict) or set(queue_identity)!={"queue_id","run_id","revision","catalog_sha256"}:raise TxError("forward queue identity")
 if not isinstance(authority_digest,str) or not authority_digest.startswith("sha256:"):raise TxError("forward authority digest")
 if not isinstance(targets,list) or len(targets)!=14 or [x.get("relative_path") for x in targets]!=sorted(x.get("relative_path") for x in targets):raise TxError("forward target order")
 identity_digest="sha256:"+sha(canon(queue_identity));core={"schema_version":FORWARD_PLAN_SCHEMA,"queue_identity":queue_identity,"queue_identity_digest":identity_digest,"authority_digest":authority_digest,"project_root":str(project_root),"generator_path":str(generator_path),"generator_sha256":generator_sha256,"targets":targets,"approval_required":True,"platform_permission_required":True,"mutation_authority":False};digest="sha256:"+sha(canon(core));return {**core,"plan_id":"manifest14-forward-"+digest[7:23],"plan_digest":digest}
def validate_forward_plan(value):
 if not isinstance(value,dict) or value.get("schema_version")!=FORWARD_PLAN_SCHEMA:raise TxError("forward plan schema")
 core={k:v for k,v in value.items() if k not in {"plan_id","plan_digest"}};digest="sha256:"+sha(canon(core))
 if value.get("plan_digest")!=digest or value.get("plan_id")!="manifest14-forward-"+digest[7:23]:raise TxError("forward plan digest")
 if value.get("approval_required") is not True or value.get("platform_permission_required") is not True or value.get("mutation_authority") is not False:raise TxError("forward plan gates")
 if "queue_sha256" in json.dumps(value.get("queue_identity",{})):raise TxError("forward plan reintroduced Queue file hash")
 return value
def validate_forward_authorization(value,plan,plan_file_sha256):
 validate_forward_plan(plan);expected={"schema_version":FORWARD_AUTH_SCHEMA,"approved":True,"platform_permission_verified":True,"queue_identity_digest":plan["queue_identity_digest"],"authority_digest":plan["authority_digest"],"plan_id":plan["plan_id"],"plan_digest":plan["plan_digest"],"plan_file_sha256":plan_file_sha256,"target_realpaths":[x["realpath"] for x in plan["targets"]],"mutation_authority":False}
 if value!=expected:raise TxError("forward authorization")
 return value
if __name__=="__main__":raise SystemExit(main())
