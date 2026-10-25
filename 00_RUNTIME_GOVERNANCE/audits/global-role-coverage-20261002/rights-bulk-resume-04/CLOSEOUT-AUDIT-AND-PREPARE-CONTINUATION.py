"""Terminal audit closeout and current same-ledger continuation bindings, no asset mutation."""
import runpy,json,os
from pathlib import Path
R=Path(__file__).resolve().parent;n=runpy.run_path(str(R/'FRESH-NATIVE-DRIVER.py'));e=n['engine'];q=n['queue']();P=n['PROJECT']
assert json.loads((R/'AUDIT-REPETITION-QUERY-ACTUAL.json').read_text())['result']['candidate_count']==0
for tid,summary,outcome,extra in [
 ('AUDIT-CLOSEOUT-ITERATION-ROUTE','Actual candidate query0; knowledge-only evidence, no evolution or promotion.','SUCCEEDED',{'iteration_route':'knowledge-only'}),
 ('AUDIT-CLOSEOUT-CANDIDATE-HANDOFF','No candidate qualifies; optional handoff skipped without dispatch.','SKIPPED',{}),
 ('AUDIT-CLOSEOUT','Strict7/15/57/9/25371 risky; scoped consumer fixed, raw license manual remains, old Current stale requires same-ledger remediation. Exact redacted store and initial failures retained.','MANUAL_CHECK',{})]:
 q=n['queue']();assert q['tasks'][tid]['status']=='READY';v={'schema_version':e.RESULT_SCHEMA,'task_id':tid,'outcome':outcome,'redacted_summary':summary,'evidence_refs':[str((R/'PRE151800-FROZEN-SEVEN.json').relative_to(P)),str((R/'AUDIT-REPETITION-QUERY-ACTUAL.json').relative_to(P))],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False,**extra};e.validate_result(v,tid,q['tasks'][tid],q);q=e.claim_task(n['QUEUE'],tid,'sol-primary',180,q['revision']);rp=R/(tid+'.json');rp.write_text(json.dumps(v,indent=2)+'\n');rp.chmod(0o600);q=e.complete_task(n['QUEUE'],tid,rp,q['revision']);print(tid,q['revision'],flush=True)
post=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261002-151801';b=e.continuation_authorization_bindings(q,post,n['QUEUE']);bp=R/'SAME-QUEUE-CONTINUATION-BINDINGS-102.json';bp.write_text(json.dumps(b,indent=2)+'\n');bp.chmod(0o600);print(json.dumps({'revision':q['revision'],'bindings_sha256':e.sha256_path(bp),'post':str(post)}))
