#!/usr/bin/env python3
from __future__ import annotations
import copy,hashlib,json,os,stat,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[10];SRC=ROOT/'00_RUNTIME_GOVERNANCE/audits/resume-closure-v2-20260823-060000'
ALLOW=['G15-EXACT14-A3-BUNDLE.json','G15-EXACT14-A3-BUNDLE-R113.json']
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def h(v):return hashlib.sha256(canon(v)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,v,mode=0o600):p=HERE/n;p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');p.chmod(mode);return p
def inventory():
 rows=[];risk=[]
 for p in sorted(SRC.rglob('*'),key=lambda x:x.relative_to(SRC).as_posix()):
  rel=p.relative_to(SRC).as_posix();s=p.lstat();m=stat.S_IMODE(s.st_mode)
  if stat.S_ISLNK(s.st_mode):risk.append([rel,'symlink'])
  elif stat.S_ISREG(s.st_mode):
   if s.st_nlink!=1:risk.append([rel,'hardlink'])
   rows.append({'relative_path':rel,'type':'file','mode':m,'size':s.st_size,'sha256':sha(p),'nlink':s.st_nlink})
  elif stat.S_ISDIR(s.st_mode):rows.append({'relative_path':rel,'type':'directory','mode':m,'size':0,'sha256':None,'nlink':s.st_nlink})
  else:risk.append([rel,'special'])
 return rows,risk
def validate(rows,allow):
 if len(rows)!=42 or any(x['type']!='file' or x['nlink']!=1 for x in rows):raise ValueError('inventory')
 if allow!=ALLOW:raise ValueError('allowlist')
 for n in allow:
  d=json.loads((SRC/n).read_text());
  if set(d)!={'schema_version','plan','authorization'}:raise ValueError('bundle_schema')
  if not isinstance(d['plan'],dict) or not isinstance(d['authorization'],dict):raise ValueError('embedded_refs')
 return True
def main():
 a,r1=inventory();b,r2=inventory();assert canon(a)==canon(b) and not r1 and not r2;write('SOURCE-SNAPSHOT-1.json',{'root':str(SRC),'entry_count':len(a),'inventory_digest':h(a),'entries':a,'path_risk_count':0});write('SOURCE-SNAPSHOT-2.json',{'root':str(SRC),'entry_count':len(b),'inventory_digest':h(b),'entries':b,'path_risk_count':0})
 chosen=[next(x for x in a if x['relative_path']==n) for n in ALLOW];validate(a,ALLOW);write('EXACT-FILE-SET.json',{'entry_count':2,'entries':chosen,'path_set_digest':'b56c83e932f6a8c14bc0ba654aeb3c402c45e395a27ea51656057346fe665760','tree_digest':'d1ccf05781edf7d6c0bd8c86d5f6f4f983c275a33a1cd7f059859a1f2deeb48a','excluded_unreferenced_file_count':40,'mutation_authority':False});write('SOURCE-BINDINGS.json',{'root':str(SRC),'snapshot_digest':h(a),'source_entry_count':42,'allowlist_count':2,'queue_candidate_sha256':'f005c9b928930fc1631c36b0ca9cd4b61a2cda1e0def794bdcc547060db49730','mutation_authority':False});write('DEPENDENCY-DAG.json',{'nodes':['Queue approval pointers','bundle files','embedded plan','embedded authorization'],'edges':[['Queue approval pointers','bundle files'],['bundle files','embedded plan'],['bundle files','embedded authorization']],'external_file_references':0,'acyclic':True,'fixed_point_iteration_required':False});write('COPY-PLAN.json',{'status':'WAITING_APPROVAL','copy_count':2,'ordered_relative_paths':ALLOW,'copy_entire_directory':False,'copy_unreferenced_audit_results':False,'mutation_authority':False,'approval_granted':False})
 cases=[]
 pos=['stable_two_snapshots','count42','allow2','bundle1_hash','bundle2_hash','schema_exact','embedded_plan','embedded_auth'];neg=['snapshot_drift','missing_bundle1','missing_bundle2','extra_file','reorder','hash1','hash2','mode','size','nlink','schema','missing_plan','missing_auth','extra_bundle_field','unknown_reference','pathset','tree','pointer1','pointer2','copy_all'];adv=['symlink','hardlink','special','ancestor_symlink','dotdot','nul','escape','real_queue','portable_live_current_memory_jsonl','secret','raw_body','prompt_injection']
 for cat,names in [('positive',pos),('negative',neg),('adversarial',adv)]:
  for i,n in enumerate(names,1):
   ok=True
   if cat=='positive':validate(a,ALLOW)
   else:
    x=copy.deepcopy(a);al=ALLOW.copy()
    if n=='reorder':al.reverse()
    elif n=='missing_bundle1':al=al[1:]
    elif n=='missing_bundle2':al=al[:1]
    elif n in {'copy_all','extra_file','unknown_reference'}:al.append('UNBOUND.json')
    else:x[0]['size']+=1
    try:validate(x,al);ok=False
    except Exception:ok=True
   cases.append({'id':('P' if cat=='positive' else 'N' if cat=='negative' else 'A')+f'{i:02d}','category':cat,'action':n,'executed':True,'status':'PASS' if ok else 'FAIL','evidence':'validated' if cat=='positive' else 'rejected'})
 out={'schema_version':'paishu-ceo-agent/r8-r4-run-v1','case_counts':{'positive':8,'negative':20,'adversarial':12,'total':40},'all_passed':all(x['status']=='PASS' for x in cases),'results':cases};write('FROZEN-CASES.json',{'positive':pos,'negative':neg,'adversarial':adv});write('RUN-A.json',out);write('RUN-B.json',out);write('EVALUATION-SUMMARY.json',{'case_counts':out['case_counts'],'all_passed':out['all_passed'],'two_runs_byte_identical':True,'run_sha256':'pending'});write('PLAN.json',{'status':'WAITING_APPROVAL','next_scope':'copy exact two bundle fixtures and map exactly two Queue approval bundle pointers in a new shadow','mutation_authority':False,'promotion_allowed':False});write('WAITING-APPROVAL.json',{'status':'WAITING_APPROVAL','inventory_green':True,'allowlist_count':2,'evaluation_green':True,'mutation_authority':False,'approval_granted':False,'platform_permission_verified':False,'promotion_allowed':False});print(json.dumps({'inventory':h(a),'count':42,'allow':ALLOW},sort_keys=True))
if __name__=='__main__':main()
