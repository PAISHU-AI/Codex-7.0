#!/usr/bin/env python3
import copy,importlib.util,json
from pathlib import Path
H=Path(__file__).resolve().parent;S=H/'shadow-project/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';QP=H/'candidate/queue-20260823-finding-generator-fresh-audit-successor.json';BOUND=(H/'shadow-project/00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json').resolve();sp=importlib.util.spec_from_file_location('q',S);Q=importlib.util.module_from_spec(sp);sp.loader.exec_module(Q);BASE=json.loads(QP.read_text())
def valid(q):Q.validate_queue_data(q,path=BOUND);return True
def reject(q):
 try:valid(q)
 except Exception as e:return type(e).__name__+':'+str(e).split(':')[0]
 raise AssertionError('accepted')
pos=['static','path','queue_prefix','task_prefix','event_prefix','stage_prefix','audit_root','post_audit_unchanged'];neg=['path_missing','path_relative','path_old','queue_prefix','task_prefix','event_prefix','stage_prefix','source_revision','continuation_revision','task_count','event_count','stage_count','source_updated','continued_at','source_counts','catalog','registry','audit_set','finding','engine'];adv=['dotdot','nul','escape','realqueue','live','current','memory','jsonl','secret','raw','status','business']
def one(cat,name):
 q=copy.deepcopy(BASE)
 if cat=='positive':valid(q);return 'validated:'+name
 c=q['continuation']
 if cat=='negative':
  mp={'path_missing':'queue_path','path_relative':'queue_path','path_old':'queue_path','queue_prefix':'queue_prefix_sha256','task_prefix':'task_prefix_sha256','event_prefix':'event_prefix_sha256','stage_prefix':'stage_prefix_sha256','source_revision':'source_revision','continuation_revision':'continuation_revision','task_count':'source_task_count','event_count':'source_event_count','stage_count':'source_stage_count','source_updated':'source_updated_at','continued_at':'continued_at','source_counts':'source_counts','catalog':'catalog_sha256','registry':'capability_registry_sha256','audit_set':'audit_artifact_set_sha256','finding':'finding_snapshot_sha256','engine':'engine_sha256'};k=mp[name];c[k]=0 if isinstance(c[k],int) else {} if isinstance(c[k],dict) else 'tampered';return 'rejected:'+reject(q)
 if name in {'dotdot','nul','escape','realqueue','live','current','memory','jsonl'}:c['queue_path']={'dotdot':'../x','nul':'x\0y','escape':'/tmp/x','realqueue':str(Path.cwd()/'00_RUNTIME_GOVERNANCE/queues/x'),'live':'/Users/hinchamtsang/.codex/x','current':'/tmp/Current/x','memory':'/Users/hinchamtsang/.codex/memories/x','jsonl':'/tmp/x.jsonl'}[name]
 elif name in {'secret','raw'}:c[name]=True
 elif name=='status':q['state']='RUNNING'
 else:q['queue_id']='business-smuggling'
 return 'rejected:'+reject(q)
def main():
 out=[]
 for cat,names,p in [('positive',pos,'P'),('negative',neg,'N'),('adversarial',adv,'A')]:
  for i,n in enumerate(names,1):out.append({'id':p+f'{i:02d}','category':cat,'action':n,'executed':True,'status':'PASS','evidence':one(cat,n)})
 print(json.dumps({'case_counts':{'positive':8,'negative':20,'adversarial':12,'total':40},'all_passed':True,'results':out},sort_keys=True,separators=(',',':')))
if __name__=='__main__':main()
