"""Exact K200 terminal control and same-ID L, only actual Root credentials consumed."""
import argparse,hashlib,importlib.util,json,sys,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-l'
R=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
F=O/'L-EXACT-SEQUENTIAL-PLAN.json'
PLAN_SHA='6f5278d643322c02d7919529bd8de0e419175a3d4d7a8e2362258cf4c3b27461'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def root_credential(path,digest):
 assert path.is_absolute() and path.parent==R and path.resolve()==path and not path.is_symlink()
 assert stat.S_ISREG(path.lstat().st_mode) and stat.S_IMODE(path.lstat().st_mode)==0o600 and sha(path)==digest
 return path

def watches(p):
 for r in p['protected_current6']+p['protected_source_files']:
  q=Path(r['path']);assert not q.is_symlink() and stat.S_ISREG(q.lstat().st_mode)
  assert sha(q)==r['sha256'] and stat.S_IMODE(q.lstat().st_mode)==int(r['mode'],8)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--control',type=Path,required=True);ap.add_argument('--control-sha256',required=True);ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
 assert sha(F)==PLAN_SHA;p=json.loads(F.read_text());Q=Path(p['old_queue']);N=Path(p['new_queue']);D=Path(p['new_audit_directory']);E=Path(p['engine_path'])
 assert Q.resolve()==Q and not Q.is_symlink() and sha(Q)==p['queue_pre_sha256'] and sha(E)==p['engine_sha256'] and not N.exists() and not D.exists()
 assert str(a.control)==p['control_expected_path'];root_credential(a.control,a.control_sha256);root_credential(a.authorization,a.authorization_sha256);watches(p)
 sys.path[:0]=[str(E.parent),str(P/'scripts')];spec=importlib.util.spec_from_file_location('l_exact_native_successor',E);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 m.V8_ROOT_PROFILE_CONTEXT=p['Root_profile_context'];m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(a.control),'receipt_sha256':a.control_sha256}
 q=m.load_queue(Q);m.validate_queue_termination_source(q,Q);assert q['revision']==200 and not any(r.get('lease')for r in q['tasks'].values())
 m.validate_supersede_authorization(m.read_private_json(a.authorization),q,Q)
 required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE'];assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in required)
 if not a.apply:
  print(json.dumps({'preflight':'PASS','old_revision':200,'old_sha256':sha(Q),'native_bindings':m.supersede_authorization_bindings(q,Q),'no_writes':True}));return
 out=O/'L-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json';assert not out.exists();s={'phase':'before_supersede','old_pre_sha256':sha(Q),'Root_authorization_sha256':a.authorization_sha256,'Root_control_sha256':a.control_sha256}
 try:
  stopped=m.supersede(Q,a.authorization,200,p['queue_pre_sha256']);s['phase']='old_cancelled';assert stopped['revision']==201 and stopped['state']=='CANCELLED' and stopped['tasks']==q['tasks'] and stopped['events'][:len(q['events'])]==q['events']
  fresh=m.successor_from_terminated(Q,Path(q['catalog_path']),P,N,p['new_run_id'],D);s['phase']='fresh_created';assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['target_mode']=='AUDIT';assert not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in fresh['tasks'].values());assert m.load_queue(N)['revision']==0;watches(p)
  s.update(ok=True,old_revision=201,old_queue_sha256=sha(Q),all102_tasks_preserved=True,event_prefix204_preserved=True,new_revision=0,new_queue_sha256=sha(N),new_queue=str(N),same_queue_id=fresh['queue_id'],fresh_native_load='PASS',Source_Live_Current_HostMemory_writes=0)
 except Exception as exc:
  s.update(ok=False,error_type=type(exc).__name__,error=str(exc),old_actual_sha256=sha(Q),new_exists=N.exists(),new_sha256=sha(N)if N.exists()else None,retry_without_Root=False);out.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n');raise
 out.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n');print(json.dumps(s,ensure_ascii=False))
if __name__=='__main__':main()
