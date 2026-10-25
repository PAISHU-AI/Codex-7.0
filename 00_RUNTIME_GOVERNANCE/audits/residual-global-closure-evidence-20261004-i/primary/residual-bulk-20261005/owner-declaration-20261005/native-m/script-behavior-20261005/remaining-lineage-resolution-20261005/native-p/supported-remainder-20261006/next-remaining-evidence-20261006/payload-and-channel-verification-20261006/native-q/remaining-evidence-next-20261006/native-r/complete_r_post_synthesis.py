"""Supported A1 Queue evidence aggregates; no asset writer or authority grant."""
import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p/supported-remainder-20261006/next-remaining-evidence-20261006/payload-and-channel-verification-20261006/native-q/remaining-evidence-next-20261006/native-r')
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
assert hashlib.sha256(E.read_bytes()).hexdigest()=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
s=importlib.util.spec_from_file_location('r_post_synthesis',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
summaries={'VERIFY-POST-AUDIT-SYNTHESIZE':'R real postG10 finished before all fourteen remaining domain records; strict single-session suffix with all actual outcomes and current source14post. Source5 unchanged and Snapshot/Live semantic NOOP, Source95335/8 reused from sameSkill/code window. Current72e590 remains beforebuildstale/G15open and G08 rawMemory unresolved; no physicalmutation.'}
name=sys.argv[1];assert name in summaries
q=m.load_queue(Q);r=q['tasks'][name];assert r['status']=='READY' and r['definition']['action_class']==('A2' if name=='AUDIT-GENERATE-ARTIFACTS' else 'A1')
refs=[]
for dep in r['definition']['depends_on']:
 d=q['tasks'][dep];assert d['status'] in {'SUCCEEDED','MANUAL_CHECK','SKIPPED'}
 refs.append('native:'+dep+':'+((d.get('command_evidence')or{}).get('stdout_sha256')or hashlib.sha256(m.canonical_json(d.get('result'))).hexdigest()))
if name=='AUDIT-GENERATE-ARTIFACTS':
 receipt=O/'R-AUDIT7-CANONICAL-GENERATOR-RECEIPT.json';g=json.loads(receipt.read_text());assert g['exit_code']==0
 refs.append('generator:'+hashlib.sha256(receipt.read_bytes()).hexdigest())
 for filename in ['REMEDIATION-PLAN.md','G01-G15-STATUS.json','GLOBAL-AUDIT-REPORT.md','FINDINGS.jsonl','INVENTORY-PARITY.json','EVIDENCE-INDEX.jsonl','VALIDATION-SUMMARY.md']:
  f=Path(q['audit_directory'])/filename;assert f.is_file()
  refs.append('artifact:'+filename+':'+hashlib.sha256(f.read_bytes()).hexdigest())
v={'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':'SUCCEEDED','redacted_summary':summaries[name],'evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
f=O/(name+'-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n');m.validate_result(v,name,r,q);q=m.claim_task(Q,name,'ceo-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision']);out=O/(name+'-COMPLETION-RECEIPT.json');assert not out.exists();out.write_text(json.dumps({'revision':q['revision'],'record':q['tasks'][name],'queue_sha256':hashlib.sha256(Q.read_bytes()).hexdigest()},indent=2)+'\n');print(json.dumps({'task':name,'status':q['tasks'][name]['status'],'revision':q['revision']}))
