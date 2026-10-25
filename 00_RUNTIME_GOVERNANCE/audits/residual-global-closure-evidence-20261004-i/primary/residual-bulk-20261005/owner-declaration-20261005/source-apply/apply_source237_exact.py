"""Serial Source-only exact237 using the previously accepted nofollow FD/CAS primitive."""
import argparse,hashlib,importlib.util,json,sys,collections
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005'
A=O/'source-apply';R=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations';F=A/'SOURCE237-EXACT-APPLY-PLAN.json';PS='aff0e5d2ea2afff28fd1e125c3494ae80e81238fd90d60dfc3066ae849b01f7c'
def rawsha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');a=ap.parse_args();published=[];rows=[];h=None
 assert rawsha(F)==PS;p=json.loads(F.read_text());HP=Path(p['FD_CAS_helper_path']);assert rawsha(HP)==p['FD_CAS_helper_sha256'];spec=importlib.util.spec_from_file_location('source237_fd_cas',HP);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 try:
  authpath=R/'ROOT-OWNER-L0-NATIVE-ACCEPTANCE-AND-SOURCE236-AUTHORIZATION.json';testpath=R/'ROOT-OWNER-CANONICAL-TEST1-AUTHORIZATION.json';assert h.sha(authpath)==p['root236_authorization_sha256'] and h.state(authpath)['mode']==0o600;assert h.sha(testpath)==p['root_test1_authorization_sha256'] and h.state(testpath)['mode']==0o600
  auth=json.loads(authpath.read_bytes());assert auth['decision']=='approved' and auth['exact_source_target_count']==236 and auth['Source_apply_only'] is True and auth['source_plan_hashes']==p['endorsed236_source_plan_hashes'];rows=p['targets'];assert len(rows)==237 and len({r['target_path']for r in rows})==237
  q=Path(p['new_queue_path']);old=Path(p['old_queue_path']);assert h.sha(q)==p['new_queue_sha256'] and h.sha(old)==p['old_queue_sha256'];qj=json.loads(q.read_bytes());assert qj['revision']==0 and not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in qj['tasks'].values())
  def watches():
   assert h.sha(q)==p['new_queue_sha256'] and h.sha(old)==p['old_queue_sha256']
   for r in p['original_SKILL_materials']+p['retained_legal_files']+p['Current6']:
    s=h.state(Path(r['path']));assert s['sha256']==r['sha256'] and s['mode']==int(r['mode'],8)
  watches();payloads=[];allowed=[P/'portable-runtime/.codex/skills',P/'scripts',P/'00_RUNTIME_GOVERNANCE/manifests',P/'tests']
  for r in rows:
   t=Path(r['target_path']);cp=Path(r['candidate_path']);assert any(t.is_relative_to(z)for z in allowed) and cp.is_relative_to(O);h.guard(t);h.guard(cp);assert t.parent.is_dir();s=h.state(t);assert(None if s is None else s['sha256'])==r['pre_sha256'];assert s is None or s['mode']==int(r['expected_mode'],8);assert bool(s is None)==r['expected_absent'];data=cp.read_bytes();assert h.digest(data)==r['post_sha256'];payloads.append((r,t,data))
  if not a.apply:print(json.dumps({'preflight':'PASS','targets':237,'declared_owner_count':227,'new_queue_revision':0,'no_writes':True}));return
  receipt=A/'SOURCE237-ACTUAL-CAS-RECEIPT.json';fail=A/'SOURCE237-PARTIAL-FAILURE.json';assert not receipt.exists() and not fail.exists()
  for r,t,data in payloads:h.publish(r,t,data,published)
  watches();posts=[{'path':str(t),**h.state(t)}for _,t,_ in payloads];assert all(x['sha256']==r['post_sha256'] and x['mode']==int(r['expected_mode'],8)for(r,_,_),x in zip(payloads,posts))
  review=json.loads((P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json').read_bytes());counts=dict(collections.Counter(r['redistribution_status']for r in review['records']));assert counts==p['license_counts_unchanged'] and len(review['records'])==338 and sum(r.get('ownership_review_status')=='reviewed_user_declaration'for r in review['records'])==227
  v={'ok':True,'phase':'Source237_applied','plan_sha256':PS,'caller_sha256':h.sha(Path(__file__)),'root236_authorization_sha256':h.sha(authpath),'root_test1_authorization_sha256':h.sha(testpath),'targets':posts,'published':published,'new_directories':[],'original227_materials_and32_LICENSE_unchanged':True,'counts':counts,'declared_owner_count':227,'new_queue_sha256':h.sha(q),'old_queue_sha256':h.sha(old),'Home_Live_Current_Queue_HostMemory_writes':0,'independent_historical_authorship':False,'third_party_rights_transfer':False,'public_redistribution_grant':False,'prior_policy_snapshot_live_current_source_windows_stale_after_Source':True};receipt.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps(v,ensure_ascii=False))
 except BaseException as e:
  obs=[]
  for path in published:
   try:obs.append({'path':path,'state':h.state(Path(path))})
   except BaseException as probe:obs.append({'path':path,'probe_error':type(probe).__name__})
  v={'ok':False,'status':'partial_Source_failure'if published else'preflight_failure_zero_Source_writes','error_type':type(e).__name__,'error':str(e),'published':published,'observed':obs,'rollback_or_backup':False,'Home_Live_Current_Queue_HostMemory_writes':0};fail=A/'SOURCE237-PARTIAL-FAILURE.json';assert not fail.exists();fail.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps(v,ensure_ascii=False),file=sys.stderr);raise
if __name__=='__main__':main()
