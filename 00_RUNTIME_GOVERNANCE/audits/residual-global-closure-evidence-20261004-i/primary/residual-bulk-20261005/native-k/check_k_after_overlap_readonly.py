import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/native-k';E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-residual-bulk-source4-successor-k.json';before=Q.read_bytes();sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('k_after_overlap_readonly',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);q=m.load_queue(Q);assert q['revision']==163 and not any(r.get('lease') for r in q['tasks'].values());proof=[]
for n in range(1,16):
 name='VERIFY-POST-AUDIT-G'+str(n).zfill(2);r=q['tasks'][name];assert r['status'] in {'SUCCEEDED','MANUAL_CHECK'} and r['attempts']==1;m.validate_result(r['result'],name,r,q)
 if n!=10:
  f=O/(name+'-K-RESULT.json');v=json.loads(f.read_text());assert m.canonical_json(v)==m.canonical_json(r['result'])
 else:
  f=O/(name+'-NATIVE-RECEIPT.json');v=json.loads(f.read_text());assert m.canonical_json(v['record'])==m.canonical_json(r)
 proof.append({'task':name,'status':r['status'],'attempt':r['attempts'],'result_sha256':m.sha256_bytes(m.canonical_json(r['result'])),'evidence_sha256':m.sha256_file(f)})
assert Q.read_bytes()==before
out={'schema':'paishu/k-post-writer-overlap-readonly-integrity-v1','queue_revision':163,'queue_sha256':m.sha256_file(Q),'queue_unchanged':True,'all15_results_valid_and_evidence_equal':True,'no_active_lease':True,'records':proof,'observed_overlap':True,'execution_protocol_accepted':False,'repair':'No task replay; current actual result integrity checked; all future writers wait for preceding process completion.'};f=O/'K-POST-WRITER-OVERLAP-INTEGRITY.json';f.write_text(json.dumps(out,indent=2)+'\n');print(m.sha256_file(f))
