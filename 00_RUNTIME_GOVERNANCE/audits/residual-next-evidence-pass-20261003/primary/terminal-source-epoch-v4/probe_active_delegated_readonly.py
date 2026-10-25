from pathlib import Path
import importlib.util,sys,json,hashlib,traceback
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');o=p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/terminal-source-epoch-v4';sys.path.insert(0,str(o));sys.path.insert(0,str(p/'scripts'));s=importlib.util.spec_from_file_location('f_v4_active_probe',o/'task_queue.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);qp=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json';before=hashlib.sha256(qp.read_bytes()).hexdigest();q=json.loads(qp.read_bytes());reads=[];targets=set(m.exact14_absolute_targets(q))
def observe(event,args):
 if event=='open' and isinstance(args[0],str) and args[0] in targets:reads.append(args[0])
sys.addaudithook(observe)
rec=next(r for r in q['tasks'].values() if isinstance((r.get('result')or{}).get('delegated_fixed_task_prerequisite'),dict));value=rec['result']['delegated_fixed_task_prerequisite'];out={'stage_engine_sha256':m.engine_sha256(),'task_id':rec['definition']['id'],'context':None,'method':'validate_delegated_fixed_task_prerequisite default None directly'}
try:m.validate_delegated_fixed_task_prerequisite(value,q,rec['definition']['id'],rec);out['result']='passed_actual_current14_poststate'
except Exception as e:out.update(result='denied',exception=type(e).__name__,message=str(e),traceback=traceback.format_exc())
out.update(opened_exact14_paths=reads,all14_actual_read=len(set(reads))==14,queue_before_sha256=before,queue_after_sha256=hashlib.sha256(qp.read_bytes()).hexdigest(),Source_Live_Current_Memory_writes=0)
(o/'ACTIVE-DELEGATED-NONE-ACTUAL-READONLY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items()if k not in ['traceback','opened_exact14_paths']},indent=2))
