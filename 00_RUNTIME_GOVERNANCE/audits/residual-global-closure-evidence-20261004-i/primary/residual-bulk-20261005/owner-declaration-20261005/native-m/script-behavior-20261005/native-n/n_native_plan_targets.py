"""Root-approved evidence/ledger prefix only; no asset application."""
import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/native-n';E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-script-behavior-repair-successor-n.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('n_native_plan_prefix',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(P),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/ROOT-OWNER-M-V8-CURRENT-PROFILE-ENVELOPE.json','envelope_sha256':'6f66f3edfb59df09499c77a912e465d24d7e946e63749aae4b3d1b00bc9605c4'}
q=m.load_queue(Q);assert q['revision']==105
assert set(m.selected_actionable_finding_records(q))=={'G15-CURRENT-PACKAGE-FRESHNESS'}
plan={'schema_version':m.RESULT_SCHEMA,'task_id':'REMEDIATE-PLAN','outcome':'SUCCEEDED','redacted_summary':'Only actual G15 selected: catalog ZIP-first Current6 plus canonical14. Root accepted Source2 script fixes and unchanged ownership227/Snapshot7c606/Source-Live Skill parity; no replay. G08 Root report-only omitted/no targets. Physical14/Current6 require precise fresh Root/platform authority.','evidence_refs':['fresh-audit:'+q['audit_lineage']['artifact_set_sha256'],'Root-N-strict7:actual-native-validator-result'],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
for v in [plan,json.loads((O/'N-TARGET20-PREPARED-CANDIDATE.json').read_text())]:
 name=v['task_id'];assert q['tasks'][name]['status']=='READY'
 if name=='REMEDIATE-TARGET-BINDINGS':
  for p,h in v['finding_bindings'][0]['current_pre_hashes'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
 f=O/(name+'-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n');m.validate_result(v,name,q['tasks'][name],q);q=m.claim_task(Q,name,'n-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision']);(O/(name+'-COMPLETION-RECEIPT.json')).write_text(json.dumps({'revision':q['revision'],'queue_sha256':hashlib.sha256(Q.read_bytes()).hexdigest(),'record':q['tasks'][name]},indent=2)+'\n')
f=O/'N-ACTUAL-PLAN-TARGET-BINDINGS-RECEIPT.json';f.write_text(json.dumps({'revision':q['revision'],'queue_sha256':hashlib.sha256(Q.read_bytes()).hexdigest(),'plan_digest':q['plan_digest'],'finding_bindings':{k:m.remediation_binding(r['definition']) for k,r in q['tasks'].items() if m.remediation_binding(r['definition'])},'asset_mutation':False},indent=2)+'\n');print(q['revision'],hashlib.sha256(f.read_bytes()).hexdigest())
