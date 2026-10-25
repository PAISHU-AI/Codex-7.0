#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,shutil,stat,subprocess,tempfile
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-reference-body-overlay-capture-v14-20260824';V13=AUD/'current-v2-reference-body-validator-v13-20260824';BLOCK=V13/'REFERENCE-BODY-OVERLAY-VALIDATION-COMBINED-BLOCKER.json';VALID=V13/'reference_body_validator.py';CONTRACT=V13/'REFERENCE-BODY-VALIDATOR-CONTRACT.json';TEST=V13/'test_reference_body_validator.py';CANDROOT=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json';CURRENT=PROJECT/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip';RECEIPT=ROOT/'OVERLAY-RESULT-RECEIPT.json'
EXPECTED={'b':'34818a504b979709881065fb121a81cc4155e2576d6a225096b72da80d622a1d','v':'49e216c04d2184efdad205d5104b6ad7bfcb0d48aa4556f0896e4bff67e95b26','c':'77634bbc4573e4ea073a77e067c849cb5897583edd7aa47aff1290188c858541','t':'58ec456d17d7dab6a37bbbdae23ba63bc88152dc3fc55e3413245ba25d08c3b0','q':'9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf','cur':'211793877ca6ef6d3656d1c5defa73271dbeeef43b87d701b059468fa7948575'}
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def tree(root):
 rows=[]
 for p in sorted(x for x in root.rglob('*') if x.is_file() and not x.is_symlink()):rows.append({'path_sha256':shab(p.relative_to(root).as_posix().encode()),'sha256':sha(p),'mode':f'{stat.S_IMODE(p.stat().st_mode):04o}'})
 return shab(canon(rows))
def main():
 for p,k in ((BLOCK,'b'),(VALID,'v'),(CONTRACT,'c'),(TEST,'t'),(QUEUE,'q'),(CURRENT,'cur')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 md=next(CANDROOT.rglob('*.md'));rel=md.relative_to(CANDROOT);parts=rel.parts;i=parts.index('skills');skill=PROJECT/Path(*parts[:i+2]);sub=Path(*parts[i+2:]);results=[]
 token=lambda mode:['python3','<VALIDATOR>','--contract','<CONTRACT>','--source','<OVERLAY_SOURCE>','--candidate','<OVERLAY_TARGET>','--mode',mode]
 with tempfile.TemporaryDirectory(prefix='v14-overlay-',dir='/private/tmp') as td:
  for mode in ('baseline','candidate'):
   overlay=Path(td)/mode;shutil.copytree(skill,overlay)
   source=overlay/sub;target=source
   if mode=='candidate':target.write_bytes(md.read_bytes());os.chmod(target,stat.S_IMODE(md.stat().st_mode))
   argv=['python3',str(VALID),'--contract',str(CONTRACT),'--source',str(overlay/sub if mode=='baseline' else skill/sub),'--candidate',str(target),'--mode',mode]
   # Contract binds canonical source hash, so candidate mode uses canonical source and overlay candidate.
   if mode=='baseline':argv=['python3',str(VALID),'--contract',str(CONTRACT),'--source',str(skill/sub),'--candidate',str(skill/sub),'--mode','baseline']
   r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE);parsed={'error_class':'OUTPUT_PARSE','error_count':1}
   try:
    x=json.loads(r.stdout);parsed={'error_class':x.get('error_class','OUTPUT_PARSE'),'error_count':x.get('error_count',1)}
   except Exception:pass
   results.append({'mode':mode,'overlay_tree_digest':tree(overlay),'argv_sha256':shab(canon(token(mode))),'return_code':r.returncode,'error_class':parsed['error_class'],'error_count':parsed['error_count'],'stdout_sha256':shab(r.stdout),'stdout_bytes':len(r.stdout),'stderr_sha256':shab(r.stderr),'stderr_bytes':len(r.stderr),'raw_output_emitted':False})
 receipt={'schema_version':'paishu-rule-governor/reference-body-overlay-result-receipt-v1','status':'CAPTURED','validator_sha256':EXPECTED['v'],'contract_sha256':EXPECTED['c'],'candidate_set_digest':'f0029c58244ea04981f03be1cab022a59a8016d42c511e9419b606570d1b7d0b','results':results,'run_count':2,'retry_count':0,'raw_output_emitted':False};fd=os.open(RECEIPT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(receipt));os.fsync(fd)
 finally:os.close(fd)
 base,cand=results
 if base['return_code']!=0:status='BASELINE_TRANSACTION_VALIDATOR';name='BASELINE-TRANSACTION-VALIDATOR-BLOCKER.json'
 elif cand['return_code']!=0:status='CANDIDATE_TRANSACTION_VALIDATOR';name='CANDIDATE-TRANSACTION-VALIDATOR-BLOCKER.json'
 else:status='PASS';name='REFERENCE-BODY-VALIDATION-RECEIPT.json'
 out={'schema_version':'paishu-rule-governor/reference-body-overlay-decision-v1','status':status,'result_receipt_sha256':sha(RECEIPT),'baseline_return_code':base['return_code'],'baseline_error_class':base['error_class'],'candidate_return_code':cand['return_code'],'candidate_error_class':cand['error_class'],'raw_output_emitted':False,'queue_sha256':EXPECTED['q'],'current_zip_sha256':EXPECTED['cur']};op=ROOT/name;op.write_bytes(canon(out));os.chmod(op,0o600)
 print(json.dumps({'ok':True,'result_receipt_sha256':sha(RECEIPT),'decision_sha256':sha(op),'decision_status':status,'baseline_return_code':base['return_code'],'baseline_error_class':base['error_class'],'candidate_return_code':cand['return_code'],'candidate_error_class':cand['error_class'],'raw_output_emitted':False},sort_keys=True))
if __name__=='__main__':main()
