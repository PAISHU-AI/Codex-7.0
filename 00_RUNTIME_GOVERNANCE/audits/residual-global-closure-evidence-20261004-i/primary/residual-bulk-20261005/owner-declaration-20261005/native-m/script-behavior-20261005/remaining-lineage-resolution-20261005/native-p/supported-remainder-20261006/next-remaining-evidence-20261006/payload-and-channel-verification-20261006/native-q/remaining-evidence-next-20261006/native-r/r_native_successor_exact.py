"""Supported exact Q200->Q201 termination and same-ID fresh R0 only."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');D=Path(__file__).resolve().parent
R=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--authorization',type=Path,required=True);a.add_argument('--authorization-sha256',required=True);a.add_argument('--historical-control',type=Path,required=True);a.add_argument('--historical-control-sha256',required=True);a.add_argument('--apply',action='store_true');args=a.parse_args()
f=D/'Q200-TO-R0-EXACT-BOUNDARY-PLAN.json';assert sha(f)=='3016e6a1ded2a6855080cbd0a5b873e15fdc0e3046e71f198631dd9486d916a4';plan=json.loads(f.read_text())
for p,h in [(args.authorization,args.authorization_sha256),(args.historical_control,args.historical_control_sha256)]:assert p.parent==R and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o600 and sha(p)==h
assert sha(Path(plan['prior_terminal_acceptance_path']))==plan['prior_terminal_acceptance_sha256']
assert sha(Path(plan['source_candidate_plan_path']))==plan['source_candidate_plan_sha256']
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';assert sha(E)=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('r_exact_native_sdk',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT=plan['v8_root_profile_context'];m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(args.historical_control),'receipt_sha256':args.historical_control_sha256}
Q,N,A=map(Path,[plan['old_queue_path'],plan['new_queue_path'],plan['new_audit_directory']]);assert sha(Q)==plan['old_queue_pre_sha256'] and not N.exists() and not A.exists() and m.AUDIT_DIR.fullmatch(A.name)
q=m.read_json(Q);m.validate_queue_termination_source(q,Q);assert q['revision']==200 and q['state']=='PARTIAL' and len(q['tasks'])==102 and q['tasks']['VERIFY-RELEASE']['status']=='SUCCEEDED' and q['tasks']['VERIFY-RELEASE']['attempts']==1 and not any(r.get('lease')for r in q['tasks'].values())
for k,key in [('tasks','old_task_records_sha256'),('events','old_events_sha256'),('stage_history','old_stages_sha256')]:assert m.sha256_bytes(m.canonical_json(q[k]))==plan[key]
m.validate_supersede_authorization(m.read_private_json(args.authorization),q,Q)
def watches():
 for target in plan['source_absence_guards']:assert not Path(target).exists() and not Path(target).is_symlink()
 for row in plan['source_guard_rows']:
  p=Path(row['path']);assert not p.is_symlink() and sha(p)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode']
 for path,h in plan['current6_protected'].items():assert sha(Path(path))==h
watches()
if not args.apply:print(json.dumps({'preflight':'PASS','revision':200,'old_Release_succeeded_attempt1_preserved':True,'writes':0}));raise SystemExit(0)
f=D/'R-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json';assert not f.exists();v={'phase':'before_supersede','native_authorization_sha256':args.authorization_sha256,'historical_control_sha256':args.historical_control_sha256}
try:
 stopped=m.supersede(Q,args.authorization,200,plan['old_queue_pre_sha256']);v['phase']='old_cancelled';assert stopped['revision']==201 and stopped['tasks']==q['tasks'] and stopped['events'][:len(q['events'])]==q['events'] and stopped['stage_history'][:len(q['stage_history'])]==q['stage_history']
 fresh=m.successor_from_terminated(Q,Path(q['catalog_path']),P,N,plan['new_run_id'],A);v['phase']='new_created';assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['target_mode']=='AUDIT' and not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in fresh['tasks'].values());assert m.load_queue(N)['revision']==0;watches();v.update(ok=True,old_revision=201,old_queue_sha256=sha(Q),new_revision=0,new_queue_sha256=sha(N),same_queue_id=fresh['queue_id'],all102records_preserved=True,event204prefix_preserved=True,Source_Live_Current_HostMemory_writes=False)
except BaseException as e:
 v.update(ok=False,error_type=type(e).__name__,error=str(e),old_actual_sha256=sha(Q),new_exists=N.exists(),new_sha256=sha(N)if N.exists()else None,rollback=False);f.write_text(json.dumps(v,indent=2)+'\n');raise
f.write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v))
