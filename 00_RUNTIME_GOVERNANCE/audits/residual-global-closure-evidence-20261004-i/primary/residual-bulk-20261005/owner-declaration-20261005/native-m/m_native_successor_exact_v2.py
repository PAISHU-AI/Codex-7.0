"""Preserve L Source953 manual failure and create fresh same-ID M through supported APIs."""
import argparse,hashlib,importlib.util,json,sys,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m';R=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations';F=O/'M-EXACT-NATIVE-SEQUENTIAL-PLAN.json';PS='805a5d97eb8fc71e6b23b1185c4f40d438149de07e356065ebe94b12245d4da3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def watches(p):
 for r in p['protected_files']:
  f=Path(r['path']);assert f.resolve()==f and not f.is_symlink()and stat.S_ISREG(f.lstat().st_mode);assert sha(f)==r['sha256']and stat.S_IMODE(f.lstat().st_mode)==int(r['mode'],8)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();assert sha(F)==PS;p=json.loads(F.read_text());Q=Path(p['old_queue_path']);N=Path(p['new_queue_path']);D=Path(p['new_audit_directory']);E=Path(p['engine_path']);assert sha(Q)==p['old_queue_sha256']and sha(E)==p['engine_sha256']and not N.exists()and not D.exists();assert a.authorization.is_absolute()and a.authorization.parent==R and a.authorization.resolve()==a.authorization and not a.authorization.is_symlink()and stat.S_IMODE(a.authorization.lstat().st_mode)==0o600 and sha(a.authorization)==a.authorization_sha256;watches(p)
 sys.path[:0]=[str(E.parent),str(P/'scripts')];sp=importlib.util.spec_from_file_location('m_exact_supported_successor',E);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m);m.V8_ROOT_PROFILE_CONTEXT=p['Root_profile_context'];assert D.is_absolute()and m.AUDIT_DIR.fullmatch(D.name);q=m.load_queue(Q);m.validate_queue_termination_source(q,Q);assert q['revision']==2 and q['tasks']['STATUS-AGENT-INTEGRITY']['status']=='MANUAL_CHECK' and q['tasks']['STATUS-AGENT-INTEGRITY']['attempts']==1 and not any(r.get('lease')for r in q['tasks'].values());assert m.sha256_bytes(m.canonical_json(q['tasks']))==p['old_tasks_sha256'] and m.sha256_bytes(m.canonical_json(q['events']))==p['old_events_sha256'] and m.sha256_bytes(m.canonical_json(q['stage_history']))==p['old_stage_history_sha256'];assert m.supersede_authorization_bindings(q,Q)==p['native_bindings'];m.validate_supersede_authorization(m.read_private_json(a.authorization),q,Q)
 if not a.apply:print(json.dumps({'preflight':'PASS','old_revision':2,'old_sha256':sha(Q),'canonical_audit_name_valid':True,'no_writes':True}));return
 out=O/'M-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json';assert not out.exists();s={'phase':'before_supersede','old_pre_sha256':sha(Q),'Root_authorization_sha256':a.authorization_sha256}
 try:
  stopped=m.supersede(Q,a.authorization,2,p['old_queue_sha256']);s['phase']='old_cancelled';assert stopped['revision']==3 and stopped['state']=='CANCELLED'and stopped['events'][:len(q['events'])]==q['events']and stopped['tasks']['STATUS-AGENT-INTEGRITY']==q['tasks']['STATUS-AGENT-INTEGRITY'];assert all(stopped['tasks'][k]==r for k,r in q['tasks'].items()if r['status']in m.TERMINAL)
  fresh=m.successor_from_terminated(Q,Path(q['catalog_path']),P,N,p['new_run_id'],D);s['phase']='fresh_created';assert fresh['queue_id']==q['queue_id']and fresh['revision']==0 and fresh['target_mode']=='AUDIT'and not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in fresh['tasks'].values());assert m.load_queue(N)['revision']==0;watches(p)
  s.update(ok=True,old_revision=3,old_queue_sha256=sha(Q),Source_first_manual_record_preserved=True,event_prefix_preserved=True,new_revision=0,new_queue_sha256=sha(N),new_queue=str(N),same_queue_id=fresh['queue_id'],Source_Live_Current_HostMemory_writes=0)
 except BaseException as e:
  s.update(ok=False,error_type=type(e).__name__,error=str(e),old_actual_sha256=sha(Q),new_exists=N.exists(),new_sha256=sha(N)if N.exists()else None,rollback=False,retry_without_Root=False);out.write_text(json.dumps(s,indent=2)+'\n');raise
 out.write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s))
if __name__=='__main__':main()
