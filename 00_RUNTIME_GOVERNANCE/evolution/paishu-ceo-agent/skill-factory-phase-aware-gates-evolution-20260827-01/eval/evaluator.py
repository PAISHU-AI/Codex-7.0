#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,importlib.util,json,tempfile
from pathlib import Path

def load(root):
 p=root/'scripts/skill_factory.py'; s=importlib.util.spec_from_file_location('factory_eval',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def sha(b): return 'sha256:'+hashlib.sha256(b).hexdigest()
def request(name):
 return {"schema":"paishu-ceo-agent/user-sponsored-direct-skill-request-v1","qualification_path":"user-sponsored-direct","request_id":"request-phase-eval-0001","run_id":"run-phase-eval-0001","owner_role":"paishu-owner","explicit_owner_intent":"create-named-paishu-skill","skill_name":name,"scope_binding":{"scope_id":f"skill:{name}","skill_name":name,"portable_target":f"portable-runtime/.codex/skills/{name}"},"automatic_route_boundary":{"qualification_used":False,"minimum_occurrences":3,"minimum_independent_run_ids":2,"thresholds_unchanged":True,"fabricated_evidence":False},"safety_and_release_gates":{"isolated_staging_only":True,"deterministic_evaluation_required":True,"shadow_evaluation_required":True,"portable_first_required":True,"separate_a3_portable_approval_required":True,"separate_a4_live_approval_required":True,"separate_a4_current_approval_required":True,"fresh_session_verification_required":True,"full_release_gate_required":True,"implicit_promotion_authority":False,"runtime_skill_dispatch":False},"privacy":{"raw_user_text_retained":False,"session_content_retained":False,"contains_sensitive_data":False},"source_ref_hash":sha(b'redacted')}
def base(m,name,content,direct=False):
 v={"schema_version":m.SCHEMA,"entry_agent":"paishu-ceo-agent","runtime_skill_dispatch":False,"asset_decision":"extend-existing","skill_name":name,"source_hash":sha(b'source'),"candidate_hash":sha(content),"evaluation_manifest_hash":sha(b'manifest'),"explicit_only":False,"repetition":{"occurrences":3,"independent_runs":2,"sensitive_data_included":False},"evaluation":{"frozen_before_edit":True,"manifest_unchanged":True,"same_configuration":True,"held_out_cases":6,"negative_cases":6,"adversarial_cases":5,"baseline_score":0.4,"candidate_score":1.0,"minimum_effect":0.2,"protected_metric_regressed":False,"critical_failure_added":False},"optimization":{"rule_change_count":1,"heldout_reuse_count":1,"rejected_edits_logged":True,"stop_condition":"phase suite passes"}}
 r=request(name)
 if direct:
  v.pop('repetition'); v['qualification_path']='user-sponsored-direct'; v['direct_request_digest']=m.validate_direct_request(r)[1]
 return v,r
def gates(m,phase):
 g={x:'pass' for x in m.REQUIRED_GATES}
 if phase=='pre-portable': g.update(portable_audit='pending',portable_live_parity='pending',fresh_session_discovery='pending')
 elif phase=='post-portable': g.update(portable_live_parity='pending',fresh_session_discovery='pending')
 return g
def phase(v,m,p):
 v['validation_phase']=p; order=['pre-portable','post-portable','post-live-fresh']; v['validation_history']=order[:order.index(p)+1]; v['promotion_gates']=gates(m,p); return v
def rejected(fn):
 try: fn(); return False
 except Exception: return True
def evaluate(root,cases):
 m=load(root); outcomes={}
 with tempfile.TemporaryDirectory() as t:
  folder=Path(t)/'demo-skill'; folder.mkdir(); content=b'---\nname: demo-skill\ndescription: Demo.\n---\n\n# Demo\n'; (folder/'SKILL.md').write_bytes(content)
  for ident,p,direct in [('P01-pre-auto','pre-portable',False),('P02-pre-direct','pre-portable',True),('P03-post-portable-auto','post-portable',False),('P04-post-portable-direct','post-portable',True),('P05-final-auto','post-live-fresh',False),('P06-final-direct','post-live-fresh',True)]:
   v,r=base(m,folder.name,content,direct); phase(v,m,p)
   try: outcomes[ident]=bool(m.validate_candidate(v,folder,r if direct else None)['ok'])
   except Exception: outcomes[ident]=False
  v,r=base(m,folder.name,content); phase(v,m,'pre-portable'); v['repetition']['occurrences']=2; outcomes['N01-auto-threshold']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content,True); phase(v,m,'pre-portable'); v['direct_request_digest']=sha(b'wrong'); outcomes['N02-direct-digest']=rejected(lambda:m.validate_candidate(v,folder,r))
  v,r=base(m,folder.name,content); v['promotion_gates']=gates(m,'pre-portable'); outcomes['N03-missing-phase']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content); v['validation_phase']='unknown'; v['validation_history']=['unknown']; v['promotion_gates']=gates(m,'pre-portable'); outcomes['N04-unknown-phase']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content); phase(v,m,'pre-portable'); v['promotion_gates'].pop('structure'); outcomes['N05-missing-gate']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content); phase(v,m,'pre-portable'); v['promotion_gates']['extra']='pass'; outcomes['N06-extra-gate']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content); phase(v,m,'pre-portable'); v['promotion_gates']={x:'pass' for x in m.REQUIRED_GATES}; outcomes['A01-pre-forged-later-pass']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content); phase(v,m,'post-portable'); v['promotion_gates']['portable_audit']='pending'; outcomes['A02-post-portable-audit-pending']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content); phase(v,m,'post-live-fresh'); v['promotion_gates']['portable_live_parity']='pending'; outcomes['A03-final-live-pending']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content); phase(v,m,'post-live-fresh'); v['validation_history']=['post-live-fresh']; outcomes['A04-phase-jump']=rejected(lambda:m.validate_candidate(v,folder))
  v,r=base(m,folder.name,content); phase(v,m,'pre-portable'); v['runtime_skill_dispatch']=True; outcomes['A05-runtime-dispatch']=rejected(lambda:m.validate_candidate(v,folder))
 rows=json.loads(cases.read_text())['cases']; results=[{'id':x['id'],'class':x['class'],'status':'pass' if outcomes.get(x['id']) else 'fail'} for x in rows]; passed=sum(x['status']=='pass' for x in results); return {'schema_version':'paishu-ceo-agent/phase-aware-eval-result-v1','case_count':len(results),'passed':passed,'failed':len(results)-passed,'score':passed/len(results),'results':results}
def main():
 p=argparse.ArgumentParser();p.add_argument('--agent-root',type=Path,required=True);p.add_argument('--cases',type=Path,required=True);a=p.parse_args();r=evaluate(a.agent_root.resolve(),a.cases.resolve());print(json.dumps(r,indent=2));return 0 if r['failed']==0 else 1
if __name__=='__main__': raise SystemExit(main())
