"""One sequential stock successor; reviewed Source4, prospective14/6 guarded."""
import argparse,hashlib,json,runpy,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'CURRENT-NATIVE-EXACT20-LIFECYCLE-PLAN.json'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(PLAN)=='a1f726103cfe6a264c824b26288a0e297aaa9a4cbd1b4bc353b9c7b807d5bd1f'
x=json.loads(PLAN.read_text());l=x['native_lineage'];old=Path(l['old_queue']['path']);project=old.parents[2]
a=argparse.ArgumentParser();a.add_argument('--operation',choices=['review','supersede','successor'],default='review');a.add_argument('--root-approval');a.add_argument('--root-approval-sha256');a.add_argument('--native-authorization');a.add_argument('--native-authorization-sha256');a.add_argument('--expected-caller-sha256');args=a.parse_args()
for row in x['Source4_actualpost']:
 f=Path(row['target']);assert f.is_file() and not f.is_symlink() and H(f)==row['post_sha256'] and stat.S_IMODE(f.stat().st_mode)==row['mode']
for row in x['Source14_prospective']+x['Current6_prospective']:
 f=Path(row['path']);expected=row.get('pre_sha256',row.get('sha256'));mode=row.get('pre_mode',row.get('mode'));assert f.is_file() and not f.is_symlink() and H(f)==expected and stat.S_IMODE(f.stat().st_mode)==mode
for key in ('new_queue_path','new_pre_audit_directory','new_post_audit_directory'):assert not Path(l[key]).exists()
# This V8 context is only for strict immutable old199/terminal200 historical reads.
n=runpy.run_path(str(project/'00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/rights-bulk-resume-04/NATIVE-TRUSTED-V8.py'));e=n['engine'];q=e.load_queue(old)
assert e.engine_sha256()==x['unchanged_engine']
if args.operation=='review':
 assert q['revision']==199 and q['state']=='PARTIAL' and q['current_stage']=='CLOSEOUT' and H(old)==l['old_queue']['sha256'];e.validate_queue_termination_source(q,old)
 print(json.dumps({'review_pass':True,'revision':q['revision'],'Queue_sha256':H(old),'writes':0}));raise SystemExit(0)
assert args.expected_caller_sha256==H(Path(__file__))
rp=Path(args.root_approval);np=Path(args.native_authorization)
for f,h in [(rp,args.root_approval_sha256),(np,args.native_authorization_sha256)]:assert f.is_file() and not f.is_symlink() and stat.S_IMODE(f.stat().st_mode)==0o600 and H(f)==h
root=json.loads(rp.read_text());auth=json.loads(np.read_text());assert root['approved'] is True and root['plan_sha256']==H(PLAN) and root['lineage_caller_sha256']==H(Path(__file__)) and root['new_queue_path']==l['new_queue_path']
proof=Path(l['old199_immutable_proof'])
if args.operation=='supersede':
 assert q['revision']==199 and H(old)==l['old_queue']['sha256'];e.validate_supersede_authorization(auth,q,old)
 with proof.open('xb') as f:f.write(old.read_bytes())
 proof.chmod(0o600);assert H(proof)==l['old_queue']['sha256']
 result=e.supersede(old,np,199,l['old_queue']['sha256']);assert result['revision']==200 and result['state']=='CANCELLED' and result['tasks']==q['tasks'] and result['events'][:-1]==q['events']
else:
 assert proof.is_file() and not proof.is_symlink() and H(proof)==l['old_queue']['sha256'];original=json.loads(proof.read_text());e.validate_queue_termination_source(q,old)
 assert q['revision']==200 and q['state']=='CANCELLED' and q['termination']['authorization_sha256']==args.native_authorization_sha256
 assert q['tasks']==original['tasks'] and q['events'][:-1]==original['events']
 result=e.successor_from_terminated(old,Path(q['catalog_path']),project,Path(l['new_queue_path']),l['new_run_id'],Path(l['new_pre_audit_directory']))
 assert result['revision']==0 and result['queue_id']==original['queue_id'];e.load_queue(Path(l['new_queue_path']))
print(json.dumps({'operation':args.operation,'revision':result['revision'],'state':result['state'],'Queue_sha256':H(old if args.operation=='supersede' else Path(l['new_queue_path'])),'Source_Live_Current_HostMemory_writes':0}))
