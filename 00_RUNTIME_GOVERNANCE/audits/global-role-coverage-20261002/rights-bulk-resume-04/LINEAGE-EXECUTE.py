"""Stock supersede then unique successor, only with exact delegated Root authority."""
import argparse,hashlib,json,runpy,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=HERE/'SOURCE-LIFECYCLE-EXACT-PLAN.json';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(P)=='44903c7aa4892746bd6faee3eb81170a80a1a0655cf9f70032df54d57d7d3953'
x=json.loads(P.read_text());l=x['native_lineage'];old=Path(l['old_queue']['path']);project=old.parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--operation',choices=['review','supersede','successor'],default='review');parser.add_argument('--root-approval');parser.add_argument('--root-approval-sha256');parser.add_argument('--native-authorization');parser.add_argument('--native-authorization-sha256');parser.add_argument('--expected-caller-sha256');a=parser.parse_args()
for g in x['Source7_Queue_guard'][:-1]+x['exact14_prospective']:
 p=Path(g['path']);assert not p.is_symlink() and H(p)==g['sha256'] and stat.S_IMODE(p.stat().st_mode)==g['mode']
assert not Path(l['new_queue_path']).exists() and not Path(l['new_pre_audit_directory']).exists() and not Path(l['new_post_audit_directory']).exists()
assert H(project/'00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001/NATIVE-TRUSTED-V8.py')=='80cd1b8b61cef10ac1812c1bc4a3f0972f057445f595531ca4995caacf9d7579'
assert H(project/'00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001/NATIVE-DRIVER.py')=='fbffacb638e1c1fc69d571f6e7feb80eb21fb2825287f4c7328005485d304a08'
n=runpy.run_path(str(project/'00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001/NATIVE-TRUSTED-V8.py'));e=n['engine'];q=e.load_queue(old)
if a.operation=='review':
 assert H(old)==l['old_queue']['sha256'] and q['revision']==200 and q['state']=='PARTIAL';e.validate_queue_termination_source(q,old)
 print(json.dumps({'review_pass':True,'writes':0,'revision':200}));raise SystemExit(0)
assert a.expected_caller_sha256==H(Path(__file__))
rp=Path(a.root_approval);np=Path(a.native_authorization)
for p,digest in [(rp,a.root_approval_sha256),(np,a.native_authorization_sha256)]:assert p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o600 and H(p)==digest
root=json.loads(rp.read_text());assert root['approved'] is True and root['plan_sha256']==H(P) and root['lineage_caller_sha256']==a.expected_caller_sha256 and root['new_queue_path']==l['new_queue_path']
auth=json.loads(np.read_text());assert auth['decision']=='approved' and auth['queue_pre_sha256']==l['old_queue']['sha256'] and auth['binding_revision']==200
proof=HERE/'QUEUE200-IMMUTABLE-PROOF.json'
if a.operation=='supersede':
 assert H(old)==l['old_queue']['sha256'] and q['revision']==200 and q['state']=='PARTIAL'
 e.validate_supersede_authorization(auth,q,old)
 if not proof.exists():
  with proof.open('xb') as f:f.write(old.read_bytes())
  proof.chmod(0o600)
 assert H(proof)==l['old_queue']['sha256'] and not proof.is_symlink()
 out=e.supersede(old,np,200,l['old_queue']['sha256'])
 assert out['revision']==201 and out['state']=='CANCELLED' and out['tasks']==q['tasks'] and out['events'][:-1]==q['events']
else:
 assert not proof.is_symlink() and H(proof)==l['old_queue']['sha256'];original=json.loads(proof.read_text())
 e.validate_queue_termination_source(q,old)
 assert q['revision']==201 and q['state']=='CANCELLED' and q['termination']['authorization_sha256']==a.native_authorization_sha256
 assert q['tasks']==original['tasks'] and q['events'][:-1]==original['events']
 out=e.successor_from_terminated(old,Path(q['catalog_path']),project,Path(l['new_queue_path']),l['new_run_id'],Path(l['new_pre_audit_directory']))
 assert out['revision']==0 and out['queue_id']==original['queue_id'];e.load_queue(Path(l['new_queue_path']))
print(json.dumps({'operation':a.operation,'revision':out['revision'],'state':out['state'],'Queue_sha256':H(old if a.operation=='supersede' else Path(l['new_queue_path'])),'Source_Live_Current_HostMemory_writes':0}))
