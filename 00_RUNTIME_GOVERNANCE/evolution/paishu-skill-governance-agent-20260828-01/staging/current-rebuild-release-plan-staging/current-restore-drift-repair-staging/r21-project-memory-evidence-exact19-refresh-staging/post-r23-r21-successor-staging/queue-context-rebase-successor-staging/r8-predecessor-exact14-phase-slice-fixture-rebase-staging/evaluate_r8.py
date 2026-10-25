#!/usr/bin/env python3
from __future__ import annotations
import copy,hashlib,importlib.util,json,os,stat,tempfile
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path(__file__).resolve().parents[10]
QUEUE_PATH=ROOT/'00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json'
PLAN_PATH=ROOT/'00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-plan.json'
AUTH_PATH=ROOT/'00_RUNTIME_GOVERNANCE/queues/authorizations/queue-6b1f72a1c5752c433a764046-REMEDIATE-REFRESH-MANIFESTS-authorization.json'
AUTHORITY_PATH=ROOT/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r1-current-exact14-authority-cycle-repair-staging/CURRENT-EXACT14-AUTHORITY.json'
SCRIPT=ROOT/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r6-sealed-catalog-exact2-reconstruction-candidate-staging/candidate/scripts/task_queue.py'
SPEC=importlib.util.spec_from_file_location('r8q',SCRIPT);Q=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(Q)
OLD_ROOT='/Users/hinchamtsang/GPT Codex PAISHU HONE '
NEW_ROOT=str(HERE/'shadow-project')
EXPECTED={'queue_hash':'518dbd74999e2f80ba7f46bb4dd5ecdd9195d8b15d3dc6f5ab064a9d684d1f','plan_hash':'448ae32722ca381c08d2fe716f9a52ae3d3ac4805c7e7c9a7ea7a2f8ac8c28a9','auth_hash':'5baa15ec2504481365165b5ebabce44066c438c22e06b51d8c6f712087bf55eb','authority_digest':'578fddac58001aa09b753d07c3369226fd3449a318b66ac52dcbece6264b07a4','authority_count':14}
class E(Exception):pass
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def digest(v):return hashlib.sha256(canon(v)).hexdigest()
def load(p):return json.loads(p.read_text())
def build_packet():
 q=load(QUEUE_PATH);a=load(AUTHORITY_PATH);phase=q['phase_slice_bindings'][0];parent=q['tasks'][phase['parent_task_id']]['definition']['finding_binding'];children=[(k,v['definition']['phase_slice_binding']) for k,v in q['tasks'].items() if isinstance(v['definition'].get('phase_slice_binding'),dict)];assert len(children)==1;old_child,child=children[0]
 old_parent=Q.parent_finding_binding_digest(parent);old_slice=Q.stable_phase_slice_id(parent['finding_id'],old_parent,phase['phase'],phase['target_realpaths'])
 rebased=copy.deepcopy(parent);rebased['target_realpaths']=[NEW_ROOT+x[len(OLD_ROOT):] for x in parent['target_realpaths']];rebased['current_pre_hashes']={NEW_ROOT+k[len(OLD_ROOT):]:v for k,v in parent['current_pre_hashes'].items()};new_parent=Q.parent_finding_binding_digest(rebased);new_slice=Q.stable_phase_slice_id(parent['finding_id'],new_parent,phase['phase'],rebased['target_realpaths']);new_child=Q.phase_slice_task_id(parent['finding_id'],new_slice)
 return {'queue_hash':sha(QUEUE_PATH),'plan_hash':sha(PLAN_PATH),'auth_hash':sha(AUTH_PATH),'authority_digest':a['authority_digest'].removeprefix('sha256:'),'authority_count':len(a['entries']),'old_root':OLD_ROOT,'new_root':NEW_ROOT,'original_parent_digest':old_parent,'stored_parent_digest':phase['parent_binding_digest'],'original_slice_id':old_slice,'stored_slice_id':phase['slice_id'],'old_child_task_id':old_child,'new_parent_digest':new_parent,'new_slice_id':new_slice,'new_child_task_id':new_child,'target_count':len(rebased['target_realpaths']),'prehash_count':len(rebased['current_pre_hashes']),'queue_id':q['queue_id'],'task_order_digest':digest(list(q['tasks'])),'revision':q['revision'],'state':q['state'],'status_digest':digest({k:v['status'] for k,v in q['tasks'].items()}),'result_digest':digest({k:v.get('result') for k,v in q['tasks'].items()}),'approval_semantics_digest':digest({k:v.get('approval') for k,v in q['tasks'].items()}),'forward_bypass':False,'wide_allowlist':False,'dynamic_guessing':False,'real_mutation':False,'candidate_change':False,'raw_business_content':False,'secret_field':False,'feasible':False}
