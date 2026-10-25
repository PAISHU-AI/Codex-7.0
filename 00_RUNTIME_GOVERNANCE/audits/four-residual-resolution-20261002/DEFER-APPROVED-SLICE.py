"""Native approved phase-slice delegation only; no fixed writer execution."""
import runpy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent;d=runpy.run_path(str(R/'FRESH-NATIVE-DRIVER.py'));e=d['engine'];q=d['queue']();P=d['PROJECT'];tid=sys.argv[1];a=Path(sys.argv[2]).resolve();assert a.is_file()
rec=q['tasks'][tid];assert rec['status']=='READY' and rec['approval'] is not None
b=rec['definition']['phase_slice_binding'];phase=b['phase'];B=P/'00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/rights-bulk-resume-04'
f='REMEDIATE-SLICE-f24208f207c7b94692e1aa04f9b00e05-DELEGATE-RESULT.json' if phase=='A3' else 'REMEDIATE-SLICE-27a93fda63403957a5eb94db417defea-DELEGATE-RESULT.json'
v=json.loads((B/f).read_text());v['task_id']=tid;v['evidence_refs']=[str(a.relative_to(P))]
x=v['delegated_fixed_task_prerequisite' if phase=='A3' else 'delegated_current_build_prerequisite']
for k in ('queue_id','finding_snapshot_sha256','plan_digest','target_bindings_digest','phase_slice_bindings_digest'):x[k]=q[k]
x['audit_id']=q['audit_lineage']['audit_id'];x['artifact_set_sha256']=q['audit_lineage']['artifact_set_sha256'];x['target_set_digest']=e.sha256_bytes(e.canonical_json(b['target_realpaths']));x['preflight_evidence']=v['evidence_refs']
if phase=='A4':x['current_pre_hashes_digest']=e.sha256_bytes(e.canonical_json(b['current_pre_hashes']))
e.validate_result(v,tid,rec,q);p=R/(tid+'-DELEGATE-RESULT.json');assert not p.exists();p.write_text(json.dumps(v,indent=2)+'\n');p.chmod(0o600)
c=e.claim_task(d['QUEUE'],tid,'sol-primary',180,q['revision']);out=e.complete_task(d['QUEUE'],tid,p,c['revision']);print(json.dumps({'revision':out['revision'],'status':out['tasks'][tid]['status'],'next':e.next_tasks(out)}))
