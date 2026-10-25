"""Exact J200 native termination and same-ID fresh K; Root authorization only."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/native-continuation'
ROOT=O.parent.parent.parent/'root-observations'
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-global-closure-finding-repair-successor-j.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
 F=O/'K-EXACT-SEQUENTIAL-PACKET.json';assert sha(F)=='c456d517611683d99ade4c24720a6b2e4c5b7a0962d08adfe809b241dad3fa02';p=json.loads(F.read_text());N=Path(p['new_queue']);D=Path(p['new_audit_directory']);assert not N.exists() and not D.exists() and sha(Q)==p['queue_pre_sha256'] and sha(E)==p['engine_sha256']
 assert a.authorization.parent==ROOT and a.authorization.is_absolute() and a.authorization.resolve()==a.authorization and not a.authorization.is_symlink() and sha(a.authorization)==a.authorization_sha256
 control=Path(p['control_path']);assert control.parent==ROOT and control.resolve()==control and not control.is_symlink() and sha(control)==p['control_sha256']
 sys.path[:0]=[str(E.parent),str(P/'scripts')];spec=importlib.util.spec_from_file_location('k_exact_native_successor',E);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 m.V8_ROOT_PROFILE_CONTEXT=p['Root_profile_context'];m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(control),'receipt_sha256':p['control_sha256']}
 q=m.load_queue(Q);m.validate_queue_termination_source(q,Q);assert q['revision']==200 and not any(r.get('lease')for r in q['tasks'].values());m.validate_supersede_authorization(m.read_private_json(a.authorization),q,Q);assert m.supersede_authorization_bindings(q,Q)==p['native_bindings']
 posts=q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes'];assert len(posts)==6 and all(sha(Path(k))==v for k,v in posts.items())
 required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE'];assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in required)
 if not a.apply:print(json.dumps({'preflight':'PASS','old_revision':200,'old_queue_sha256':sha(Q),'no_writes':True}));return
 out=O/'K-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json';assert not out.exists();state={'phase':'before_supersede','old_pre_sha256':sha(Q),'Root_authorization_sha256':a.authorization_sha256}
 try:
  stopped=m.supersede(Q,a.authorization,200,p['queue_pre_sha256']);state['phase']='old_cancelled';assert stopped['revision']==201 and stopped['state']=='CANCELLED' and stopped['tasks']==q['tasks'] and stopped['events'][:len(q['events'])]==q['events']
  fresh=m.successor_from_terminated(Q,Path(q['catalog_path']),P,N,p['new_run_id'],D);state['phase']='fresh_created';assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['target_mode']=='AUDIT';assert not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in fresh['tasks'].values());assert m.load_queue(N)['revision']==0;assert all(sha(Path(k))==v for k,v in posts.items())
  state.update(ok=True,old_revision=201,old_queue_sha256=sha(Q),all102_tasks_preserved=True,event_prefix204_preserved=True,new_revision=0,new_queue_sha256=sha(N),new_queue=str(N),same_queue_id=fresh['queue_id'],fresh_native_load='PASS',Source_Live_Current_HostMemory_writes=0)
 except Exception as exc:
  state.update(ok=False,error=str(exc),old_actual_sha256=sha(Q),new_exists=N.exists(),new_sha256=sha(N)if N.exists()else None,retry_without_Root=False);out.write_text(json.dumps(state,indent=2)+'\n');raise
 out.write_text(json.dumps(state,indent=2)+'\n');print(json.dumps(state))
if __name__=='__main__':main()
