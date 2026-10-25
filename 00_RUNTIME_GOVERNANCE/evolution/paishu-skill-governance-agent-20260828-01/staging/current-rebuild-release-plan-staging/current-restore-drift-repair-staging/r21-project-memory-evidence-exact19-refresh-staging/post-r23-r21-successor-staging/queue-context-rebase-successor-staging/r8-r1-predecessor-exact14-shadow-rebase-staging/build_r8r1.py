#!/usr/bin/env python3
from __future__ import annotations
import copy,hashlib,importlib.util,json,os,shutil,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[10];SHADOW=HERE/'shadow-project';OLD=str(ROOT)
QPATH=ROOT/'00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json';PPATH=ROOT/'00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-plan.json';APATH=ROOT/'00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-authorization.json';AUTHP=ROOT/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r1-current-exact14-authority-cycle-repair-staging/CURRENT-EXACT14-AUTHORITY.json';SCRIPT=SHADOW/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
SPEC=importlib.util.spec_from_file_location('r8r1q',SCRIPT);Q=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(Q)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def h(v):return hashlib.sha256(canon(v)).hexdigest()
def write(rel,v,mode=0o600):
 p=HERE/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');p.chmod(mode);return p
def snapshot():
 a=json.loads(AUTHP.read_text());rows=[]
 for e in a['entries']:
  p=ROOT/e['relative_path'];s=p.lstat();rows.append({'relative_path':e['relative_path'],'type':'file','mode':stat.S_IMODE(s.st_mode),'size':s.st_size,'sha256':'sha256:'+sha(p),'nlink':s.st_nlink})
 assert rows==a['entries'];return {'authority_digest':a['authority_digest'],'entry_count':14,'entries':rows}
def mapv(v,p='',pointers=None):
 pointers=pointers if pointers is not None else []
 if isinstance(v,dict):
  out={}
  for k,x in v.items():
   nk=str(SHADOW)+k[len(OLD):] if isinstance(k,str) and k.startswith(OLD) else k
   if nk!=k:pointers.append(p+'/<key>')
   out[nk]=mapv(x,p+'/'+str(k),pointers)
  return out
 if isinstance(v,list):return [mapv(x,f'{p}/{i}',pointers) for i,x in enumerate(v)]
 if isinstance(v,str) and v.startswith(OLD):pointers.append(p);return str(SHADOW)+v[len(OLD):]
 return v
