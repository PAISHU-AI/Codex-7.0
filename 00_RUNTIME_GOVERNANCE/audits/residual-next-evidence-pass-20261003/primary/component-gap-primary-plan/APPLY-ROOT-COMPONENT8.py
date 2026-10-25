"""Apply only the independently approved eight documentation/notice targets."""
from pathlib import Path
import hashlib,json,os,stat,tempfile
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/component-gap-primary-plan'
AUTH=P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/root-observations/ROOT-EXACT-COMPONENT8-APPROVAL.json'
AUTH_SHA='a168a60a9054789eb17d5d47fbe447fad2005eaf41915d43ff63cff39847e875'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def preflight(row):
 path=Path(row['target']);assert path.is_relative_to(P/'portable-runtime/.codex/skills')
 assert path.parent.is_dir()
 for ancestor in [path]+list(path.parents):
  if ancestor==P.parent:break
  assert not ancestor.is_symlink(),str(ancestor)
 if row['expected_absent']:assert not path.exists()
 else:assert path.is_file() and sha(path)==row['expected_pre_hash'] and stat.S_IMODE(path.stat().st_mode)==int(row['mode'],8)
 assert sha(Path(row['candidate']))==row['expected_post_hash']
def main():
 assert sha(AUTH)==AUTH_SHA
 auth=json.loads(AUTH.read_bytes());assert auth['approved'] is True and auth['environment']==str(P) and len(auth['targets'])==8
 assert sha(Path(auth['candidate_plan']['path']))==auth['candidate_plan']['sha256']
 review=Path(auth['protected_SourceReview']['path']);assert sha(review)==auth['protected_SourceReview']['sha256']
 qbefore=sha(Q)
 for row in auth['targets']:preflight(row)
 written=[]
 try:
  for row in auth['targets']:
   preflight(row);path=Path(row['target']);data=Path(row['candidate']).read_bytes()
   fd,name=tempfile.mkstemp(prefix='.component8-',dir=path.parent)
   try:
    with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),int(row['mode'],8))
    preflight(row);os.replace(name,path)
   finally:
    if os.path.exists(name):os.unlink(name)
   assert sha(path)==row['expected_post_hash'];written.append({'path':str(path),'sha256':sha(path),'mode':stat.S_IMODE(path.stat().st_mode)})
  assert sha(review)==auth['protected_SourceReview']['sha256'] and sha(Q)==qbefore
  receipt={'status':'passed','root_authorization_sha256':AUTH_SHA,'actual8':written,'SourceReview_sha256':sha(review),'rights_counts':[206,77,55],'old_queue_sha256_before':qbefore,'old_queue_sha256_after':sha(Q),'Live_Current_Queue_HostMemory_writes':False,'scope':'bounded notices/docs only; unresolved rights and historical font package limits retained'}
 except Exception as e:
  receipt={'status':'failed','exception':str(e),'already_written':written,'root_authorization_sha256':AUTH_SHA};(O/'COMPONENT8-ACTUAL-FAILURE.json').write_text(json.dumps(receipt,indent=2)+'\n');raise
 (O/'COMPONENT8-ACTUAL-CAS-RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'status':receipt['status'],'targets':len(written),'receipt_sha256':sha(O/'COMPONENT8-ACTUAL-CAS-RECEIPT.json'),'rights_counts':[206,77,55],'q_unchanged':sha(Q)==qbefore}))
if __name__=='__main__':main()
