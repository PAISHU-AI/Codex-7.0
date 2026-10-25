#!/usr/bin/env python3
"""One-off Root executor for the frozen146 receipt; never installed as runtime."""
import argparse,hashlib,json,runpy,inspect
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root-approval',type=Path,required=True);p.add_argument('--root-approval-sha256',required=True);p.add_argument('--authorization',type=Path,required=True);a=p.parse_args()
r=Path(__file__).resolve().parent;freeze_path=r/'BUDGET-G14-146-RECOVERY-FREEZE.json';freeze=json.loads(freeze_path.read_text());fsha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert a.root_approval.is_file() and not a.root_approval.is_symlink() and fsha(a.root_approval)==a.root_approval_sha256
approval=json.loads(a.root_approval.read_text());assert approval['decision']=='approved' and approval['approver']=='root-rule-governor';assert approval['freeze_sha256']==fsha(freeze_path);assert approval['caller_sha256']==fsha(Path(__file__).resolve());assert approval['function_sha256']==freeze['function_sha256'];assert approval['queue_sha256']==freeze['queue_sha256'] and approval['queue_revision']==146
assert fsha(a.authorization)==freeze['authorization_candidate_sha256'];queue=Path(freeze['queue_path']);assert fsha(queue)==freeze['queue_sha256'];function_path=Path(freeze['function_source']);assert fsha(function_path)==freeze['function_sha256']
entry=queue.parents[2]/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
# parents[2] is Project root (queues -> 00_RUNTIME_GOVERNANCE -> Project).
import importlib.util,sys
project=Path(json.loads(queue.read_text())['project_root']);entry=project/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';sys.path[:0]=[str(entry.parent),str(project/'scripts')];s=importlib.util.spec_from_file_location('root_exact146_processor',entry);e=importlib.util.module_from_spec(s);sys.modules[s.name]=e;s.loader.exec_module(e)
assert e.engine_sha256()==freeze['engine_sha256'];original=inspect.getsource(e.recover_post_exact14_finalization);assert hashlib.sha256(original.encode()).hexdigest()==freeze['original_function_sha256'];old=freeze['literal_change']['from'];new=freeze['literal_change']['to'];assert original.count(old)==1 and original.replace(old,new)==function_path.read_text()
exec(compile(function_path.read_text(),str(function_path),'exec'),e.__dict__)
result=e.recover_post_exact14_finalization(queue,a.authorization,146,freeze['queue_sha256']);print(json.dumps({'status':'applied','revision':result['revision'],'post_sha256':fsha(queue),'generator_rerun':False,'target_writes':0,'source_engine_written':False}))
