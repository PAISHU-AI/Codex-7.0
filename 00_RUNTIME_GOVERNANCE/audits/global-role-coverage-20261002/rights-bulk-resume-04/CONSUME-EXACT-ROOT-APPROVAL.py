"""Consume one exact Root approval; optional frozen delegation, zero asset writes."""
import argparse,json,runpy,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;n=runpy.run_path(str(R/'FRESH-NATIVE-DRIVER.py'));e=n['engine'];P=n['PROJECT'];Q=n['QUEUE'];a=argparse.ArgumentParser();a.add_argument('--approval',required=True);a.add_argument('--sha256',required=True);a.add_argument('--delegate',action='store_true');a.add_argument('--already-approved',action='store_true');v=a.parse_args();ap=Path(v.approval);assert ap.parent==R.parent/'root-observations' and ap.is_file() and not ap.is_symlink() and e.sha256_path(ap)==v.sha256
q=n['queue']();auth=json.loads(ap.read_text());tid=auth['task_id'];
if v.already_approved:
 assert q['tasks'][tid]['status']=='READY' and q['tasks'][tid]['approval']==auth
 e.validate_remediation_approval_engine_binding(auth,q)
else:
 e.validate_approval(auth,q,tid,queue_path=Q);q=e.approve_task(Q,tid,ap,q['revision'])
print('approved',tid,q['revision'],flush=True)
if v.delegate:
 rec=q['tasks'][tid];binding=rec['definition']['phase_slice_binding'];current=binding['phase']=='A4'
 d={'schema_version':e.DELEGATED_CURRENT_BUILD_PREREQUISITE_SCHEMA if current else e.DELEGATED_FIXED_TASK_PREREQUISITE_SCHEMA,'queue_id':q['queue_id'],'fixed_task_id':'VERIFY-BUILD-CURRENT-PACKAGE' if current else 'REMEDIATE-REFRESH-MANIFESTS','audit_id':q['audit_lineage']['audit_id'],'artifact_set_sha256':q['audit_lineage']['artifact_set_sha256'],'finding_snapshot_sha256':q['finding_snapshot_sha256'],'plan_digest':q['plan_digest'],'target_bindings_digest':q['target_bindings_digest'],'phase_slice_bindings_digest':q['phase_slice_bindings_digest'],'target_set_digest':e.sha256_bytes(e.canonical_json(binding['target_realpaths'])),'preflight_evidence':[str(ap.relative_to(P))],'runtime_mutation':False,'mutation_authority':False,'finding_closed':False,'settlement_receipt_sha256':None,'poststate_digest':None}
 if current:d.update(settlement_state='deferred',current_pre_hashes_digest=e.sha256_bytes(e.canonical_json(binding['current_pre_hashes'])))
 else:d['fixed_handler']='generate-runtime-governance-manifests'
 result={'schema_version':e.RESULT_SCHEMA,'task_id':tid,'outcome':'SUCCEEDED','redacted_summary':'Delegate fixed prerequisite only;0assetwrites/finding_closedfalse. Fresh exact14/Current6 execution gates remain.','evidence_refs':[str(ap.relative_to(P))],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False,('delegated_current_build_prerequisite' if current else 'delegated_fixed_task_prerequisite'):d};e.validate_result(result,tid,rec,q);q=e.claim_task(Q,tid,'sol-primary',180,q['revision']);rp=R/(tid+'-DELEGATE-RESULT.json');rp.write_text(json.dumps(result,indent=2)+'\n');rp.chmod(0o600);q=e.complete_task(Q,tid,rp,q['revision']);print('delegated',tid,q['revision'],flush=True)
print(json.dumps({'revision':q['revision'],'ready':[k for k,v in q['tasks'].items() if v['status']=='READY'],'waiting':[k for k,v in q['tasks'].items() if v['status']=='WAITING_APPROVAL']}))
