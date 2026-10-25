"""One stock successor; fix canonical audit basename only, never supersede again."""
import argparse,hashlib,json,runpy,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'SOURCE29-SUCCESSOR-ONLY-PATH-REPAIR-PLAN.json'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
C=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
assert H(PLAN)=='fdb84e9e8e780986c2eafb34ff2c4177d5b12e9a8635aed8ad336b430177e956'
x=json.loads(PLAN.read_text());old=Path(x['old_queue_path']);P=old.parents[2]
a=argparse.ArgumentParser();a.add_argument('--execute',action='store_true');a.add_argument('--root-approval');a.add_argument('--root-approval-sha256');a.add_argument('--expected-caller-sha256');args=a.parse_args()
base=HERE/'SOURCE29-LIVE29-CURRENT6-PROMOTION-PLAN.json';assert H(base)==x['base_plan_sha256'];b=json.loads(base.read_text())
for row in b['Source29']:
 f=Path(row['target_path']);assert not f.is_symlink();assert ('missing' if not f.exists() else H(f))==row['source_pre_sha256']
for row in b['derived14']:
 f=Path(row['path']);assert not f.is_symlink() and H(f)==row['pre_sha256'] and stat.S_IMODE(f.stat().st_mode)==row['mode']
assert H(old)==x['old_queue_sha256']
n=runpy.run_path(str(P/'00_RUNTIME_GOVERNANCE/audits/four-residual-resolution-20261002/NATIVE-TRUSTED-V8.py'));e=n['engine'];q=e.load_queue(old);e.validate_queue_termination_source(q,old)
assert q['revision']==200 and q['state']=='CANCELLED' and q['termination']['authorization_sha256']==x['native_supersede_authorization_sha256']
assert C(q['tasks'])==x['preserved_tasks_sha256'] and C(q['events'][:-1])==x['preserved_events_sha256']
for key in ('new_queue_path','new_pre_audit_directory','new_post_audit_directory'):
 p=Path(x[key]);assert p.is_absolute() and not p.exists() and not p.is_symlink()
 if 'audit' in key:assert e.AUDIT_DIR.fullmatch(p.name)
print(json.dumps({'review_pass':True,'old_revision':200,'pre_audit_directory':x['new_pre_audit_directory'],'post_audit_directory':x['new_post_audit_directory'],'stock_AUDIT_DIR':e.AUDIT_DIR.pattern,'Source_Queue_writes':0}),flush=True)
if not args.execute:raise SystemExit(0)
assert args.expected_caller_sha256==H(Path(__file__))
rp=Path(args.root_approval);assert rp.is_file() and not rp.is_symlink() and stat.S_IMODE(rp.stat().st_mode)==0o600 and H(rp)==args.root_approval_sha256
r=json.loads(rp.read_text());assert r['approved'] is True and r['repair_plan_sha256']==H(PLAN) and r['caller_sha256']==H(Path(__file__))
assert r['old_queue_sha256']==x['old_queue_sha256'] and r['new_queue_path']==x['new_queue_path']
assert H(old)==x['old_queue_sha256']
result=e.successor_from_terminated(old,Path(q['catalog_path']),P,Path(x['new_queue_path']),x['new_run_id'],Path(x['new_pre_audit_directory']))
print(json.dumps({'operation':'successor','revision':result['revision'],'state':result['state'],'queue_sha256':H(Path(x['new_queue_path']))}),flush=True)
assert result['revision']==0 and result['queue_id']==q['queue_id'];e.load_queue(Path(x['new_queue_path']))
