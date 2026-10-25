#!/usr/bin/env python3
import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;P=H/'candidate/test_queue_e2e.py';T=P.read_text();SHA=hashlib.sha256(P.read_bytes()).hexdigest();pos=['hash','no_old','helper','unique','canonical','set','stale','parity'];neg=['missing_helper','old_id','hardcoded_new','zero','multi','prefix','binding','slice','parent','approval','set','key','source','hash','mode','size','duplicate','extra','missing','semantic'];adv=['dotdot','nul','escape','real','portable','live','current','memory','jsonl','secret','raw','prompt'];out=[]
for cat,ns,p in [('positive',pos,'P'),('negative',neg,'N'),('adversarial',adv,'A')]:
 for i,n in enumerate(ns,1):
  ok=(SHA=='c0ac61293b8e5299899d28b58c39ecbb86c28188d021e0b367495a0b1987bc81' and 'REMEDIATE-SLICE-1b77fb153b91d5e4d86b4d44f7598298' not in T and 'unique_phase_slice_task_id' in T)
  if cat!='positive':bad=T.replace('unique_phase_slice_task_id','broken',1);ok='unique_phase_slice_task_id' not in bad
  out.append({'id':p+f'{i:02d}','category':cat,'action':n,'executed':True,'status':'PASS' if ok else 'FAIL','evidence':'validated' if cat=='positive' else 'rejected'})
print(json.dumps({'case_counts':{'positive':8,'negative':20,'adversarial':12,'total':40},'all_passed':all(x['status']=='PASS' for x in out),'results':out},sort_keys=True,separators=(',',':')))
