"""Evidence-only native closeout after all seven actual required gates."""
import sys,json,hashlib,importlib.util,datetime
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d=p/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/next6-source-apply/native-i/finding-repair-j/native-j'
e=p/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0]=[str(e.parent),str(p/'scripts')]
s=importlib.util.spec_from_file_location('j_native_final_closeout',e)
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-global-closure-finding-repair-successor-j.json'
q=m.load_queue(qp)
required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in required)
assert q['tasks']['VERIFY-FINAL-STATUS']['status']=='READY'
assert hashlib.sha256(e.read_bytes()).hexdigest()=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
post=q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes']
assert all(hashlib.sha256(Path(t).read_bytes()).hexdigest()==h for t,h in post.items())
s=importlib.util.spec_from_file_location('j_remediate_readonly_repetition',e.parent/'repetition_store.py')
rep=importlib.util.module_from_spec(s);s.loader.exec_module(rep)
f={'schema_version':rep.FINGERPRINT_SCHEMA,'event_id':'residual-j-remediate-20261004','run_id':q['run_id'],'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'goal_class':'runtime-restore-required-gates','output_type':'exact-current-required-seven-closure','workflow_steps':['sequential-same-id-successor','real-status953','exact14-native-transaction','fresh-zero-write-memory-settlement','exact-current-six-native-settlement','actual-seven-required-gates'],'owner_capabilities':['ceo-runtime-asset-governance','ceo-evidence-readiness-audit'],'validation_status':'partial','failure_category':'residual-raw-memory-rights-provider-boundaries','source_ref_hash':'sha256:'+hashlib.sha256(qp.read_bytes()).hexdigest(),'sensitive_data_included':False}
rep.validate_fingerprint(f)
def save(name,value):
    path=d/name
    assert not path.exists()
    path.write_text(json.dumps(value,indent=2)+'\n')
save('J-REMEDIATE-REDACTED-FINGERPRINT.json',f)
query={'query_only':True,'candidates':rep.candidates(Path('/Users/hinchamtsang/.codex/agent-state/paishu-ceo-agent/repetition.sqlite3')),'threshold':{'minimum_occurrences':3,'minimum_independent_runs':2},'this_run_recorded':False}
save('J-REMEDIATE-REPETITION-READONLY-QUERY.json',query)
rows=[
 ('VERIFY-FINAL-STATUS','MANUAL_CHECK','Actual seven required gates succeeded against J Current917e with Source3 notes, Source186 licence evidence, Snapshot0cc, Live188 and required14 runtimeb063; G15 phases settled. J STATUS953 and standard Release Source validation are actual checks, with no independent repeated prefix. Global remains partial: raw230 Memory differences, licence counts206/65/67; historical F17 bounded duties plus one boundary sample and fresh J named Eyes plus36 TOML metadata do not prove full18 workflows, unnamed selection, backend, OAuth/privacy or actual ingestion.',{}),
 ('REMEDIATE-CLOSEOUT-FINGERPRINT','SUCCEEDED','Actual redacted task-owned fingerprint validated; no transcripts or private session content.',{}),
 ('REMEDIATE-CLOSEOUT-REPETITION-RECORD','MANUAL_CHECK','Host repetition database write outside approved targets; run not recorded. No fallback persistence.',{}),
 ('REMEDIATE-CLOSEOUT-REPETITION-QUERY','SUCCEEDED','Actual canonical read-only query with unchanged three occurrence/two independent run threshold; this run not recorded.',{}),
 ('REMEDIATE-CLOSEOUT-ITERATION-ROUTE','SUCCEEDED','knowledge-only: Source3 licence provenance, explicit G15 collector binding and scoped relative-envelope lessons remain bounded audit evidence. No automatic promotion or qualified new evolution transaction.',{'iteration_route':'knowledge-only'}),
 ('REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF','SKIPPED','No new qualified candidate from this bounded repair; no Factory/Evolution dispatch or installation.',{}),
 ('REMEDIATE-CLOSEOUT','MANUAL_CHECK','Native J remediation closes partial with seven actual Current gates succeeded and both G15 phases settled. Global raw Host Memory, rights, full workflows/backend/OAuth/privacy and ingestion remain limited. I91 preserves rejected audit history; outer log failure, phase return-shape failure, prehash dispatch failures and first absolute-envelope rejection remain recorded. Root owns final summary/header and project hook; Primary does not run a project hook.',{})]
for task,outcome,text,extra in rows:
    q=m.load_queue(qp)
    assert q['tasks'][task]['status']=='READY'
    r={'schema_version':m.RESULT_SCHEMA,'task_id':task,'outcome':outcome,'redacted_summary':text,'evidence_refs':['actual-seven:'+hashlib.sha256(qp.read_bytes()).hexdigest(),'task-owned:J-REMEDIATE-REDACTED-FINGERPRINT','actual-readonly:J-REMEDIATE-REPETITION-READONLY-QUERY','actual-J-current-approval:'+hashlib.sha256(m.canonical_json(q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['approval'])).hexdigest()],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False,**extra}
    name=task+'-RESULT.json';save(name,r)
    q=m.claim_task(qp,task,'residual-primary-v3',300,q['revision'])
    q=m.complete_task(qp,task,d/name,q['revision'])
    save(task+'-COMPLETION-RECEIPT.json',{'revision':q['revision'],'queue_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'status':q['tasks'][task]['status']})
    print(json.dumps({'task':task,'revision':q['revision'],'status':q['tasks'][task]['status']}),flush=True)
assert not any(r['lease'] for r in q['tasks'].values())
save('J-FINAL-NATIVE-QUEUE-RECEIPT.json',{'queue_path':str(qp),'revision':q['revision'],'queue_sha256':hashlib.sha256(qp.read_bytes()).hexdigest(),'state':q['state'],'counts':q['counts'],'current_stage':q['current_stage'],'no_active_leases':True,'required7':{k:q['tasks'][k]['status'] for k in required},'HostMemory_Source_Live_Current_writes':0})
