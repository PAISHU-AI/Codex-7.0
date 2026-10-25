"""Stock sole successor before Source promotion; default review writes nothing."""
import argparse,hashlib,json,runpy,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'SOURCE29-LIVE29-CURRENT6-PROMOTION-PLAN.json'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(PLAN)=='8c30d26ab1306c49570ac6b3c94e7ef187f5a805d2ff47ed18e71c3be597d997'
x=json.loads(PLAN.read_text());l=x['lineage'];old=Path(l['old_path']);PROJECT=old.parents[2]
p=argparse.ArgumentParser();p.add_argument('--operation',choices=['review','supersede','successor'],default='review');p.add_argument('--root-approval');p.add_argument('--root-approval-sha256');p.add_argument('--native-authorization');p.add_argument('--native-authorization-sha256');p.add_argument('--expected-caller-sha256');args=p.parse_args()
for row in x['Source29']:
 f=Path(row['target_path']);assert not f.is_symlink()
 assert ('missing' if not f.exists() else H(f))==row['source_pre_sha256']
for key in ('new_path','new_audit_path','new_post_audit_path'):assert not Path(l[key]).exists()
n=runpy.run_path(str(PROJECT/'00_RUNTIME_GOVERNANCE/audits/four-residual-resolution-20261002/NATIVE-TRUSTED-V8.py'));e=n['engine'];q=e.load_queue(old)
history=HERE/'root-observations/QUEUE199-HISTORY-DIGEST.json'
assert H(history)=='572fb38598f97e42b44929226a653210d85fede488e58ae35f1e202323a19aa8'
canon=lambda value:hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
TASKS_SHA='a93f06508e4f82447537fa289a820fe2b3db0aa27b89dbdd17a44bcaa8b78387'
EVENTS_SHA='f68916d4e410b5a5d49b231095010b7cf1565cfcc9de054586dcfe0c6618f357'
if args.operation=='review':
 assert q['revision']==199 and q['state']=='PARTIAL' and q['current_stage']=='CLOSEOUT' and H(old)==l['pre_sha256']
 binding=e.supersede_authorization_bindings(q,old)
 print(json.dumps({'review_pass':True,'writes':0,'supersede_bindings':binding},ensure_ascii=False));raise SystemExit(0)
assert args.expected_caller_sha256==H(Path(__file__))
rp=Path(args.root_approval);ap=Path(args.native_authorization)
for f,h in [(rp,args.root_approval_sha256),(ap,args.native_authorization_sha256)]:assert f.is_file() and not f.is_symlink() and stat.S_IMODE(f.stat().st_mode)==0o600 and H(f)==h
root=json.loads(rp.read_text());auth=json.loads(ap.read_text())
assert root['approved'] is True and root['plan_sha256']==H(PLAN) and root['caller_sha256']==H(Path(__file__)) and root['new_queue_path']==l['new_path']
if args.operation=='supersede':
 assert q['revision']==199 and H(old)==l['pre_sha256'];e.validate_supersede_authorization(auth,q,old)
 assert canon(q['tasks'])==TASKS_SHA and canon(q['events'])==EVENTS_SHA
 result=e.supersede(old,ap,199,l['pre_sha256']);print(json.dumps({'operation':'supersede','revision':result['revision'],'state':result['state'],'sha256':H(old)}),flush=True)
 assert result['revision']==200 and result['state']=='CANCELLED' and result['tasks']==q['tasks'] and result['events'][:-1]==q['events']
else:
 e.validate_queue_termination_source(q,old)
 assert root['history_receipt_sha256']==H(history)
 assert root['preserved_tasks_sha256']==TASKS_SHA and root['preserved_events_sha256']==EVENTS_SHA
 assert q['revision']==200 and q['state']=='CANCELLED' and q['termination']['authorization_sha256']==args.native_authorization_sha256
 assert canon(q['tasks'])==TASKS_SHA and canon(q['events'][:-1])==EVENTS_SHA
 result=e.successor_from_terminated(old,Path(q['catalog_path']),PROJECT,Path(l['new_path']),l['new_run_id'],Path(l['new_audit_path']))
 print(json.dumps({'operation':'successor','revision':result['revision'],'state':result['state'],'sha256':H(Path(l['new_path']))}),flush=True)
 assert result['revision']==0 and result['queue_id']==l['queue_id'];e.load_queue(Path(l['new_path']))
