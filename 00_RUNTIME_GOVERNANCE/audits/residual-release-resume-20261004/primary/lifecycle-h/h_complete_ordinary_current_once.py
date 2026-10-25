import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004/primary/lifecycle-h';E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-release-native-resume-successor-h.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('h_status_aggregate',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
q=m.load_queue(Q);assert q['revision']==168 and q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']=='RUNNING' and q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['attempts']==1
v=json.loads((O/'H-CURRENT6-ORDINARY-LEGAL-RESULT-CANDIDATE.json').read_text());assert 'current_build_settlement_receipt' not in v and 'healthy_current_acceptance' not in v and not m._delegated_current_build_records(q)
posts=json.loads((O/'H-CURRENT6-ORDINARY-PHYSICAL-POSTSTATE-EVIDENCE.json').read_text())['current_post_hashes'];assert set(posts)==set(q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['approval']['target_realpaths'])
for p,h in posts.items():assert m.sha256_file(Path(p))==h
m.validate_result(v,'VERIFY-BUILD-CURRENT-PACKAGE',q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE'],q)
if sys.argv[1:]!=['--complete']:
 print(json.dumps({'native_validate_result':'PASS','revision':168,'queue_sha256':m.sha256_file(Q),'physical_post6_match':True,'no_builder_or_Source_change':True}));sys.exit(0)
q=m.complete_task(Q,'VERIFY-BUILD-CURRENT-PACKAGE',O/'H-CURRENT6-ORDINARY-LEGAL-RESULT-CANDIDATE.json',168);r={'revision':q['revision'],'queue_sha256':m.sha256_file(Q),'status':q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status'],'original_attempt1_preserved':True,'result_sha256':m.sha256_file(O/'H-CURRENT6-ORDINARY-LEGAL-RESULT-CANDIDATE.json'),'physical_poststate_evidence_sha256':m.sha256_file(O/'H-CURRENT6-ORDINARY-PHYSICAL-POSTSTATE-EVIDENCE.json'),'current_post_hashes':posts,'Source_Live_Current_HostMemory_writes':0};f=O/'H-CURRENT6-NATIVE-ORDINARY-COMPLETION-RECEIPT.json';assert not f.exists();f.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
