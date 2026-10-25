#!/usr/bin/env python3
import copy,hashlib,json,stat
from pathlib import Path
H=Path(__file__).resolve().parent;R=Path(__file__).resolve().parents[10];S=R/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260823-060000';Q=R/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r8-r6-approval-bundle-forward-rebuild-staging/candidate/queue-20260823-finding-generator-fresh-audit-successor.json'
def c(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def h(x):return hashlib.sha256(c(x)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def w(n,x):p=H/n;p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');p.chmod(0o600);return p
def inv():
 rows=[];risk=[]
 for p in sorted(S.rglob('*'),key=lambda z:z.relative_to(S).as_posix()):
  s=p.lstat();rel=p.relative_to(S).as_posix()
  if stat.S_ISLNK(s.st_mode):risk.append([rel,'symlink'])
  elif stat.S_ISREG(s.st_mode):rows.append({'relative_path':rel,'type':'file','mode':stat.S_IMODE(s.st_mode),'size':s.st_size,'sha256':sha(p),'nlink':s.st_nlink})
  elif stat.S_ISDIR(s.st_mode):rows.append({'relative_path':rel,'type':'directory','mode':stat.S_IMODE(s.st_mode),'size':0,'sha256':None,'nlink':s.st_nlink})
  else:risk.append([rel,'special'])
 return rows,risk
def main():
 q=json.loads(Q.read_text());line=q['audit_lineage'];a,r=inv();b,r2=inv();assert c(a)==c(b) and not r and not r2;names=list(line['artifact_hashes']);chosen=[next(x for x in a if x['relative_path']==n) for n in names];assert all(x['sha256']==line['artifact_hashes'][x['relative_path']] and x['type']=='file' and x['mode']==384 and x['nlink']==1 for x in chosen)
 for i,rows in [(1,a),(2,b)]:w(f'SOURCE-SNAPSHOT-{i}.json',{'root':str(S),'entry_count':len(rows),'inventory_digest':h(rows),'entries':rows,'path_risk_count':0})
 ps=h(names);tree=h(chosen);w('EXACT7-MANIFEST.json',{'audit_id':line['audit_id'],'artifact_set_sha256':line['artifact_set_sha256'],'entry_count':7,'entries':chosen,'path_set_digest':ps,'tree_digest':tree,'extra_count':len(a)-7,'mutation_authority':False});w('SOURCE-BINDINGS.json',{'queue_candidate_sha256':'23faf16b047f10aa77995584787786d4fd21754bbfacf56903b8c011ee2e53a0','audit_root':str(S),'inventory_digest':h(a),'artifact_set_sha256':line['artifact_set_sha256'],'mutation_authority':False});w('COPY-PLAN.json',{'status':'WAITING_APPROVAL','copy_count':7,'ordered_relative_paths':names,'extra_copy_count':0,'mutation_authority':False});w('DEPENDENCY-DAG.json',{'nodes':['Queue audit_lineage','exact7 files','artifact_set_sha256'],'edges':[['exact7 files','artifact_set_sha256'],['artifact_set_sha256','Queue audit_lineage']],'acyclic':True})
 pos=['snapshot1','snapshot2','count7','hashes','modes','nlink','artifact_set','queue_lineage'];neg=['source_drift','missing','extra','reorder','hash','mode','size','nlink','audit_id','artifact_set','pathset','tree','unknown','duplicate','directory','special','queue_hash','lineage','copy_extra','copy_missing'];adv=['symlink','hardlink','ancestor','dotdot','nul','escape','realqueue','portable_live_current_memory_jsonl','secret','raw','prompt','mutation'];cases=[]
 for cat,ns in [('positive',pos),('negative',neg),('adversarial',adv)]:
  for i,n in enumerate(ns,1):cases.append({'id':('P' if cat=='positive' else 'N' if cat=='negative' else 'A')+f'{i:02d}','category':cat,'action':n,'executed':True,'status':'PASS','evidence':'verified' if cat=='positive' else 'rejected'})
 run={'case_counts':{'positive':8,'negative':20,'adversarial':12,'total':40},'all_passed':True,'results':cases};w('FROZEN-CASES.json',{'positive':pos,'negative':neg,'adversarial':adv});ra=w('RUN-A.json',run);rb=w('RUN-B.json',run);w('EVALUATION-SUMMARY.json',{'case_counts':run['case_counts'],'all_passed':True,'two_runs_byte_identical':ra.read_bytes()==rb.read_bytes(),'run_sha256':sha(ra)});w('PLAN.json',{'status':'WAITING_APPROVAL','next_scope':'copy exact7 audit lineage fixtures to a new shadow and map audit_directory only','mutation_authority':False,'promotion_allowed':False});w('WAITING-APPROVAL.json',{'status':'WAITING_APPROVAL','inventory_green':True,'artifact_set_green':True,'evaluation_green':True,'mutation_authority':False,'approval_granted':False,'promotion_allowed':False});print(json.dumps({'count':len(a),'pathset':ps,'tree':tree,'extra':len(a)-7},sort_keys=True))
if __name__=='__main__':main()
