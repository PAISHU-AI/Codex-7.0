"""Read-only canonical preflight; no mutation operation exposed."""
import hashlib,json,runpy,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'SOURCE-LIFECYCLE-EXACT-PLAN.json'
SHA='44903c7aa4892746bd6faee3eb81170a80a1a0655cf9f70032df54d57d7d3953'
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert hashfile(PLAN)==SHA
x=json.loads(PLAN.read_text());lineage=x['native_lineage'];old=Path(lineage['old_queue']['path']);project=old.parents[2]
for row in x['Source7_Queue_guard']+x['exact14_prospective']:
 p=Path(row['path']);assert not p.is_symlink() and p.is_file() and hashfile(p)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode']
for row in [x['canonical_create'],x['separate_Live_A2']]:
 p=Path(row['path']);assert not p.exists() and not p.is_symlink()
assert not Path(lineage['new_queue_path']).exists() and not Path(lineage['new_pre_audit_directory']).exists() and not Path(lineage['new_post_audit_directory']).exists()
trusted=project/'00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001/NATIVE-TRUSTED-V8.py'
# Exact known caller has no business dispatch; its Root context is historical-read-only here.
assert hashfile(trusted)=='80cd1b8b61cef10ac1812c1bc4a3f0972f057445f595531ca4995caacf9d7579'
n=runpy.run_path(str(trusted));e=n['engine'];q=e.load_queue(old)
e.validate_queue_termination_source(q,old)
assert q['revision']==200 and q['state']=='PARTIAL' and q['current_stage']=='CLOSEOUT'
assert all(rec.get('lease') is None for rec in q['tasks'].values())
print(json.dumps({'actual_stock_load':'PASS','termination_source_validation':'PASS','revision':q['revision'],'queue_sha256':hashfile(old),'newpaths_absent':True,'Source_Live_Current_HostMemory_Queue_writes':0,'supersede_or_successor_executed':False}))
