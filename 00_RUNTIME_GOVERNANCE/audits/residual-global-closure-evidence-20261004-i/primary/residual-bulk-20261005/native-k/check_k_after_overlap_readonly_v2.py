import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/native-k';E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-residual-bulk-source4-successor-k.json';before=Q.read_bytes();sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('k_overlap_supplement_v2',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);q=m.load_queue(Q);assert q['revision']==163 and not any(r.get('lease') for r in q['tasks'].values())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((O/'K-POST-DOMAINS-ACTUAL-SOURCE-READSET.json').read_text());assert all(sha(Path(p))==h for p,h in manifest['readset'].items())
completed10=next(e for e in q['events']if e.get('task_id')=='VERIFY-POST-AUDIT-G10'and e['event']=='COMMAND_COMPLETED');proof=[];early=[]
for name in ['VERIFY-POST-AUDIT-PREFLIGHT']+['VERIFY-POST-AUDIT-G'+str(n).zfill(2)for n in range(1,16)]:
 r=q['tasks'][name];assert r['status']in {'SUCCEEDED','MANUAL_CHECK'}and r['attempts']==1
 for dep in r['definition']['depends_on']:assert q['tasks'][dep]['status']in {'SUCCEEDED','MANUAL_CHECK','SKIPPED'}
 if name=='VERIFY-POST-AUDIT-G10':
  f=O/(name+'-NATIVE-RECEIPT.json');v=json.loads(f.read_text());assert m.canonical_json(v['record'])==m.canonical_json(r);ce=r['command_evidence'];assert ce['exit_code']==0
  for ext in ['stdout','stderr']:assert sha(O/(name+'-command1.'+ext))==ce[ext+'_sha256']
  validation='native full load_queue accepted command record; actual CE/full stdoutstderr match (native command result evidence_refs empty, not external-result validator shape)'
 else:
  f=O/(name+'-K-RESULT.json');v=json.loads(f.read_text());m.validate_result(v,name,r,q);assert m.canonical_json(v)==m.canonical_json(r['result']);validation='actual original producer result equals ledger; native result validator PASS'
  if name!='VERIFY-POST-AUDIT-PREFLIGHT':
   done=next(e for e in q['events']if e.get('task_id')==name and e['event']=='TASK_COMPLETED')
   if done['seq']<completed10['seq']:early.append({'task':name,'completed_seq':done['seq'],'completed_at':done['timestamp'],'depends_on_G10':'VERIFY-POST-AUDIT-G10'in r['definition']['depends_on']})
 proof.append({'task':name,'status':r['status'],'attempt':r['attempts'],'record_sha256':m.sha256_bytes(m.canonical_json(r)),'evidence_sha256':sha(f),'validation':validation})
env=json.loads((P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/ROOT-BULK-K-V8-CURRENT-PROFILE-ENVELOPE.json').read_text());assert all(sha(P/f)==h for f,h in env['implementation_hashes'].items());parent=q['tasks']['REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS']['definition']['finding_binding'];current=parent['target_realpaths'][:6];assert all(sha(Path(f))==parent['current_pre_hashes'][f]for f in current)
assert Q.read_bytes()==before
out={'schema':'paishu/k-post-writer-overlap-supplement-v2','queue_revision':163,'queue_sha256':sha(Q),'full_native_queue_validation':'PASS','events_sha256':m.sha256_bytes(m.canonical_json(q['events'])),'all_tasks_sha256':m.sha256_bytes(m.canonical_json(q['tasks'])),'records':proof,'domains_completed_while_G10_running':early,'G10_completed':completed10,'final_dependency_and_evidence_hash_checks':'PASS','four_implementations_unchanged':True,'Current6_approved_prestate_unchanged':True,'Source_inputs_readset_unchanged':True,'execution_protocol_accepted':False,'no_history_rewrite_or_task_replay':True,'past_readiness_not_backfilled':True,'supplement_boundary':'Final evidence exists and is valid now; original14 domain records completed before G10. None of those catalog definitions depend on G10. This does not excuse concurrent writer discipline. All future launches wait preceding process completion.'};f=O/'K-POST-WRITER-OVERLAP-SUPPLEMENT-v2.json';assert not f.exists();f.write_text(json.dumps(out,indent=2)+'\n');print(sha(f),len(early))
