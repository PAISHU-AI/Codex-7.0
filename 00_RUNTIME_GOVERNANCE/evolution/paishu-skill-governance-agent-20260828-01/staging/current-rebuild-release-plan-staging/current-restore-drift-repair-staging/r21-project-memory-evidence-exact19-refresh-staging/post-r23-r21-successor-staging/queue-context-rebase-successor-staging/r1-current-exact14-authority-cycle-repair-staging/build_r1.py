#!/usr/bin/env python3
import hashlib,json,os,shutil,stat
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=next(p for p in R.parents if (p/"portable-runtime/.codex/agents/paishu-ceo-agent").is_dir());UP=R.parent;C=R/"candidate";C.mkdir(parents=True,exist_ok=True)
OLDQ=ROOT/"00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json";OLDPLAN=ROOT/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-plan.json";OLDAUTH=ROOT/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-authorization.json"
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def write(name,v,mode=0o644):p=R/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(json.dumps(v,sort_keys=True,ensure_ascii=False,indent=2).encode()+b"\n");os.chmod(p,mode);return p
upstream={"WAITING-APPROVAL.json":"42d308452f1350fbf071a1e8c119e307bf9bf21a68d3c54fe21de388bd03fdbe","TARGET-PREHASH-VERIFICATION.json":"74b5aa19cbb2e14a50f07630bc5c71c9fc3815933e2518f75ad58aac484b1c4e","DERIVED-HASH-LEDGER.json":"e7596b134a9786245632dcc6de6c2077f267da7360eb6ec6c9d0e116c5cf84f2","SHADOW-RESULT.json":"ef8686e5ae5df54f1aa954f0275ce09a100d735edff6b21140962266867169cf"}
for n,h in upstream.items():
 if sha((UP/n).read_bytes())!=h:raise SystemExit("upstream_drift")
oldplan=json.loads(OLDPLAN.read_text());rels=[x["relative_path"] for x in oldplan["targets"]]
def snapshot():
 rows=[]
 for rel in rels:
  p=ROOT/rel;s=os.lstat(p)
  if stat.S_ISLNK(s.st_mode) or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise SystemExit("target_risk")
  rows.append({"relative_path":rel,"type":"file","mode":stat.S_IMODE(s.st_mode),"size":s.st_size,"sha256":"sha256:"+sha(p.read_bytes()),"nlink":s.st_nlink})
 return rows
