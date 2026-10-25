"""Native approved phase delegation only; asset writes are always zero."""
import json,runpy,sys,os
from pathlib import Path
R=Path(__file__).resolve().parent;d=runpy.run_path(str(R/'NATIVE-DRIVER.py'));e=d['engine'];q=d['queue']();tid=sys.argv[1];approval=Path(sys.argv[2]).resolve();assert approval.is_file();assert q['tasks'][tid]['status']=='READY'
phase=q['tasks'][tid]['definition']['phase_slice_binding']['phase'];assert phase in ('A3','A4')
base=d['PROJECT']/'00_RUNTIME_GOVERNANCE/audits/remaining-six-20261001';name='SOURCE14-DELEGATE-RESULT-114.json' if phase=='A3' else 'CURRENT6-DELEGATE-RESULT-117.json';v=json.loads((base/name).read_text());v['task_id']=tid;ref=str(approval.relative_to(d['PROJECT']));v['evidence_refs']=[ref];key='delegated_fixed_task_prerequisite' if phase=='A3' else 'delegated_current_build_prerequisite';x=v[key];x.update(queue_id=q['queue_id'],audit_id=q['audit_lineage']['audit_id'],artifact_set_sha256=q['audit_lineage']['artifact_set_sha256'],finding_snapshot_sha256=q['finding_snapshot_sha256'],plan_digest=q['plan_digest'],target_bindings_digest=q['target_bindings_digest'],phase_slice_bindings_digest=q['phase_slice_bindings_digest'],preflight_evidence=[ref]);v['redacted_summary']='Delegate only native fixed prerequisite; zero asset writes/finding_closed=false. Fresh exact14 execution and final Source/post133001/new Root V8/Current exact6 A2/platform remain required.'
# Native target digests derive from the exact current phase, never old targets.
b=q['tasks'][tid]['definition']['phase_slice_binding'];x['target_set_digest']=e.sha256_bytes(e.canonical_json(b['target_realpaths']))
if phase=='A4':x['current_pre_hashes_digest']=e.sha256_bytes(e.canonical_json(b['current_pre_hashes']))
e.validate_result(v,tid,q['tasks'][tid],queue=q)
q=e.claim_task(d['QUEUE'],tid,'sol-primary',180,q['revision']);p=R/(tid+'-DELEGATE-RESULT.json');p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');os.chmod(p,0o600);out=e.complete_task(d['QUEUE'],tid,p,q['revision']);print(json.dumps({'revision':out['revision'],'task':tid,'status':out['tasks'][tid]['status'],'asset_writes':0}))
