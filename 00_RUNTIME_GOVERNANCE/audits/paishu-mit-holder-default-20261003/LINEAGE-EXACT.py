"""Stock same-ID lineage only, with no raw Queue copies. Default review is read-only."""
import argparse,hashlib,json,runpy,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent; PROJECT=HERE.parents[2]
PLAN=HERE/'LINEAGE-PLAN.json'; H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(PLAN)=='c054c570845cb9b9cb2d65f84eb910a71b2a728910a7a90fed5fdb214f5298d4'
v=json.loads(PLAN.read_text()); old=Path(v['old_queue_path'])
p=argparse.ArgumentParser();p.add_argument('--operation',choices=['review','supersede','successor'],default='review');p.add_argument('--root-approval');p.add_argument('--root-approval-sha256');p.add_argument('--native-authorization');p.add_argument('--native-authorization-sha256');p.add_argument('--expected-caller-sha256');a=p.parse_args()
for key in ['new_queue_path','new_audit_path','new_post_audit_path']:assert not Path(v[key]).exists()
source_plan=HERE/'EXACT9-PLAN-V2.json';assert H(source_plan)==v['source_plan_sha256']
for r in json.loads(source_plan.read_text())['target_rows']:
 f=PROJECT/r['target'];assert not f.is_symlink() and H(f)==r['pre_sha256'] and stat.S_IMODE(f.stat().st_mode)==r['mode']
n=runpy.run_path(str(PROJECT/'00_RUNTIME_GOVERNANCE/audits/agent-role-handoff-repair-20261002/NATIVE-TRUSTED-V8.py'));e=n['engine'];q=e.load_queue(old)
C=lambda value:hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
if a.operation=='review':
 assert q['revision']==199 and H(old)==v['old_queue_sha256']
 assert e.supersede_authorization_bindings(q,old)==v['stock_bindings']
 print(json.dumps({'review_pass':True,'revision':199,'assetwrites':0,'queuewrites':0}),flush=True);raise SystemExit(0)
assert a.expected_caller_sha256==H(Path(__file__))
rp=Path(a.root_approval);ap=Path(a.native_authorization)
for f,h in [(rp,a.root_approval_sha256),(ap,a.native_authorization_sha256)]:
 assert f.is_file() and not f.is_symlink() and stat.S_IMODE(f.stat().st_mode)==0o600 and H(f)==h
au=json.loads(rp.read_text());auth=json.loads(ap.read_text())
assert au['approved'] is True and au['plan_sha256']==H(PLAN) and au['caller_sha256']==H(Path(__file__)) and au['new_queue_path']==v['new_queue_path']
if a.operation=='supersede':
 assert q['revision']==199 and H(old)==v['old_queue_sha256']
 assert C(q['tasks'])==v['preserved_tasks_sha256'] and C(q['events'])==v['preserved_events_sha256']
 e.validate_supersede_authorization(auth,q,old)
 out=e.supersede(old,ap,199,v['old_queue_sha256'])
 print(json.dumps({'operation':'supersede','revision':out['revision'],'state':out['state'],'sha256':H(old)}),flush=True)
 assert out['revision']==200 and out['state']=='CANCELLED' and out['tasks']==q['tasks'] and out['events'][:-1]==q['events']
else:
 e.validate_queue_termination_source(q,old)
 assert q['revision']==200 and q['state']=='CANCELLED' and q['termination']['authorization_sha256']==a.native_authorization_sha256
 assert C(q['tasks'])==v['preserved_tasks_sha256'] and C(q['events'][:-1])==v['preserved_events_sha256']
 out=e.successor_from_terminated(old,Path(q['catalog_path']),PROJECT,Path(v['new_queue_path']),v['new_run_id'],Path(v['new_audit_path']))
 print(json.dumps({'operation':'successor','revision':out['revision'],'state':out['state'],'sha256':H(Path(v['new_queue_path']))}),flush=True)
 assert out['revision']==0 and out['queue_id']==v['queue_id'];e.load_queue(Path(v['new_queue_path']))
