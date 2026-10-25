import runpy,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
n=runpy.run_path(str(HERE/'NATIVE-TRUSTED-V8.py'));e=n['engine'];q=n['queue']()
query=json.loads((HERE/'REMEDIATE-REPETITION-QUERY-ACTUAL.json').read_text());assert query['exit_code']==0
assert query['result']['candidate_count']==0
refs=[HERE/'REMEDIATE-REPETITION-ACTUAL-RECEIPT.json',HERE/'REMEDIATE-REPETITION-QUERY-ACTUAL.json',HERE/'VERIFY-RELEASE-ACTUAL-STREAM-RECEIPT.json']
def finish(tid,outcome,summary,extra=None):
 global q
 q=e.claim_task(n['QUEUE'],tid,'sol-primary',180,q['revision'])
 v={'schema_version':e.RESULT_SCHEMA,'task_id':tid,'outcome':outcome,'redacted_summary':summary,'evidence_refs':[str(p.relative_to(n['PROJECT'])) for p in refs],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
 if extra:v.update(extra)
 p=HERE/(tid+'.json');p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');q=e.complete_task(n['QUEUE'],tid,p,q['revision'])
finish('REMEDIATE-CLOSEOUT-ITERATION-ROUTE','SUCCEEDED','Actual3/2 candidate_count0. Choose knowledge-only for bounded execution evidence; no SkillFactory/Agent evolution/install/background.',{'iteration_route':'knowledge-only'})
finish('REMEDIATE-CLOSEOUT-CANDIDATE-HANDOFF','SKIPPED','No qualified candidate; no separate foreground evolution handoff or installation.')
finish('REMEDIATE-CLOSEOUT','MANUAL_CHECK','Scoped internal Current closure accepted through actual snapshotSource+Live mirror, exact14 derivation, freshSourceRoot profile, exact6 replacement, parity, freshness, checksum, restore and full native Release. Global remains partial: source rights/public restrictions, Host226 raw differences, bounded fresh Agent/backend coverage, external automation/privacy and nativeUI limits. Initial Live collector incident retained. All required foreground execution complete, no Source/Host cleanup or rawMemory restore; Root owns one proposal-only generic closeout.')
print(json.dumps({'revision':q['revision'],'state':q['state'],'stage':q['current_stage'],'active':[k for k,v in q['tasks'].items() if v['status'] in ['READY','RUNNING','WAITING_APPROVAL','FAILED']]}))
