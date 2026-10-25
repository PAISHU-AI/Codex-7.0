import sys,importlib.util,json,copy,hashlib,traceback
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');o=p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/terminal-source-epoch-v4';sys.path.insert(0,str(o));sys.path.insert(0,str(p/'scripts'))
s=importlib.util.spec_from_file_location('terminal_f_candidate',o/'task_queue.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(p),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json','envelope_sha256':'373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d'}
import tempfile
journal=o/'ISOLATED-STEP-JOURNAL.jsonl'
if journal.exists():raise RuntimeError('step evidence already exists')
def step(name):
 with journal.open('a') as log:log.write(json.dumps({'step':name,'at':m.now()})+'\n')
qpath=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json'
original=json.loads(qpath.read_bytes());real_before=hashlib.sha256(qpath.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='paishu-terminal-F-',dir='/private/tmp') as temp:
 root=Path(temp);clone=root/'terminal.json';q=copy.deepcopy(original)
 assert q['continuation']['queue_path']==str(qpath)
 q['continuation']['queue_path']=str(clone)
 argv=q['tasks']['VERIFY-RUNTIME-PARITY']['command_evidence']['argv']
 assert argv[-2:]==['--current-memory-profile-queue',str(qpath)]
 argv[-1]=str(clone)
 clone.write_bytes(m.canonical_json(q));clone.chmod(0o600)
 control=json.loads((o/'ROOT-HISTORICAL-CONTROL-CANDIDATE.json').read_bytes())
 control['source_queue_sha256']=hashlib.sha256(clone.read_bytes()).hexdigest()
 control['source_control']['task_records_sha256']=m.sha256_bytes(m.canonical_json(q['tasks']))
 accepted={'actual_native_queue_sha256':control['source_queue_sha256'],'queue_revision':199,'state':'PARTIAL','stage':'CLOSEOUT','synthetic_test_only':True,'real_queue_authority':False}
 accepted_path=o/'TEST-ONLY-INDEPENDENT-ACCEPTANCE.json';control_path=o/'TEST-ONLY-HISTORICAL-CONTROL.json'
 if accepted_path.exists() or control_path.exists():raise RuntimeError('one-shot evidence targets already exist')
 accepted_path.write_bytes(m.canonical_json(accepted));accepted_path.chmod(0o600)
 control['independent_acceptance_path']=str(accepted_path.absolute());control['independent_acceptance_sha256']=hashlib.sha256(accepted_path.read_bytes()).hexdigest()
 control_path.write_bytes(m.canonical_json(control));control_path.chmod(0o600)
 m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(control_path.absolute()),'receipt_sha256':hashlib.sha256(control_path.read_bytes()).hexdigest()}
 protected={str(p/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json'),str(p/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json')}
 def reject_mutable_manifest_read(event,args):
  if event=='open' and isinstance(args[0],str) and args[0] in protected:raise RuntimeError('historical validator attempted mutable current manifest read')
 protected.update(m._current_exact_six(q))
 sys.addaudithook(reject_mutable_manifest_read)
 active_denials=[]
 for label,check in [
  ('active_exact14_poststate',lambda:m.exact14_poststate_digest(q)),
  ('active_Current_settlement',lambda:m.validate_current_build_settlement_receipt(q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt'],q,q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']))]:
  try:check()
  except RuntimeError as exc:
   assert str(exc)=='historical validator attempted mutable current manifest read'
   active_denials.append({'case':label,'permanent_file_read_still_required':True})
  else:raise AssertionError(label+' active file guard omitted')
 step('active exact14 and Current file-read guards retained')
 try:m.handler_argv(q,'VERIFY-PACKAGE-FRESHNESS',clone)
 except ValueError as exc:
  assert 'rights_selected_source_drift' in str(exc)
  active_denials.append({'case':'active_Source_epoch','exception':type(exc).__name__,'message':str(exc)})
 else:raise AssertionError('active Source drift accepted')
 step('active Source drift rejected')
 epoch=root/'runtime-metadata-epoch.json';epoch.write_text(json.dumps({'generated_at':'test-epoch-1'}))
 m.validate_queue_termination_source(q,clone)
 step('partial historical validator passed with permanent manifest/Current open forbidden')
 tampered=copy.deepcopy(q);tampered['updated_at']='2026-10-03T09:00:00+00:00'
 try:m.validate_queue_termination_source(tampered,clone)
 except m.QueueError as exc:
  assert str(exc)=='terminal V8 historical Root source queue bytes drifted'
 else:raise AssertionError('non-settlement queue tamper accepted')

 auth=m.supersede_authorization_bindings(q,clone);summary='Root-approved isolated behavioral clone test only; no real Queue authority.'
 auth.update(schema_version=m.SUPERSEDE_AUTH_SCHEMA,operation=m.SUPERSEDE_OPERATION,decision='approved',approver='test-only-root',rationale=summary,approval_evidence_summary=summary,approval_evidence_sha256=m.sha256_bytes(summary.encode()),issued_at=m.now(),expires_on_drift=True,external_side_effect=False,data_leaves_device=False,sensitive_data_included=False,raw_session_content_included=False)
 ap=root/'authorization.json';ap.write_bytes(m.canonical_json(auth));ap.chmod(0o600)
 task_hashes={k:m.sha256_bytes(m.canonical_json(v))for k,v in q['tasks'].items()};events=q['events']
 step('partial non-settlement updated_at tamper rejected')
 ended=m.supersede(clone,ap,199,hashlib.sha256(clone.read_bytes()).hexdigest())
 step('native supersede published CANCELLED')
 assert ended['revision']==200 and ended['state']=='CANCELLED'
 assert task_hashes=={k:m.sha256_bytes(m.canonical_json(v))for k,v in ended['tasks'].items()}
 assert ended['events'][:len(events)]==events
 epoch.write_text(json.dumps({'generated_at':'test-epoch-2'}))
 m.validate_queue_termination_source(ended,clone)
 negatives=[]
 for label,mutate in [
  ('cancelled_SUCCESS_record',lambda x:x['tasks']['VERIFY-RELEASE']['result'].update(redacted_summary='tampered')),
  ('cancelled_MANUAL_record',lambda x:next(v for v in x['tasks'].values() if v['status']=='MANUAL_CHECK').update(attempts=999)),
  ('cancelled_event_prefix',lambda x:x['events'][0].update(detail='tampered')),
  ('cancelled_Current_settlement',lambda x:x['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes'].update({m._current_exact_six(q)[0]:'0'*64})),
  ('cancelled_marker_sourcehash',lambda x:x['termination'].update(source_queue_pre_sha256='0'*64))]:
  bad=copy.deepcopy(ended);mutate(bad)
  try:m.validate_queue_termination_source(bad,clone)
  except (m.QueueError,ValueError) as exc:negatives.append({'case':label,'exception':type(exc).__name__,'message':str(exc)})
  else:raise AssertionError(label+' accepted')
 step('all five cancelled tamper cases rejected')
 fresh=m.successor_from_terminated(clone,Path(q['catalog_path']),p,root/'fresh.json','run-isolated-f-terminal',root/'PAISHU-Codex-Global-Audit-20261003-210001')
 assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['current_stage']=='STATUS' and fresh['target_mode']=='AUDIT'
 assert all(v.get('approval') is None and v.get('lease') is None and v.get('result') is None and v['attempts']==0 for v in fresh['tasks'].values())
 m.load_queue(root/'fresh.json')
 step('native same-ID fresh successor created and loaded')
 result={'active_guard_observations':active_denials,'negative_observations':negatives,'native_supersede':'passed','native_successor':'passed','stage_engine_sha256':m.engine_sha256(),'old_real_queue_sha256_before':real_before,'old_real_queue_sha256_after':hashlib.sha256(qpath.read_bytes()).hexdigest(),'all_tasks_and_event_prefix_preserved':True,'fresh_no_approval_result_lease_attempt':True,'clone_relocations':['continuation.queue_path','VERIFY-RUNTIME-PARITY.command_evidence.argv[-1]'],'actual_source_live_current_memory_writes':0,'temporary_native_writes_only':True,'synthetic_control_receipts':True,'permanent_manifest_open_denied':True,'temporary_runtime_metadata_epochs':2,'audit_hook_not_Source_or_validator_monkeypatch':True}
 assert result['old_real_queue_sha256_before']==result['old_real_queue_sha256_after']
 (o/'ISOLATED-NATIVE-LIFECYCLE-OUTPUT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
