#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=next(p for p in R.parents if (p/"portable-runtime/.codex/agents/paishu-ceo-agent").is_dir());OLD=str(ROOT);NEW=str(R/"shadow");C=R/"candidate";C.mkdir(parents=True)
SOURCES={
"finding_queue":("00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json","518dbd74999c96ae008ab410151b51f8e1892e197c66794423b977c514a8f42b",384,148204),
"partial_queue":("00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json","475fe7579119c9df04f71f3b04069f67b88176012bf0f64d606e425bf0e50e84",384,395022),
"plan":("00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-plan.json","448ae32722ca381c08d2fe716f9a52ae3d3ac4805c7e7c9a7ea7a2f8ac8c28a9",384,4378),
"authorization":("00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-authorization.json","5baa15ec2504481365165b5ebabce44066c438c22e06b51d8c6f712087bf55eb",384,2584),
"bundle":("00_RUNTIME_GOVERNANCE/audits/partial-closeout-lineage-separation-repair-staging-20260823-231500/children/G15-FRESH-A3-PLAN-BUNDLE.json","41ed17379e74e55270edad81b36f65e92d6935ed4e4db26f9a19cf614f6cb7a9",384,6272),
"bundle_r8":("00_RUNTIME_GOVERNANCE/audits/partial-closeout-lineage-separation-repair-staging-20260823-231500/children/G15-FRESH-A3-PLAN-BUNDLE-R8.json","2ea5816f3addff795d781252c0e4e28bff2431ed6ab30fa246dc7bf3f35f20fc",384,6272)}
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(v):return (json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode()
def write(name,v,mode=0o644):p=R/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(dump(v));os.chmod(p,mode);return p
def rebase(x):
 if isinstance(x,dict):return {(NEW+k[len(OLD):] if isinstance(k,str) and k.startswith(OLD) else k):rebase(v) for k,v in x.items()}
 if isinstance(x,list):return [rebase(v) for v in x]
 if isinstance(x,str) and x.startswith(OLD):return NEW+x[len(OLD):]
 return x
bindings=[];raw={}
for name,(rel,h,m,z) in SOURCES.items():
 p=ROOT/rel;s=os.lstat(p)
 if sha(p.read_bytes())!=h or stat.S_IMODE(s.st_mode)!=m or s.st_size!=z or s.st_nlink!=1 or not stat.S_ISREG(s.st_mode) or stat.S_ISLNK(s.st_mode):raise SystemExit("source_drift")
 raw[name]=json.loads(p.read_text());bindings.append({"name":name,"relative_path":rel,"sha256":"sha256:"+h,"mode":m,"size":z,"nlink":1})
write("SOURCE-BINDINGS.json",{"sources":bindings,"old_root":OLD,"new_root":NEW,"mutation_authority":False})
allowed={"value_prefix_rule":"only exact old_root-prefixed values at approved Queue/plan/auth/bundle path fields","map_key_rule":"only current_pre_hashes keys beginning exact old_root","queue_old_root_value_counts":{"finding_queue":103,"partial_queue":84},"queue_old_root_key_counts":{"finding_queue":70,"partial_queue":70},"target_count":14}
write("ALLOWED-JSON-POINTERS.json",allowed);write("REBASE-CONTRACT.json",{"schema_version":"paishu/r21-shadow-queue-context-rebase-v1","old_root":OLD,"new_root":NEW,"real_mutation":False,"allowed":allowed,"fixed_point_round_limit":16,"fail_closed_on_unresolved_cycle":True})
fq=rebase(raw["finding_queue"]);pq=rebase(raw["partial_queue"]);oldplan=raw["plan"]
# Recompute directly path-derived queue digests using the current canonical helpers.
spec=importlib.util.spec_from_file_location("q",ROOT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py");q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
def derived(queue):
 b=queue.get("phase_slice_bindings",[]);queue["phase_slice_bindings_digest"]=q.sha256_bytes(q.canonical_json(b));queue["phase_slices_digest"]=queue["phase_slice_bindings_digest"] if queue.get("phase_slices_digest") is not None else None
 fb=queue.get("tasks",{}).get("REMEDIATE-TARGET-BINDINGS",{}).get("result",{}).get("finding_bindings",[])
 if fb:queue["target_bindings_digest"]=q.sha256_bytes(q.canonical_json(fb))
 return queue
fq=derived(fq);pq=derived(pq)
queue_binding=rebase(oldplan["queue_binding"]);queue_binding["queue_path"]=NEW+"/00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
plan=auth=None;history=[];fixed=False
for round_no in range(1,17):
 qb=dict(queue_binding);qb["queue_sha256"]=sha(dump(pq))
 core={"schema_version":oldplan["schema_version"],"project_root":NEW,"generator_path":NEW+"/scripts/generate_runtime_governance_manifests.py","generator_sha256":oldplan["generator_sha256"],"targets":oldplan["targets"],"legacy_path":NEW+"/00_RUNTIME_GOVERNANCE/skills/installed-by-route","legacy_precondition":"absent","queue_binding":qb,"mutation_authority":False}
 core["plan_id"]="manifest14-"+sha(q.canonical_json(core))[:16];core["plan_digest"]=sha(q.canonical_json(core));plan=core;plan_bytes=dump(plan);plan_hash=sha(plan_bytes)
 auth={"schema_version":raw["authorization"]["schema_version"],"approved":True,"plan_id":plan["plan_id"],"plan_sha256":plan_hash,"queue_binding":qb,"target_realpaths":[NEW+"/"+x["relative_path"] for x in plan["targets"]]};auth_hash=sha(dump(auth))
 # These two historical evidence references and the visible event are bound into Queue bytes.
 refs=pq["tasks"]["REMEDIATE-REFRESH-MANIFESTS"]["result"]["evidence_refs"];refs[:]=["exact14-plan:"+plan_hash,"exact14-authorization:"+auth_hash]
 for ev in pq.get("events",[]):
  if isinstance(ev.get("detail"),str) and ev["detail"].startswith("plan=manifest14-"):ev["detail"]="plan="+plan["plan_id"]+"; targets=14; generator_rerun=false"
 state=(sha(dump(pq)),plan_hash,auth_hash);history.append({"round":round_no,"queue_sha256":state[0],"plan_sha256":state[1],"authorization_sha256":state[2],"plan_id":plan["plan_id"]})
 if round_no>1 and state==(history[-2]["queue_sha256"],history[-2]["plan_sha256"],history[-2]["authorization_sha256"]):fixed=True;break
queue_binding=plan["queue_binding"]
bundle=rebase(raw["bundle"]);bundle_r8=rebase(raw["bundle_r8"])
for b in (bundle,bundle_r8):
 if isinstance(b.get("plan"),dict):b["plan"]["queue_binding"]=queue_binding
 if isinstance(b.get("authorization"),dict):b["authorization"].update({"plan_id":plan["plan_id"],"plan_sha256":sha(dump(plan)),"queue_binding":queue_binding,"target_realpaths":auth["target_realpaths"]})
for name,v in (("candidate/finding-queue.json",fq),("candidate/partial-queue.json",pq),("candidate/exact14-plan.json",plan),("candidate/exact14-authorization.json",auth),("candidate/G15-bundle.json",bundle),("candidate/G15-bundle-R8.json",bundle_r8)):write(name,v,0o600)
shadow=ROOT/"00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/shadow";pre=[]
for t in plan["targets"]:
 p=shadow/t["relative_path"];pre.append({"relative_path":t["relative_path"],"expected":t["pre_sha256"],"actual":sha(p.read_bytes()) if p.is_file() else None,"mode":stat.S_IMODE(os.lstat(p).st_mode) if p.is_file() else None})
write("TARGET-PREHASH-VERIFICATION.json",{"targets":pre,"all_green":all(x["actual"]==x["expected"] and x["mode"]==420 for x in pre)})
write("DERIVED-HASH-LEDGER.json",{"fixed_point_resolved":fixed,"rounds":history,"cycle":"queue_sha256 -> plan_sha256 -> authorization_sha256 -> queue evidence refs -> queue_sha256","mutation_authority":False})
print(json.dumps({"fixed":fixed,"rounds":len(history),"targets_green":all(x["actual"]==x["expected"] and x["mode"]==420 for x in pre)},sort_keys=True))
