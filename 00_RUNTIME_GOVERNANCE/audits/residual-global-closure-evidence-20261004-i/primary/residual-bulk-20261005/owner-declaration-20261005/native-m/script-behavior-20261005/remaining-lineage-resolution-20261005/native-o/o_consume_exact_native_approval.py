import sys,json,importlib.util,hashlib
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D=Path(__file__).parent
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-component-lineage-successor-o.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
s=importlib.util.spec_from_file_location('o_native_exact_approval',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(P),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/ROOT-LINEAGE-O-V8-CURRENT-PROFILE-ENVELOPE.json','envelope_sha256':'293ca68200f75a3c2cb979c85ffb7e200eaf33cdbd8f023d11bf14bede9a2f97'}
name=sys.argv[1];a=Path(sys.argv[2]);h=sys.argv[3];rev=int(sys.argv[4]);assert a.parent==P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations' and m.sha256_file(a)==h
q=m.load_queue(Q);assert q['revision']==rev and q['tasks'][name]['status']=='WAITING_APPROVAL'
f=D/(name+'-APPROVAL-'+str(rev)+'-ACTUAL-RECEIPT.json');assert not f.exists()
before=m.sha256_file(Q);q=m.approve_task(Q,name,a,rev)
f.write_text(json.dumps({'task_id':name,'revision':q['revision'],'queue_pre_sha256':before,'queue_post_sha256':m.sha256_file(Q),'approval_path':str(a),'approval_sha256':h,'record':q['tasks'][name]},indent=2)+'\n')
print(q['revision'],m.sha256_file(Q),m.sha256_file(f))
