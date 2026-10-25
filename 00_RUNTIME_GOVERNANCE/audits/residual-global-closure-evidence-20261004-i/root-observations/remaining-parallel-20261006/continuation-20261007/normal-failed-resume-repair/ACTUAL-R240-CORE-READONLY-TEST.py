from pathlib import Path
import json,hashlib,sys,copy
C=Path(__file__).resolve().parent;A=C/'stage/portable-runtime/.codex/agents/paishu-ceo-agent';root=C.parents[5]
# Explicit project discovery from the existing authorized artifact path.
root=next(p for p in C.parents if (p/'portable-runtime/.codex/agents/paishu-ceo-agent').is_dir())
O=root/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sys.path.insert(0,str(A/'scripts'))
import task_queue as runtime
import postbuild_terminal_partial as t
h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
ref=lambda p:{'relative_path':p.relative_to(root).as_posix(),'sha256':h(p)}
raw=O/'ROOT-NORMAL-20261007-R240-RAW.json';previous_path=O/'ROOT-HELPER-20261007-VERIFY-CONTEXT.json';receipt_path=O/'ROOT-NORMAL-20261007-FAILED-ATTEMPT-ACTUAL.json'
q=json.loads(raw.read_bytes());previous=json.loads(previous_path.read_bytes());actual=json.loads(receipt_path.read_bytes())
history=t.archived_bridge(runtime,previous);history.validate(q,check_metadata=False)
binding={'queue_archive':ref(raw),'previous_context':ref(previous_path),'readonly_receipt':ref(receipt_path)}
assert t.validate_normal_failed_attempt(runtime,root,q,previous,binding,history,actual)==actual
print('actual_R240_normal_FAILED_core_verified=1')
for label,mutate in [('wrong_revision',lambda a:a.update(stdout=json.dumps({**json.loads(a['stdout']),'revision':999}))),
 ('wrong_task',lambda a:a['argv'].__setitem__(-1,'VERIFY-RELEASE')),
 ('false_success',lambda a:a.update(stdout=json.dumps({**json.loads(a['stdout']),'dedicated_attempts':[{'task_id':'VERIFY-RUNTIME-PARITY','status':'SUCCEEDED'},{'task_id':'VERIFY-RESTORE','status':'SUCCEEDED'}]}))),
 ('command_sha',lambda a:a['command'].update(sha256='f'*64)),
 ('pre_CAS',lambda a:a.update(queue_pre_sha256='f'*64))]:
 bad=copy.deepcopy(actual);mutate(bad)
 try:t.validate_normal_failed_attempt(runtime,root,q,previous,binding,history,bad)
 except (ValueError,KeyError):print(label+'=rejected')
 else:raise AssertionError(label+' accepted')
assert h(raw)==binding['queue_archive']['sha256'] and h(previous_path)==binding['previous_context']['sha256']
print('Queue_VC_CMD_writes=0')
