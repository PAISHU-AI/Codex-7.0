"""Normal native sequential successor; preserves all old terminal records."""
import argparse,hashlib,importlib.util,json,sys,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D=Path(__file__).resolve().parent
R=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');v=ap.parse_args()
 decision=R/'ROOT-SCRIPT2-NATIVE-N-AND-SOURCE2-EXACT-AUTHORIZATION.json';assert sha(decision)=='9fb14b3e2e042a40d1e1c57a526f444db3cbbc9ebf6c811727e30e64740c83a3';a=json.loads(decision.read_text());assert a['approved'] is True
 assert v.authorization.parent==R and not v.authorization.is_symlink() and stat.S_IMODE(v.authorization.stat().st_mode)==0o600 and sha(v.authorization)==v.authorization_sha256
 control=Path(a['historical_control']['path']);assert sha(control)==a['historical_control']['sha256'] and stat.S_IMODE(control.stat().st_mode)==0o600
 Q=Path(a['old_queue_path']);N=Path(a['new_queue_path']);A=Path(a['new_audit_directory']);E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';assert sha(E)=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
 sys.path[:0]=[str(E.parent),str(P/'scripts')];spec=importlib.util.spec_from_file_location('n_exact_boundary_sdk',E);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 m.V8_ROOT_PROFILE_CONTEXT=a['v8_root_profile_context'];m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(control),'receipt_sha256':sha(control)}
 assert sha(Q)==a['old_queue_pre_sha256'] and not N.exists() and not A.exists() and m.AUDIT_DIR.fullmatch(A.name)
 q=m.read_json(Q);m.validate_queue_termination_source(q,Q);assert q['revision']==200 and q['state']=='PARTIAL' and len(q['tasks'])==102 and not any(r.get('lease') for r in q['tasks'].values());m.validate_supersede_authorization(m.read_private_json(v.authorization),q,Q)
 protected=json.loads((D.parent/'supported-remainder-20261005/completed-m-record/EXACT-PLAN-v2.json').read_text())['protected_readset'];protected=[r for r in protected if r['path']!=str(Q)]
 def watches():
  for r in protected:assert sha(Path(r['path']))==r['sha256']
  for r in a['source_targets']:assert sha(Path(r['path']))==r['pre_sha256'] and sha(Path(r['candidate_path']))==r['post_sha256'] and stat.S_IMODE(Path(r['path']).stat().st_mode)==r['mode']
 watches()
 if not v.apply:print(json.dumps(dict(preflight='PASS',revision=200,old_queue_sha256=sha(Q),native_authorization_sha256=v.authorization_sha256,no_writes=True)));return
 receipt=D/'N-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json';assert not receipt.exists();out=dict(phase='before_supersede',Root_decision_sha256=sha(decision),native_authorization_sha256=v.authorization_sha256)
 try:
  stopped=m.supersede(Q,v.authorization,200,a['old_queue_pre_sha256']);out['phase']='old_cancelled';assert stopped['revision']==201 and stopped['tasks']==q['tasks'] and stopped['events'][:len(q['events'])]==q['events'] and stopped['stage_history'][:len(q['stage_history'])]==q['stage_history']
  fresh=m.successor_from_terminated(Q,Path(q['catalog_path']),P,N,a['new_run_id'],A);out['phase']='new_created';assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['target_mode']=='AUDIT' and not any(r.get('lease') or r.get('approval') or r.get('result') or r.get('attempts',0) for r in fresh['tasks'].values());assert m.load_queue(N)['revision']==0;watches()
  out.update(ok=True,old_revision=201,old_queue_sha256=sha(Q),new_revision=0,new_queue_sha256=sha(N),same_queue_id=fresh['queue_id'],all102records_preserved=True,event204prefix_preserved=True,Source_Live_Current_HostMemory_writes=False)
 except BaseException as e:out.update(ok=False,error_type=type(e).__name__,error=str(e),old_actual_sha256=sha(Q),new_exists=N.exists(),new_sha256=sha(N) if N.exists() else None,rollback=False);receipt.write_text(json.dumps(out,indent=2)+'\n');raise
 receipt.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
