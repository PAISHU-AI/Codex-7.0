"""Evidence-only native closeout after all seven actual required gates."""
import sys,json,hashlib,importlib.util,datetime
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3/restore-v5-execution'
e=p/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0]=[str(e.parent),str(p/'scripts')]
s=importlib.util.spec_from_file_location('v5_native_final_closeout',e)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(p),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json','envelope_sha256':'373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d'}
qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json'
q=m.load_queue(qp)
required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in required)
assert q['tasks']['VERIFY-FINAL-STATUS']['status']=='READY'
s=importlib.util.spec_from_file_location('v5_remediate_readonly_repetition',e.parent/'repetition_store.py')
rep=importlib.util.module_from_spec(s);s.loader.exec_module(rep)
f={'schema_version':rep.FINGERPRINT_SCHEMA,'event_id':'residual-v5-remediate-20261003','run_id':q['run_id'],'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'goal_class':'runtime-restore-required-gates','output_type':'exact-current-required-seven-closure','workflow_steps':['sequential-same-id-successor','real-status953','exact14-native-transaction','fresh-zero-write-memory-settlement','exact-current-six-native-settlement','actual-seven-required-gates'],'owner_capabilities':['ceo-runtime-asset-governance','ceo-evidence-readiness-audit'],'validation_status':'partial','failure_category':'residual-raw-memory-rights-provider-boundaries','source_ref_hash':'sha256:'+hashlib.sha256(qp.read_bytes()).hexdigest(),'sensitive_data_included':False}
rep.validate_fingerprint(f)
def save(name,value):
    path=d/name
    assert not path.exists()
    path.write_text(json.dumps(value,indent=2)+'\n')
save('V5-REMEDIATE-REDACTED-FINGERPRINT.json',f)
query={'query_only':True,'candidates':rep.candidates(Path('/Users/hinchamtsang/.codex/agent-state/paishu-ceo-agent/repetition.sqlite3')),'threshold':{'minimum_occurrences':3,'minimum_independent_runs':2},'this_run_recorded':False}
save('V5-REMEDIATE-REPETITION-READONLY-QUERY.json',query)
rows=[
 ('VERIFY-FINAL-STATUS','MANUAL_CHECK','Actual seven required gates succeeded against new Current6cdc, including real restore with current Source18c/dd21. G15 genuine phases settled. Global remains partial: raw230 Memory differences, licence counts206/85/47, supported Agent discovery only, provider and actual ingestion boundaries.',{}),
 ('REMEDIATE-CLOSEOUT-FINGERPRINT','SUCCEEDED','Actual redacted task-owned fingerprint validated; no transcripts or private session content.',{}),
 ('REMEDIATE-CLOSEOUT-REPETITION-RECORD','MANUAL_CHECK','Host repetition database write outside approved targets; run not recorded. No fallback persistence.',{}),
 ('REMEDIATE-CLOSEOUT-REPETITION-QUERY','SUCCEEDED','Actual canonical read-only query with unchanged three occurrence/two independent run threshold; this run not recorded.',{}),
 ('REMEDIATE-CLOSEOUT-ITERATION-ROUTE','SUCCEEDED','knowledge-only: concrete Source repair, strict target ordering and approved binding lessons remain bounded audit evidence. No automatic promotion or qualified new evolution transaction.',{'iteration_route':'knowledge-only'}),
 ('REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF','SKIPPED','No new qualified candidate from this bounded repair; no Factory/Evolution dispatch or installation.',{}),
 ('REMEDIATE-CLOSEOUT','MANUAL_CHECK','Native V5 remediation closes partial with all seven required Current gates succeeded and both G15 phases genuinely settled. Raw Host Memory, full rights, provider/unnamed/workflow and ingestion scope remain limited; historical failed attempts and queues preserved. Root owns final independent summary/header and one proposal-only project closeout.',{})]
for task,outcome,text,extra in rows:
    q=m.load_queue(qp)
    assert q['tasks'][task]['status']=='READY'
    r={'schema_version':m.RESULT_SCHEMA,'task_id':task,'outcome':outcome,'redacted_summary':text,'evidence_refs':['actual-seven:'+hashlib.sha256(qp.read_bytes()).hexdigest(),'task-owned:V5-REMEDIATE-REDACTED-FINGERPRINT','actual-readonly:V5-REMEDIATE-REPETITION-READONLY-QUERY','Root-new-Current-independent:56036a2acaaab69b25c20d99b21633b1599e915bbed0459b78c4120f4af71ce0'],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False,**extra}
    name=task+'-RESULT.json';save(name,r)
    q=m.claim_task(qp,task,'residual-primary-v3',300,q['revision'])
    q=m.complete_task(qp,task,d/name,q['revision'])
    save(task+'-COMPLETION-RECEIPT.json',{'revision':q['revision'],'queue_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'status':q['tasks'][task]['status']})
    print(json.dumps({'task':task,'revision':q['revision'],'status':q['tasks'][task]['status']}),flush=True)
assert not any(r['lease'] for r in q['tasks'].values())
save('V5-FINAL-NATIVE-QUEUE-RECEIPT.json',{'queue_path':str(qp),'revision':q['revision'],'queue_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'state':q['state'],'counts':q['counts'],'current_stage':q['current_stage'],'no_active_leases':True,'required7':{k:q['tasks'][k]['status'] for k in required},'HostMemory_Source_Live_Current_writes':0})
