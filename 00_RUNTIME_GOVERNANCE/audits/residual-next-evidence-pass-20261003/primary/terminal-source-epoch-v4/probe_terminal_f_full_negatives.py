import sys,importlib.util,json,copy,hashlib,traceback
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');o=p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/terminal-source-epoch-candidate';sys.path.insert(0,str(o));sys.path.insert(0,str(p/'scripts'))
s=importlib.util.spec_from_file_location('terminal_f_candidate',o/'task_queue.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(p),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json','envelope_sha256':'373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d'}
qpath=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json';before=qpath.read_bytes();q=json.loads(before);results=[]
def case(name,fn):
 try: value=fn();results.append({'case':name,'returned':str(value),'exception':None})
 except Exception as e: results.append({'case':name,'exception':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()})
case('terminal_actual',lambda:m.validate_queue_termination_source(q,qpath))
case('active_handler',lambda:m.handler_argv(q,'VERIFY-PACKAGE-FRESHNESS',qpath))
t=copy.deepcopy(q);t['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']['profile_binding']['note_sha256']='0'*64
case('tamper_note',lambda:m.handler_argv(t,'VERIFY-PACKAGE-FRESHNESS',qpath,_terminal_v8_argv_context=m._terminal_v8_argv_replay_context(t,qpath)))
for name,change in [('lease',lambda x:x['tasks']['VERIFY-PACKAGE-FRESHNESS'].update(lease={'test':True})),('noncloseout',lambda x:x.update(current_stage='VERIFY')),('active_task',lambda x:x['tasks']['VERIFY-PACKAGE-FRESHNESS'].update(status='READY'))]:
 t=copy.deepcopy(q);change(t);case(name,lambda t=t:m._terminal_v8_argv_replay_context(t,qpath))
for name,change in [('lease_full',lambda x:x['tasks']['VERIFY-PACKAGE-FRESHNESS'].update(lease={'test':True})),('noncloseout_full',lambda x:x.update(current_stage='VERIFY')),('active_task_full',lambda x:x['tasks']['VERIFY-PACKAGE-FRESHNESS'].update(status='READY'))]:
 t=copy.deepcopy(q);change(t);case(name,lambda t=t:m.validate_queue_termination_source(t,qpath))
t=copy.deepcopy(q);t['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']['profile_binding']['runtime_manifest_sha256']='0'*64
case('frozen_manifest_binding_tamper',lambda:m.handler_argv(t,'VERIFY-PACKAGE-FRESHNESS',qpath,_terminal_v8_argv_context=m._terminal_v8_argv_replay_context(t,qpath)))
oldcontext=dict(m.V8_ROOT_PROFILE_CONTEXT);m.V8_ROOT_PROFILE_CONTEXT['envelope_sha256']='0'*64
case('wrong_root_envelope_sha',lambda:m.validate_queue_termination_source(q,qpath))
m.V8_ROOT_PROFILE_CONTEXT=oldcontext
result={'candidate_engine_sha256':hashlib.sha256((o/'task_queue.py').read_bytes()).hexdigest(),'results':results,'queue_before_sha256':hashlib.sha256(before).hexdigest(),'queue_after_sha256':hashlib.sha256(qpath.read_bytes()).hexdigest(),'source_writes':False,'queue_writes':False};(o/'FOCUSED-READONLY-FULL-NEGATIVES.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps([{k:v for k,v in r.items() if k!='traceback'} for r in results],indent=2))
