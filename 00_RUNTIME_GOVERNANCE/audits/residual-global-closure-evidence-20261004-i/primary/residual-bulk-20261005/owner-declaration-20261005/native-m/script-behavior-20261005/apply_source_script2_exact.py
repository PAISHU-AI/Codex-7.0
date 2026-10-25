"""Two approved Source replacements using the unchanged accepted FD/CAS primitive."""
import argparse,hashlib,importlib.util,json,sys,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D=Path(__file__).resolve().parent
R=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 ap=argparse.ArgumentParser();ap.add_argument('--native-acceptance',type=Path,required=True);ap.add_argument('--native-acceptance-sha256',required=True);ap.add_argument('--apply',action='store_true');v=ap.parse_args()
 au=R/'ROOT-SCRIPT2-NATIVE-N-AND-SOURCE2-EXACT-AUTHORIZATION.json';assert sha(au)=='9fb14b3e2e042a40d1e1c57a526f444db3cbbc9ebf6c811727e30e64740c83a3' and stat.S_IMODE(au.stat().st_mode)==0o600;auth=json.loads(au.read_text());assert auth['approved'] is True
 assert v.native_acceptance.parent==R and not v.native_acceptance.is_symlink() and sha(v.native_acceptance)==v.native_acceptance_sha256 and stat.S_IMODE(v.native_acceptance.stat().st_mode)==0o600
 plan=D/'SOURCE2-CANDIDATE-PLAN.json';assert sha(plan)==auth['plan_sha256'];pl=json.loads(plan.read_text());assert pl['targets']==auth['source_targets'] and len(pl['targets'])==2
 HP=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/source-aggregate-candidate/apply_source4_exact_guarded_v2.py';assert sha(HP)=='487bc52623a9ca4e84a6e70a01b9ebb270a9dd81919c110ab20b732841a6b65e';sp=importlib.util.spec_from_file_location('script2_pinned_fd_cas',HP);h=importlib.util.module_from_spec(sp);sp.loader.exec_module(h)
 n=D/'N-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json';nr=json.loads(n.read_text());N=Path(auth['new_queue_path']);Q=Path(auth['old_queue_path']);assert sha(N)==nr['new_queue_sha256'] and sha(Q)==nr['old_queue_sha256'];q=json.loads(N.read_text());assert q['revision']==0 and not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in q['tasks'].values())
 watch=json.loads((D.parent/'supported-remainder-20261005/completed-m-record/EXACT-PLAN-v2.json').read_text())['protected_readset'];watch=[r for r in watch if r['path']!=str(Q)]
 def watches():
  assert sha(N)==nr['new_queue_sha256'] and sha(Q)==nr['old_queue_sha256']
  for r in watch:assert sha(Path(r['path']))==r['sha256']
 watches();payloads=[]
 for row in pl['targets']:
  t=Path(row['path']);cp=Path(row['candidate_path']);assert t.parent==P/'scripts' and cp.parent==D;h.guard(t);h.guard(cp);before=h.state(t);assert before['sha256']==row['pre_sha256'] and before['mode']==row['mode'];data=cp.read_bytes();assert h.digest(data)==row['post_sha256'];payloads.append((dict(row,expected_mode=oct(row['mode'])),t,data))
 if not v.apply:print(json.dumps(dict(preflight='PASS',targets=2,Source_writes=False)));return
 receipt=D/'SOURCE2-ACTUAL-CAS-RECEIPT.json';assert not receipt.exists();published=[];failure=None
 try:
  for row,t,data in payloads:h.publish(row,t,data,published)
  watches();posts=[dict(path=str(t),**h.state(t))for _,t,_ in payloads];assert all(x['sha256']==row['post_sha256'] and x['mode']==row['mode']for(row,_,_),x in zip(payloads,posts))
 except BaseException as e:failure=dict(type=type(e).__name__,detail=str(e)[:1024]);posts=[dict(path=str(t),state=h.state(t))for _,t,_ in payloads]
 out=dict(ok=failure is None,plan_sha256=sha(plan),Root_authorization_sha256=sha(au),Root_native_acceptance_sha256=v.native_acceptance_sha256,published_exact_prefix=published,targets=posts,failure=failure,rollback=False,Home_Current_Queue_HostMemory_DB_writes=False,Current_Source_window_stale_after_apply=True);receipt.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()
