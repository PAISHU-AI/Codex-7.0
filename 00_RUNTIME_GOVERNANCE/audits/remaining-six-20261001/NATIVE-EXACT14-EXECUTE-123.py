"""Single Root-approved fixed exact14 native transaction. No caller-level retry."""
import runpy,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
approval=HERE/'root-observations/ROOT-EXACT14-READY123-EXECUTION-APPROVAL.json'
assert hashlib.sha256(approval.read_bytes()).hexdigest()=='ff295e13965998d0c674a296e6cfe1e5b9fc4e43e9a8a858472a155b3e33d8d3'
n=runpy.run_path(str(HERE/'NATIVE-DRIVER.py'));e=n['engine'];q=n['queue']();assert q['revision']==123 and q['tasks']['REMEDIATE-REFRESH-MANIFESTS']['status']=='READY'
argv=e.handler_argv(q,'REMEDIATE-REFRESH-MANIFESTS',n['QUEUE']);original=subprocess.run
def record(*a,**k):
 value=a[0] if a else k.get('args');done=original(*a,**k)
 if value==argv:
  for stream in ('stdout','stderr'):
   data=getattr(done,stream)
   if isinstance(data,bytes):(HERE/('REMEDIATE-REFRESH-MANIFESTS.'+stream+'.txt')).write_bytes(data)
 return done
subprocess.run=record
q=e.execute_task(n['QUEUE'],'REMEDIATE-REFRESH-MANIFESTS',123);v=q['tasks']['REMEDIATE-REFRESH-MANIFESTS'];o=HERE/'NATIVE-EXACT14-ACTUAL-RECEIPT-125.json';o.write_text(json.dumps({'revision':q['revision'],'status':v['status'],'command_evidence':v.get('command_evidence'),'result':v.get('result'),'approval_path':str(approval),'approval_sha256':hashlib.sha256(approval.read_bytes()).hexdigest()},indent=2)+'\n');print(q['revision'],v['status']);assert v['status']=='SUCCEEDED'
