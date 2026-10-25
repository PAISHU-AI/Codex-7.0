"""Supported fresh successor from existing K201; never supersedes again."""
import argparse,hashlib,importlib.util,json,sys,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-l'
F=O/'L-CREATE-FROM-TERMINAL-EXACT-PLAN.json'
PS='0bc7fb281a64397d2317fc3dccb847a247580248b47195857eba4a75be92e113'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_files(p):
 for r in p['protected_current6']+p['protected_source_files']:
  q=Path(r['path']);assert q.resolve()==q and not q.is_symlink() and stat.S_ISREG(q.lstat().st_mode)
  assert sha(q)==r['sha256'] and stat.S_IMODE(q.lstat().st_mode)==int(r['mode'],8)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');a=ap.parse_args();assert sha(F)==PS;p=json.loads(F.read_text());Q=Path(p['old_queue']);N=Path(p['new_queue']);D=Path(p['new_audit_directory']);E=Path(p['engine_path']);C=Path(p['control_expected_path']);assert sha(Q)==p['queue_pre_sha256'] and sha(E)==p['engine_sha256'];assert not N.exists() and not D.exists() and N.is_absolute() and D.is_absolute();assert C.resolve()==C and not C.is_symlink() and stat.S_IMODE(C.lstat().st_mode)==0o600 and sha(C)==p['control_sha256'];check_files(p)
 sys.path[:0]=[str(E.parent),str(P/'scripts')];spec=importlib.util.spec_from_file_location('l_create_supported_terminal',E);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);m.V8_ROOT_PROFILE_CONTEXT=p['Root_profile_context'];m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(C),'receipt_sha256':p['control_sha256']}
 assert m.AUDIT_DIR.fullmatch(D.name);q=m.read_json(Q);m.validate_queue_termination_source(q,Q);assert q['revision']==201 and q['state']=='CANCELLED' and q['termination']['source_revision']==200 and not any(r.get('lease')for r in q['tasks'].values());assert m.sha256_bytes(m.canonical_json(q['tasks']))==p['preserve_tasks_sha256'];assert m.sha256_bytes(m.canonical_json(q['events'][:204]))==p['preserve_event_prefix_sha256']
 if not a.apply:print(json.dumps({'preflight':'PASS','old_revision':201,'old_sha256':sha(Q),'canonical_audit_name_valid':True,'supersede_called':False,'no_writes':True}));return
 out=O/'L-CREATE-FROM-TERMINAL-ACTUAL-RECEIPT.json';assert not out.exists();s={'phase':'before_successor','old_pre_sha256':sha(Q),'plan_sha256':PS,'supersede_called':False}
 try:
  fresh=m.successor_from_terminated(Q,Path(q['catalog_path']),P,N,p['new_run_id'],D);s['phase']='fresh_created';assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['target_mode']=='AUDIT';assert not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in fresh['tasks'].values());assert m.load_queue(N)['revision']==0;assert sha(Q)==p['queue_pre_sha256'];check_files(p)
  s.update(ok=True,old_revision=201,old_queue_sha256=sha(Q),all102_tasks_preserved=True,event_prefix204_preserved=True,new_revision=0,new_queue_sha256=sha(N),new_queue=str(N),same_queue_id=fresh['queue_id'],fresh_native_load='PASS',Source_Live_Current_HostMemory_writes=0)
 except Exception as exc:
  s.update(ok=False,error_type=type(exc).__name__,error=str(exc),old_actual_sha256=sha(Q),new_exists=N.exists(),new_sha256=sha(N)if N.exists()else None,retry_without_Root=False);out.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n');raise
 out.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n');print(json.dumps(s,ensure_ascii=False))
if __name__=='__main__':main()
