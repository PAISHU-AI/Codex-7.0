"""Evidence-only native closeout after all seven actual required gates."""
import sys,json,hashlib,importlib.util,datetime
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p'
e=p/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0]=[str(e.parent),str(p/'scripts')]
s=importlib.util.spec_from_file_location('p_native_final_closeout',e)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-license-successor-repair-p.json'
q=m.load_queue(qp)
required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in required)
assert q['tasks']['VERIFY-FINAL-STATUS']['status']=='READY'
assert hashlib.sha256(e.read_bytes()).hexdigest()=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
post=q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes']
assert all(hashlib.sha256(Path(t).read_bytes()).hexdigest()==h for t,h in post.items())
s=importlib.util.spec_from_file_location('p_remediate_readonly_repetition',e.parent/'repetition_store.py')
rep=importlib.util.module_from_spec(s);s.loader.exec_module(rep)
f={'schema_version':rep.FINGERPRINT_SCHEMA,'event_id':'residual-p-license-successor-remediate-20261006','run_id':q['run_id'],'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'goal_class':'runtime-restore-required-gates','output_type':'exact-current-required-seven-closure','workflow_steps':['sequential-same-id-successor','real-status953','exact14-native-transaction','fresh-zero-write-memory-settlement','exact-current-six-native-settlement','actual-seven-required-gates'],'owner_capabilities':['ceo-runtime-asset-governance','ceo-evidence-readiness-audit'],'validation_status':'partial','failure_category':'residual-raw-memory-rights-provider-boundaries','source_ref_hash':'sha256:'+hashlib.sha256(qp.read_bytes()).hexdigest(),'sensitive_data_included':False}
rep.validate_fingerprint(f)
def save(name,value):
    path=d/name
    assert not path.exists()
    path.write_text(json.dumps(value,indent=2)+'\n')
save('P-REMEDIATE-REDACTED-FINGERPRINT.json',f)
query={'query_only':True,'candidates':rep.candidates(Path('/Users/hinchamtsang/.codex/agent-state/paishu-ceo-agent/repetition.sqlite3')),'threshold':{'minimum_occurrences':3,'minimum_independent_runs':2},'this_run_recorded':False}
save('P-REMEDIATE-REPETITION-READONLY-QUERY.json',query)
rows=[
 ('VERIFY-FINAL-STATUS','MANUAL_CHECK','Actual P seven required gates and Current exact6 succeeded after Source3 baseline-preserving parser/compiled-packet/test repair plus historical Source9 limited component/license records, SourceReview2 three-row update, Snapshot90fd, Live10, derived14 and fresh Registry/Memory settlement. Ownership227 and original upstream/vendor bytes retained. Rights203/68/67 remain technical categories, not whole/public grant. Fresh raw Memory parity remains false with actual count bound in settlement; full18/backend/OAuth/privacy not accepted. G08 report-only, no Memory targets.',{}),
 ('REMEDIATE-CLOSEOUT-FINGERPRINT','SUCCEEDED','Actual redacted task-owned fingerprint validated; no transcripts or private session content.',{}),
 ('REMEDIATE-CLOSEOUT-REPETITION-RECORD','MANUAL_CHECK','This P closeout event has no exact Host repetition record authorization and is not backfilled; separate earlier accepted CIO and completed-K observation records remain separate and do not backfill P. Read-only query only; no fallback persistence.',{}),
 ('REMEDIATE-CLOSEOUT-REPETITION-QUERY','SUCCEEDED','Actual canonical read-only query with unchanged three occurrence/two independent run threshold; this run not recorded.',{}),
 ('REMEDIATE-CLOSEOUT-ITERATION-ROUTE','SUCCEEDED','knowledge-only: User-declared ownership227, future supplied-material rule and restored internal Current remain bounded; source licenses and Host capabilities remain separate. No automatic promotion or qualified evolution transaction.',{'iteration_route':'knowledge-only'}),
 ('REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF','SKIPPED','No new qualified candidate from this bounded repair; no Factory/Evolution dispatch or installation.',{}),
 ('REMEDIATE-CLOSEOUT','MANUAL_CHECK','Native P closes partial with actual seven Current gates after Source3 parser/compiled-packet/test repair and fresh derived14, retaining historical Source9/Review2/Snapshot90fd/Live10. Original O187 tasks/event/stage history retained, including O Release FAILED attempt1. Motion analyzer syntax/source-bound/final-empty-line/license-literal first failures and Parent repairs, aggregate output-path first rejection, P postread content_changes field error and corrected computation, plus wrong synthesis argv before claim and corrected native TaskID, remain retained; no equivalent mutation retry. No Source/Home/Memory/DB/Factory/hook writes by closeout. Root owns final delivery and hook.',{})]
for task,outcome,text,extra in rows:
    q=m.load_queue(qp)
    assert q['tasks'][task]['status']=='READY'
    r={'schema_version':m.RESULT_SCHEMA,'task_id':task,'outcome':outcome,'redacted_summary':text,'evidence_refs':['actual-Current-post:'+hashlib.sha256(m.canonical_json(post)).hexdigest(),'actual-seven:'+hashlib.sha256(qp.read_bytes()).hexdigest(),'task-owned:P-REMEDIATE-REDACTED-FINGERPRINT','actual-readonly:P-REMEDIATE-REPETITION-READONLY-QUERY','actual-P-current-approval:'+hashlib.sha256(m.canonical_json(q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['approval'])).hexdigest()],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False,**extra}
    name=task+'-RESULT.json';save(name,r)
    q=m.claim_task(qp,task,'residual-primary-v3',300,q['revision'])
    q=m.complete_task(qp,task,d/name,q['revision'])
    save(task+'-COMPLETION-RECEIPT.json',{'revision':q['revision'],'queue_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'status':q['tasks'][task]['status']})
    print(json.dumps({'task':task,'revision':q['revision'],'status':q['tasks'][task]['status']}),flush=True)
assert not any(r['lease'] for r in q['tasks'].values())
save('P-FINAL-NATIVE-QUEUE-RECEIPT.json',{'queue_path':str(qp),'revision':q['revision'],'queue_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'state':q['state'],'counts':q['counts'],'current_stage':q['current_stage'],'no_active_leases':True,'required7':{k:q['tasks'][k]['status'] for k in required},'HostMemory_Source_Live_Current_writes':0})
