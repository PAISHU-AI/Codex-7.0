"""Root-approved evidence/ledger prefix only; no asset application."""
import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/primary/lifecycle-g';E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-residual-license-host-successor-g.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('g_native_plan_prefix',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
q=m.load_queue(Q);assert q['revision']==103
q=m.enqueue_findings(Q,Path(q['audit_directory'])/'FINDINGS.jsonl',103);assert q['revision']==104
assert set(m.actionable_finding_records(q))=={'G15-CURRENT-PACKAGE-FRESHNESS'}
plan={'schema_version':m.RESULT_SCHEMA,'task_id':'REMEDIATE-PLAN','outcome':'SUCCEEDED','redacted_summary':'Only G15 Current freshness actionable: exact6 catalog ZIP-first plus canonical required14. Root Source9/Snapshot e38/Live9 independently applied; do not self-apply. G08 intrinsic manual_only/zero targets. Physical14/Current6 require new Root exact and platform approval; no prior-run approval inheritance.','evidence_refs':['fresh-audit:'+q['audit_lineage']['artifact_set_sha256'],'Root-G-Source9:7b4b384f538319a69f91c4b890dadc2e9a2c30052d7c2e94151be9af053a9972'],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
for v in [plan,json.loads((O/'G-TARGET20-PREPARED-CANDIDATE.json').read_text())]:
 name=v['task_id'];assert q['tasks'][name]['status']=='READY'
 if name=='REMEDIATE-TARGET-BINDINGS':
  for p,h in v['finding_bindings'][0]['current_pre_hashes'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
 f=O/(name+'-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n');m.validate_result(v,name,q['tasks'][name],q);q=m.claim_task(Q,name,'g-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision']);(O/(name+'-COMPLETION-RECEIPT.json')).write_text(json.dumps({'revision':q['revision'],'queue_sha256':hashlib.sha256(Q.read_bytes()).hexdigest(),'record':q['tasks'][name]},indent=2)+'\n')
f=O/'G-ACTUAL-PLAN-TARGET-BINDINGS-RECEIPT.json';f.write_text(json.dumps({'revision':q['revision'],'queue_sha256':hashlib.sha256(Q.read_bytes()).hexdigest(),'plan_digest':q['plan_digest'],'finding_bindings':{k:m.remediation_binding(r['definition']) for k,r in q['tasks'].items() if m.remediation_binding(r['definition'])},'asset_mutation':False},indent=2)+'\n');print(q['revision'],hashlib.sha256(f.read_bytes()).hexdigest())