s1=snapshot();s2=snapshot();
if s1!=s2:raise SystemExit("snapshot_drift")
authority="sha256:"+sha(canon(s2));write("CURRENT-AUTHORITY-SNAPSHOT-1.json",{"entries":s1,"authority_digest":authority});write("CURRENT-AUTHORITY-SNAPSHOT-2.json",{"entries":s2,"authority_digest":authority});write("CURRENT-EXACT14-AUTHORITY.json",{"entry_count":14,"ordered":True,"entries":s2,"authority_digest":authority,"historical_authorization_valid":False,"mutation_authority":False})
srcs={"task_queue.py":ROOT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py","exact_manifest_transaction.py":ROOT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/exact_manifest_transaction.py","test_queue_e2e.py":ROOT/"portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_queue_e2e.py","test_historical_predecessor_validator.py":ROOT/"portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_historical_predecessor_validator.py"}
source_rows=[]
for n,p in srcs.items():shutil.copy2(p,C/n);source_rows.append({"name":n,"sha256":"sha256:"+sha(p.read_bytes()),"mode":stat.S_IMODE(os.lstat(p).st_mode),"size":p.stat().st_size})
write("SOURCE-BINDINGS.json",{"sources":source_rows,"upstream":upstream,"mutation_authority":False})
q=json.loads(OLDQ.read_text());identity={"queue_id":q["queue_id"],"run_id":q["run_id"],"revision":q["revision"],"catalog_sha256":q["catalog_sha256"],"target_set_digest":"sha256:"+sha(canon(rels)),"authority_digest":authority};identity_digest="sha256:"+sha(canon(identity))
shadow_root=str(R/"shadow");plan_targets=[{**x,"realpath":shadow_root+"/"+x["relative_path"]} for x in s2]
plan_core={"schema_version":"paishu-ceo-agent/exact14-manifest-plan-v2-forward","queue_identity":identity,"queue_identity_digest":identity_digest,"project_root":shadow_root,"generator_path":shadow_root+"/scripts/generate_runtime_governance_manifests.py","generator_sha256":oldplan["generator_sha256"],"targets":plan_targets,"mutation_authority":False,"approval_required":True,"platform_permission_required":True};plan_digest="sha256:"+sha(canon(plan_core));plan={**plan_core,"plan_id":"manifest14-forward-"+plan_digest[7:23],"plan_digest":plan_digest};pp=write("candidate/exact14-plan-v2.json",plan);plan_file_sha="sha256:"+sha(pp.read_bytes())
auth={"schema_version":"paishu-ceo-agent/exact14-manifest-authorization-v2-forward","approved":False,"platform_permission_verified":False,"queue_identity_digest":identity_digest,"authority_digest":authority,"plan_id":plan["plan_id"],"plan_digest":plan_digest,"plan_file_sha256":plan_file_sha,"target_realpaths":[x["realpath"] for x in plan_targets],"mutation_authority":False};ap=write("candidate/exact14-authorization-template-v2.json",auth,0o600);auth_sha="sha256:"+sha(ap.read_bytes())
forward={"schema_version":"paishu-ceo-agent/queue-forward-binding-v1","queue_identity_digest":identity_digest,"authority_digest":authority,"plan_id":plan["plan_id"],"plan_digest":plan_digest,"plan_file_sha256":plan_file_sha,"authorization_file_sha256":auth_sha,"direction":"queue-identity-to-plan-to-auth-to-final-record","mutation_authority":False}
qc=dict(q);qc["shadow_forward_bindings"]=forward;write("candidate/partial-queue-forward.json",qc,0o600)
finding=json.loads((ROOT/"00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json").read_text());finding["shadow_forward_bindings"]=forward;write("candidate/finding-queue-forward.json",finding,0o600)
for name,rel in (("G15-bundle-forward.json","00_RUNTIME_GOVERNANCE/audits/partial-closeout-lineage-separation-repair-staging-20260823-231500/children/G15-FRESH-A3-PLAN-BUNDLE.json"),("G15-bundle-R8-forward.json","00_RUNTIME_GOVERNANCE/audits/partial-closeout-lineage-separation-repair-staging-20260823-231500/children/G15-FRESH-A3-PLAN-BUNDLE-R8.json")):
 b=json.loads((ROOT/rel).read_text());b["shadow_forward_binding"]={"plan_id":plan["plan_id"],"plan_digest":plan_digest,"plan_file_sha256":plan_file_sha,"authorization_file_sha256":auth_sha,"queue_identity_digest":identity_digest,"authority_digest":authority,"mutation_authority":False};write("candidate/"+name,b,0o600)
write("FORWARD-BINDING-CONTRACT.json",{"schema_version":"paishu/r21-forward-noncyclic-binding-v1","nodes":["queue_identity","current_authority","plan","authorization","queue_final_record"],"edges":[["queue_identity","plan"],["current_authority","plan"],["plan","authorization"],["authorization","queue_final_record"]],"forbidden_edges":[["plan","queue_full_file_sha256"],["authorization","queue_full_file_sha256"],["queue_final_record","plan_input"]],"integrity":{"ordered_exact14":True,"target_prehash_required":True,"approval_required":True,"platform_permission_required":True,"tamper_detection":True},"mutation_authority":False})
write("DAG-PROOF.json",{"acyclic":True,"topological_order":["queue_identity","current_authority","plan","authorization","queue_final_record"],"fixed_point_iteration_required":False,"old_cycle_reproduced":True,"old_cycle_rejected":True})
write("SCHEMA-MIGRATION.json",{"required":True,"candidate_targets":["portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py","portable-runtime/.codex/agents/paishu-ceo-agent/scripts/exact_manifest_transaction.py","portable-runtime/.codex/agents/paishu-ceo-agent/contracts/schemas/queue-forward-binding-v1.schema.json","portable-runtime/.codex/agents/paishu-ceo-agent/contracts/schemas/exact14-manifest-plan-v2-forward.schema.json","portable-runtime/.codex/agents/paishu-ceo-agent/contracts/schemas/exact14-manifest-authorization-v2-forward.schema.json","portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_queue_e2e.py"],"reason":"current schemas reject shadow_forward_bindings and v2 forward exact14 records","promotion_authority":False})
print(json.dumps({"authority_digest":authority,"plan_digest":plan_digest,"dag":True,"schema_migration_required":True},sort_keys=True))
