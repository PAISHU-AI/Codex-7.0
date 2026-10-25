"""Evidence-only native closeout after all seven actual required gates."""
import sys,json,hashlib,importlib.util,datetime
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p/supported-remainder-20261006/next-remaining-evidence-20261006/payload-and-channel-verification-20261006/native-q'
e=p/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0]=[str(e.parent),str(p/'scripts')]
s=importlib.util.spec_from_file_location('q_native_final_closeout',e)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261006-social-license-pointer-q.json'
q=m.load_queue(qp)
required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in required)
assert q['tasks']['VERIFY-FINAL-STATUS']['status']=='READY'
assert hashlib.sha256(e.read_bytes()).hexdigest()=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
post=q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes']
assert all(hashlib.sha256(Path(t).read_bytes()).hexdigest()==h for t,h in post.items())
s=importlib.util.spec_from_file_location('p_remediate_readonly_repetition',e.parent/'repetition_store.py')
rep=importlib.util.module_from_spec(s);s.loader.exec_module(rep)
f={'schema_version':rep.FINGERPRINT_SCHEMA,'event_id':'residual-q-social-license-pointer-remediate-20261006','run_id':q['run_id'],'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'goal_class':'runtime-restore-required-gates','output_type':'exact-current-required-seven-closure','workflow_steps':['sequential-same-id-successor','real-status953','exact14-native-transaction','fresh-zero-write-memory-settlement','exact-current-six-native-settlement','actual-seven-required-gates'],'owner_capabilities':['ceo-runtime-asset-governance','ceo-evidence-readiness-audit'],'validation_status':'partial','failure_category':'residual-raw-memory-rights-provider-boundaries','source_ref_hash':'sha256:'+hashlib.sha256(qp.read_bytes()).hexdigest(),'sensitive_data_included':False}
rep.validate_fingerprint(f)
def save(name,value):
    path=d/name
    assert not path.exists()
    path.write_text(json.dumps(value,indent=2)+'\n')
save('Q-REMEDIATE-REDACTED-FINGERPRINT.json',f)
query={'query_only':True,'candidates':rep.candidates(Path('/Users/hinchamtsang/.codex/agent-state/paishu-ceo-agent/repetition.sqlite3')),'threshold':{'minimum_occurrences':3,'minimum_independent_runs':2},'this_run_recorded':False}
save('Q-REMEDIATE-REPETITION-READONLY-QUERY.json',query)
rows=[
 ('VERIFY-FINAL-STATUS','MANUAL_CHECK','Actual Q seven required gates and Current exact6 succeeded after the exact Social package and package-lock license fields were corrected to SEE LICENSE IN LICENSE, Snapshot1 and Live3 settled, exact14 published two governance metadata changes, and fresh scoped Registry/paired Memory were accepted. Existing ownership227, upstream licenses, and Source3 baseline-preserving parser remain unchanged. Raw Memory parity is false with actual count bound in this settlement; backend/account/global privacy remain limited. G08 report-only/no Memory targets.',{}),
 ('REMEDIATE-CLOSEOUT-FINGERPRINT','SUCCEEDED','Actual redacted task-owned fingerprint validated; no transcripts or private session content.',{}),
 ('REMEDIATE-CLOSEOUT-REPETITION-RECORD','MANUAL_CHECK','This Q event is not recorded: no exact DB write authority. Earlier accepted CIO/completed-run events are separate and do not backfill Q. Read-only query only.',{}),
 ('REMEDIATE-CLOSEOUT-REPETITION-QUERY','SUCCEEDED','Actual canonical read-only query; three occurrences/two independent runs threshold unchanged and this run not recorded.',{}),
 ('REMEDIATE-CLOSEOUT-ITERATION-ROUTE','SUCCEEDED','knowledge-only: package metadata now points to the existing license carrier, without new redistribution grant or ownership transfer. No qualified evolution or promotion.',{'iteration_route':'knowledge-only'}),
 ('REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF','SKIPPED','No new qualified Factory/Evolution candidate; no install or dispatch.',{}),
 ('REMEDIATE-CLOSEOUT','MANUAL_CHECK','Q closes partial after real seven gates and Current6, preserving all predecessor history including old O Release failure. Source2/Snapshot1/Live3 and metadata14 accepted separately. First wrong Own output-root candidates, Live caller dry guard errors, phase task/slice locator error, and absolute metadata launcher label defect retained; corrected candidates used with new evidence. No Source/Home/Memory/DB/Factory/hook writes by closeout. Root owns final delivery and hook.',{})]
for task,outcome,text,extra in rows:
    q=m.load_queue(qp)
    assert q['tasks'][task]['status']=='READY'
    r={'schema_version':m.RESULT_SCHEMA,'task_id':task,'outcome':outcome,'redacted_summary':text,'evidence_refs':['actual-Current-post:'+hashlib.sha256(m.canonical_json(post)).hexdigest(),'actual-seven:'+hashlib.sha256(qp.read_bytes()).hexdigest(),'task-owned:Q-REMEDIATE-REDACTED-FINGERPRINT','actual-readonly:Q-REMEDIATE-REPETITION-READONLY-QUERY','actual-Q-current-approval:'+hashlib.sha256(m.canonical_json(q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['approval'])).hexdigest()],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False,**extra}
    name=task+'-RESULT.json';save(name,r)
    q=m.claim_task(qp,task,'residual-primary-v3',300,q['revision'])
    q=m.complete_task(qp,task,d/name,q['revision'])
    save(task+'-COMPLETION-RECEIPT.json',{'revision':q['revision'],'queue_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'status':q['tasks'][task]['status']})
    print(json.dumps({'task':task,'revision':q['revision'],'status':q['tasks'][task]['status']}),flush=True)
assert not any(r['lease'] for r in q['tasks'].values())
save('Q-FINAL-NATIVE-QUEUE-RECEIPT.json',{'queue_path':str(qp),'revision':q['revision'],'queue_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'state':q['state'],'counts':q['counts'],'current_stage':q['current_stage'],'no_active_leases':True,'required7':{k:q['tasks'][k]['status'] for k in required},'HostMemory_Source_Live_Current_writes':0})