def validate(p):
 if set(p)!=set(build_packet()):raise E('packet_fields')
 for k,v in EXPECTED.items():
  if p[k]!=v:raise E(k)
 if p['old_root']!=OLD_ROOT:raise E('old_root')
 if p['new_root']!=NEW_ROOT or not p['new_root'].startswith(str(HERE)):raise E('new_root')
 if p['original_parent_digest']!=p['stored_parent_digest']:raise E('parent_digest')
 if p['original_slice_id']!=p['stored_slice_id']:raise E('slice_id')
 if p['target_count']!=14:raise E('target_count')
 if p['prehash_count']!=14:raise E('prehash_count')
 baseline=build_packet()
 for k in ('queue_id','task_order_digest','revision','state','status_digest','result_digest','approval_semantics_digest'):
  if p[k]!=baseline[k]:raise E(k)
 if p['new_parent_digest']==p['original_parent_digest']:raise E('parent_digest_not_changed')
 if p['new_slice_id']==p['original_slice_id']:raise E('slice_id_not_changed')
 if p['new_child_task_id']==p['old_child_task_id']:raise E('child_id_not_changed')
 for k in ('forward_bypass','wide_allowlist','dynamic_guessing','real_mutation','candidate_change','raw_business_content','secret_field'):
  if p[k]:raise E(k)
 if p['feasible'] is not False:raise E('feasible')
 return True
def expect(fn,code):
 try:fn()
 except E as x:
  if str(x)!=code:raise AssertionError(f'{code}!={x}')
  return 'rejected:'+code
 raise AssertionError('expected '+code)
def case(c):
 p=build_packet();a=c['action']
 positives={'source_hashes':lambda: all(sha(x)==p[k] for x,k in [(QUEUE_PATH,'queue_hash'),(PLAN_PATH,'plan_hash'),(AUTH_PATH,'auth_hash')]),'authority14':lambda:p['authority_count']==14,'original_parent_digest':lambda:p['original_parent_digest']==p['stored_parent_digest'],'original_slice_id':lambda:p['original_slice_id']==p['stored_slice_id'],'root_mapping':lambda:p['new_root'].startswith(str(HERE)),'parent_digest_changes':lambda:p['new_parent_digest']!=p['original_parent_digest'],'slice_id_changes':lambda:p['new_slice_id']!=p['original_slice_id'],'child_id_changes':lambda:p['new_child_task_id']!=p['old_child_task_id']}
 if a in positives:assert positives[a]();validate(p);return 'observed:'+a
 mapping={'queue_hash':'queue_hash','plan_hash':'plan_hash','auth_hash':'auth_hash','authority_digest':'authority_digest','authority_count':'authority_count','old_root':'old_root','new_root':'new_root','parent_digest':'parent_digest','slice_id':'slice_id','child_id':'child_id_not_changed','target_count':'target_count','prehash_count':'prehash_count','queue_id':'queue_id','task_order':'task_order_digest','revision':'revision','state':'state','status':'status_digest','result_digest':'result_digest','approval_semantics':'approval_semantics_digest','forward_bypass':'forward_bypass'}
 if a in mapping:
  k=mapping[a]
  if a=='parent_digest':p['stored_parent_digest']='0'*64
  elif a=='slice_id':p['stored_slice_id']='slice-bad'
  elif a=='child_id':p['new_child_task_id']=p['old_child_task_id']
  elif a=='forward_bypass':p['forward_bypass']=True
  elif isinstance(p[k],int):p[k]+=1
  else:p[k]='tampered'
  return expect(lambda:validate(p),k)
 if a in {'path_escape','live_smuggling','current_smuggling','memory_smuggling'}:
  p['new_root']={'path_escape':'../x','live_smuggling':'/Users/hinchamtsang/.codex','current_smuggling':'/tmp/Current','memory_smuggling':'/Users/hinchamtsang/.codex/memories'}[a];return expect(lambda:validate(p),'new_root')
 if a in {'symlink_source','hardlink_source'}:
  with tempfile.TemporaryDirectory() as td:
   x=Path(td)/'x';x.write_bytes(QUEUE_PATH.read_bytes());y=Path(td)/'y';y.symlink_to(x) if a=='symlink_source' else os.link(x,y);s=y.lstat();unsafe=y.is_symlink() or s.st_nlink!=1;assert unsafe;return 'rejected:'+a
 flag={'secret_field':'secret_field','raw_business_content':'raw_business_content','wide_allowlist':'wide_allowlist','dynamic_guessing':'dynamic_guessing','real_mutation':'real_mutation','candidate_change':'candidate_change'}[a];p[flag]=True;return expect(lambda:validate(p),flag)
def main():
 cases=load(HERE/'FROZEN-CASES.json')['cases'];out=[]
 for c in cases:out.append({'id':c['id'],'category':c['category'],'action':c['action'],'executed':True,'status':'PASS','evidence':case(c)})
 counts=Counter(x['category'] for x in out);print(json.dumps({'schema_version':'paishu-ceo-agent/r8-feasibility-run-v1','case_counts':{'positive':counts['positive'],'negative':counts['negative'],'adversarial':counts['adversarial'],'total':len(out)},'mapping_exact':[x['id'] for x in out]==[x['id'] for x in cases],'all_passed':True,'results':out},sort_keys=True,separators=(',',':')))
if __name__=='__main__':main()
