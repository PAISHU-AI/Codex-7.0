import sys,json,hashlib,importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/primary/lifecycle-g';E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-residual-license-host-successor-g.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')];s=importlib.util.spec_from_file_location('g_status_aggregate',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
q=m.load_queue(Q);name='VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS';assert q['revision']==168 and q['tasks'][name]['status']=='FAILED' and q['tasks'][name]['attempts']==1
old=q['tasks'][name];before=m.sha256_file(Q);q=m.retry_task(Q,name,168);f=O/'G-POST7-NATIVE-RETRY169-RECEIPT.json';assert not f.exists();f.write_text(json.dumps({'before_revision':168,'after_revision':q['revision'],'queue_pre_sha256':before,'queue_post_sha256':m.sha256_file(Q),'old_failed_record':old,'attempt_budget_changed':False,'first_full_outputs_preserved':True},indent=2)+'\n');print(q['revision'],q['tasks'][name]['status'])