def main():
 assert sha(QPATH)=='518dbd74999c96ae008ab410151b51f8e1892e197c66794423b977c514a8f42b';assert sha(PPATH)=='448ae32722ca381c08d2fe716f9a52ae3d3ac4805c7e7c9a7ea7a2f8ac8c28a9';assert sha(APATH)=='5baa15ec2504481365165b5ebabce44066c438c22e06b51d8c6f712087bf55eb'
 s1=snapshot();s2=snapshot();assert canon(s1)==canon(s2);write('CURRENT-EXACT14-AUTHORITY-SNAPSHOT-1.json',s1);write('CURRENT-EXACT14-AUTHORITY-SNAPSHOT-2.json',s2)
 targets=[]
 for e in s1['entries']:
  src=ROOT/e['relative_path'];dst=SHADOW/e['relative_path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert sha(dst)==e['sha256'][7:];targets.append(str(dst.resolve()))
 write('SHADOW-TARGET-MANIFEST.json',{'authority_digest':s1['authority_digest'],'entry_count':14,'targets':[{**e,'realpath':str((SHADOW/e['relative_path']).resolve())} for e in s1['entries']],'extra_targets':0,'mutation_authority':False})
 q0=json.loads(QPATH.read_text());pointers=[];q=mapv(q0,pointers=pointers);write('ALLOWED-JSON-POINTERS.json',{'old_root':OLD,'new_root':str(SHADOW),'count':len(pointers),'pointers':sorted(pointers),'unknown':0,'mutation_authority':False})
 hashes={t:'sha256:'+sha(Path(t)) for t in targets};plain={k:v[7:] for k,v in hashes.items()}
 def replace14(v):
  if isinstance(v,dict):
   for k,x in list(v.items()):
    if k=='target_realpaths' and isinstance(x,list) and len(x)==14:v[k]=targets
    elif k=='current_pre_hashes' and isinstance(x,dict) and len(x)==14:v[k]=plain
    else:replace14(x)
  elif isinstance(v,list):
   for x in v:replace14(x)
 replace14(q)
 phase=q['phase_slice_bindings'][0];parent_id=phase['parent_task_id'];parent=q['tasks'][parent_id]['definition']['finding_binding'];parent['target_realpaths']=targets;parent['current_pre_hashes']=plain;parent['finding_plan_digest']=Q.sha256_bytes(Q.canonical_json(Q.finding_plan_payload(parent)));parent['prehash_digest']=Q.sha256_bytes(Q.canonical_json(Q.binding_prehash_payload(parent)));parent_digest=Q.parent_finding_binding_digest(parent)
 old_slice=phase['slice_id'];old_task=next(k for k,v in q['tasks'].items() if isinstance(v['definition'].get('phase_slice_binding'),dict));phase['target_realpaths']=targets;phase['current_pre_hashes']=plain;phase['parent_binding_digest']=parent_digest;phase['slice_id']=Q.stable_phase_slice_id(phase['parent_finding_id'],parent_digest,phase['phase'],targets);phase['slice_plan_digest']=Q.phase_slice_plan_digest(phase);phase['slice_prehash_digest']=Q.sha256_bytes(Q.canonical_json(plain));phase['idempotency_key']=Q.phase_slice_idempotency_key(phase);new_task=Q.phase_slice_task_id(phase['parent_finding_id'],phase['slice_id'])
 rec=q['tasks'][old_task];rec['definition']['id']=new_task;rec['definition']['title']=rec['definition']['title'].replace(old_slice,phase['slice_id']);rec['definition']['phase_slice_binding']=copy.deepcopy(phase)
 if rec.get('approval'):
  ap=rec['approval'];ap.update({k:phase[k] for k in ['parent_finding_id','slice_id','phase','parent_binding_digest','slice_plan_digest','slice_prehash_digest','target_realpaths','current_pre_hashes','idempotency_key'] if k in ap or k in phase})
 items=[]
 for k,v in q['tasks'].items():items.append((new_task if k==old_task else k,v))
 q['tasks']=dict(items)
 def refs(v):
  if isinstance(v,dict):
   for k,x in list(v.items()):v[k]=refs(x)
  elif isinstance(v,list):v[:]=[refs(x) for x in v]
  elif isinstance(v,str):
   if v==old_task:return new_task
   if v==old_slice:return phase['slice_id']
  return v
 refs(q)
 q['phase_slice_bindings']=[phase];q['phase_slice_bindings_digest']=Q.sha256_bytes(Q.canonical_json(q['phase_slice_bindings']));q['phase_slices_digest']=q['phase_slice_bindings_digest']
 row=q['tasks']['REMEDIATE-TARGET-BINDINGS']['result']['finding_bindings'][0];row['target_realpaths']=targets;row['current_pre_hashes']=plain;q['target_bindings_digest']=Q.sha256_bytes(Q.canonical_json(q['tasks']['REMEDIATE-TARGET-BINDINGS']['result']['finding_bindings']))
 if q.get('prebinding_finding_scope'):q['prebinding_finding_scope']['scope_digest']=Q.prebinding_scope_digest(q,q['prebinding_finding_scope']['selected_finding_ids'],q['prebinding_finding_scope']['omitted_finding_ids'])
 for v in q['tasks'].values():
  ap=v.get('approval')
  if isinstance(ap,dict):
   if 'target_bindings_digest'in ap:ap['target_bindings_digest']=q['target_bindings_digest']
   if 'phase_slice_bindings_digest'in ap:ap['phase_slice_bindings_digest']=q['phase_slice_bindings_digest']
   if 'engine_sha256'in ap:ap['engine_sha256']=sha(SCRIPT)
 qid={'queue_id':q['queue_id'],'run_id':q['run_id'],'revision':q['revision'],'catalog_sha256':q['catalog_sha256'],'target_set_digest':'sha256:'+h([e['relative_path'] for e in s1['entries']]),'authority_digest':s1['authority_digest']};qid_digest=Q.queue_identity_digest_v1(q)
 pt=[{**e,'realpath':str((SHADOW/e['relative_path']).resolve())} for e in s1['entries']];core={'schema_version':'paishu-ceo-agent/exact14-manifest-plan-v2-forward','queue_identity':qid,'queue_identity_digest':qid_digest,'project_root':str(SHADOW),'generator_path':str(SHADOW/'scripts/generate_runtime_governance_manifests.py'),'generator_sha256':json.loads(PPATH.read_text())['generator_sha256'],'targets':pt,'mutation_authority':False,'approval_required':True,'platform_permission_required':True};pd='sha256:'+h(core);plan={**core,'plan_id':'manifest14-forward-'+pd[7:23],'plan_digest':pd};pp=write('candidate/exact14-plan-v2.json',plan);ps='sha256:'+sha(pp);auth={'schema_version':'paishu-ceo-agent/exact14-manifest-authorization-v2-forward','approved':False,'platform_permission_verified':False,'queue_identity_digest':qid_digest,'authority_digest':s1['authority_digest'],'plan_id':plan['plan_id'],'plan_digest':pd,'plan_file_sha256':ps,'target_realpaths':targets,'mutation_authority':False};ap=write('candidate/exact14-authorization-v2.json',auth);ahs='sha256:'+sha(ap);forward={'schema_version':'paishu-ceo-agent/queue-forward-binding-v1','queue_identity_digest':qid_digest,'authority_digest':s1['authority_digest'],'plan_id':plan['plan_id'],'plan_digest':pd,'plan_file_sha256':ps,'authorization_file_sha256':ahs,'direction':'queue-identity-to-plan-to-auth-to-final-record','mutation_authority':False};Q.validate_queue_forward_binding_v1(q,forward,enabled=True);q['shadow_forward_bindings']=[forward]
 qp=write('candidate/queue-20260823-finding-generator-fresh-audit-successor.json',q);shadowq=SHADOW/'00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json';shadowq.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(qp,shadowq)
 write('DYNAMIC-TASK-ID-MAPPING.json',{'mapping_count':1,'old_slice_id':old_slice,'new_slice_id':phase['slice_id'],'old_dynamic_task_id':old_task,'new_dynamic_task_id':new_task,'task_count_before':len(q0['tasks']),'task_count_after':len(q['tasks']),'old_absent':old_task not in q['tasks'],'new_count':list(q['tasks']).count(new_task),'position_before':list(q0['tasks']).index(old_task),'position_after':list(q['tasks']).index(new_task),'status_preserved':rec['status']==q0['tasks'][old_task]['status'],'attempts_preserved':rec['attempts']==q0['tasks'][old_task]['attempts'],'lease_preserved':rec['lease']==q0['tasks'][old_task]['lease'],'result_preserved':rec['result']==q0['tasks'][old_task]['result'],'mutation_authority':False})
 write('DERIVED-HASH-LEDGER.json',{'authority_digest':s1['authority_digest'],'parent_binding_digest':parent_digest,'target_bindings_digest':q['target_bindings_digest'],'phase_slice_bindings_digest':q['phase_slice_bindings_digest'],'phase_slices_digest':q['phase_slices_digest'],'prebinding_scope_digest':q['prebinding_finding_scope']['scope_digest'],'target_set_digest':qid['target_set_digest'],'queue_identity_digest':qid_digest,'forward_plan_digest':pd,'plan_file_sha256':ps,'authorization_file_sha256':ahs,'queue_candidate_sha256':'sha256:'+sha(qp),'fixed_point_iteration_required':False,'dag':True})
 print(json.dumps({'old_task':old_task,'new_task':new_task,'old_slice':old_slice,'new_slice':phase['slice_id'],'queue':sha(qp),'plan':sha(pp),'auth':sha(ap)},sort_keys=True))
if __name__=='__main__':main()
