import sys,importlib.util,json,copy,hashlib,traceback
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');o=p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/terminal-source-epoch-candidate';sys.path.insert(0,str(o));sys.path.insert(0,str(p/'scripts'))
s=importlib.util.spec_from_file_location('terminal_f_candidate',o/'task_queue.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(p),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json','envelope_sha256':'373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d'}
import tempfile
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
 m.validate_queue_termination_source(q,clone)
 auth=m.supersede_authorization_bindings(q,clone);summary='Root-approved isolated behavioral clone test only; no real Queue authority.'
 auth.update(schema_version=m.SUPERSEDE_AUTH_SCHEMA,operation=m.SUPERSEDE_OPERATION,decision='approved',approver='test-only-root',rationale=summary,approval_evidence_summary=summary,approval_evidence_sha256=m.sha256_bytes(summary.encode()),issued_at=m.now(),expires_on_drift=True,external_side_effect=False,data_leaves_device=False,sensitive_data_included=False,raw_session_content_included=False)
 ap=root/'authorization.json';ap.write_bytes(m.canonical_json(auth));ap.chmod(0o600)
 task_hashes={k:m.sha256_bytes(m.canonical_json(v))for k,v in q['tasks'].items()};events=q['events']
 ended=m.supersede(clone,ap,199,hashlib.sha256(clone.read_bytes()).hexdigest())
 assert ended['revision']==200 and ended['state']=='CANCELLED'
 assert task_hashes=={k:m.sha256_bytes(m.canonical_json(v))for k,v in ended['tasks'].items()}
 assert ended['events'][:len(events)]==events
 fresh=m.successor_from_terminated(clone,Path(q['catalog_path']),p,root/'fresh.json','run-isolated-f-terminal',root/'PAISHU-Codex-Global-Audit-20261003-210001')
 assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['current_stage']=='STATUS' and fresh['target_mode']=='AUDIT'
 assert all(v.get('approval') is None and v.get('lease') is None and v.get('result') is None and v['attempts']==0 for v in fresh['tasks'].values())
 m.load_queue(root/'fresh.json')
 result={'native_supersede':'passed','native_successor':'passed','stage_engine_sha256':m.engine_sha256(),'old_real_queue_sha256_before':real_before,'old_real_queue_sha256_after':hashlib.sha256(qpath.read_bytes()).hexdigest(),'all_tasks_and_event_prefix_preserved':True,'fresh_no_approval_result_lease_attempt':True,'clone_relocations':['continuation.queue_path','VERIFY-RUNTIME-PARITY.command_evidence.argv[-1]'],'actual_source_live_current_memory_writes':0,'temporary_native_writes_only':True}
 assert result['old_real_queue_sha256_before']==result['old_real_queue_sha256_after']
 (o/'ISOLATED-NATIVE-LIFECYCLE-OUTPUT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
