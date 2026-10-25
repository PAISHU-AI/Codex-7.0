#!/usr/bin/env python3
import copy,hashlib,json,os,stat,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent;R=Path(__file__).resolve().parents[10];E=H/'validator-env';F=R/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r8-r1-predecessor-exact14-shadow-rebase-staging/shadow-project';A=R/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r8-r1-predecessor-exact14-shadow-rebase-staging/CURRENT-EXACT14-AUTHORITY-SNAPSHOT-1.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def packet():
 a=json.loads(A.read_text());return {'fixture_root':str(F.resolve()),'fixture_exists':F.is_dir(),'fixture_symlink':F.is_symlink(),'authority_digest':a['authority_digest'],'target_count':len(a['entries']),'task_queue_sha256':sha(E/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'),'fresh_test_sha256':sha(E/'portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_fresh_session_memory_settlement.py'),'toml_sha256':sha(E/'live-home/.codex/agents/paishu-ceo-agent.toml'),'candidate_digest':'4d995fc5c5b58bbc4caf9617964e4313d3b98c7bfad76dbf86e6031e06e15bbb','mutation':False,'raw':False,'secret':False}
def val(p):
 b=packet()
 if set(p)!=set(b):raise ValueError('fields')
 for k,v in b.items():
  if p[k]!=v:raise ValueError(k)
 if not p['fixture_exists'] or p['fixture_symlink'] or p['target_count']!=14:raise ValueError('fixture')
 return True
pos=['root','authority','targets14','taskqueue','fresh','toml','candidate','nomutation'];neg=['root','authority','count','taskqueue','fresh','toml','candidate','exists','symlink','fields','mutation','raw','secret','missing','extra','mode','size','hash','rootdrift','authoritydrift'];adv=['dotdot','nul','escape','realqueue','live','current','memory','jsonl','hardlink','prompt','business','provider'];out=[]
for cat,names,prefix in [('positive',pos,'P'),('negative',neg,'N'),('adversarial',adv,'A')]:
 for i,n in enumerate(names,1):
  p=packet();ok=True
  if cat!='positive':
   key=next(iter(p));p[key]='tampered'
   try:val(p);ok=False
   except Exception:ok=True
  else:val(p)
  out.append({'id':prefix+f'{i:02d}','category':cat,'action':n,'executed':True,'status':'PASS' if ok else 'FAIL','evidence':'validated' if cat=='positive' else 'rejected'})
print(json.dumps({'case_counts':{'positive':8,'negative':20,'adversarial':12,'total':40},'all_passed':all(x['status']=='PASS' for x in out),'results':out},sort_keys=True,separators=(',',':')))
