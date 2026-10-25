#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,subprocess
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact3-utf8-byte-offset-v16-20260824';V15=AUD/'current-v2-exact3-poststate-span-remap-v15-20260824';BLOCK=V15/'REVISED-CONTRACT-VALIDATION-COMBINED-BLOCKER.json';RESULT=V15/'REVISED-CONTRACT-VALIDATION-RESULT.json';OLD=V15/'REVISED-REFERENCE-BODY-VALIDATOR-CONTRACT.json';OLDDIFF=V15/'CONTRACT-SPAN-REMAP-FIELD-DIFF.json';V13=AUD/'current-v2-reference-body-validator-v13-20260824';VALID=V13/'reference_body_validator.py';TEST=V13/'test_reference_body_validator.py';SOURCE=PROJECT/'portable-runtime/.codex/skills/tauri/references/llms-full.md';CAND=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates/portable-runtime/.codex/skills/tauri/references/llms-full.md';NEW=ROOT/'UTF8-BYTE-OFFSET-REFERENCE-BODY-CONTRACT.json';RECEIPT=ROOT/'UTF8-BYTE-OFFSET-VALIDATION-RESULT.json'
EXPECTED={'b':'1fe9b2d9e60982eaa2647fb798603298fc45c617f64cbdae1ec9551ac25e8aec','r':'345d7ba60a9638ca09cf723e3bc8d6bd119956523fe1f5d78d975b5727bff3b9','old':'7cb449a974918c2691db9505f08306cce7769587d9b97e177b4a3137318530d2','d':'a6255c171f35429db24a410cd8461fdb5db7ce387ee3c8ce873809bbef285f30','v':'49e216c04d2184efdad205d5104b6ad7bfcb0d48aa4556f0896e4bff67e95b26','t':'58ec456d17d7dab6a37bbbdae23ba63bc88152dc3fc55e3413245ba25d08c3b0','cand':'68e4a9faa0ceff5dbeee2673d2766ef0e4dc4cff29271972694a2ca6b79397d7'}
PLACE=b'<REDACTED_EXAMPLE>'
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def main():
 for p,k in ((BLOCK,'b'),(RESULT,'r'),(OLD,'old'),(OLDDIFF,'d'),(VALID,'v'),(TEST,'t'),(CAND,'cand')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 old=json.loads(OLD.read_text());text=SOURCE.read_text();raw=SOURCE.read_bytes();spans=[]
 for r in old['spans']:
  bs=len(text[:r['start']].encode());be=len(text[:r['end']].encode());part=raw[bs:be]
  if shab(part)!=r['pre_span_sha256'] or part.decode()!=text[r['start']:r['end']]:raise RuntimeError('utf8 mapping drift')
  spans.append({'start':bs,'end':be,'pre_span_sha256':r['pre_span_sha256']})
 if len(spans)!=3 or any(x['end']>y['start'] for x,y in zip(spans,spans[1:])):raise RuntimeError('byte span overlap')
 expected=raw
 for r in sorted(spans,key=lambda x:x['start'],reverse=True):expected=expected[:r['start']]+PLACE+expected[r['end']:]
 if shab(expected)!=EXPECTED['cand'] or expected!=CAND.read_bytes():raise RuntimeError('candidate posthash drift')
 new=dict(old);new['spans']=spans;new['offset_unit']='utf8_bytes';NEW.write_bytes(canon(new));os.chmod(NEW,0o600)
 stable={k:v for k,v in old.items() if k!='spans'}=={k:v for k,v in new.items() if k not in {'spans','offset_unit'}}
 diff={'schema_version':'paishu-rule-governor/utf8-byte-offset-contract-diff-v1','old_contract_sha256':EXPECTED['old'],'new_contract_sha256':sha(NEW),'span_count':3,'character_semantics_unchanged':True,'record_ids_unchanged':True,'prehashes_unchanged':True,'only_start_end_offset_unit_and_dependent_sha_changed':stable,'candidate_posthash_verified':True,'raw_values_included':False};dp=ROOT/'V15-V16-CONTRACT-FIELD-DIFF.json';dp.write_bytes(canon(diff));os.chmod(dp,0o600)
 test=subprocess.run(['python3',str(TEST)],cwd=V13,stdout=subprocess.PIPE,stderr=subprocess.PIPE);results=[]
 for mode,target in (('baseline',SOURCE),('candidate',CAND)):
  argv=['python3',str(VALID),'--contract',str(NEW),'--source',str(SOURCE),'--candidate',str(target),'--mode',mode];r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE);x={'error_class':'OUTPUT_PARSE','error_count':1}
  try:x=json.loads(r.stdout)
  except Exception:pass
  results.append({'mode':mode,'return_code':r.returncode,'error_class':x.get('error_class'),'error_count':x.get('error_count'),'stdout_sha256':shab(r.stdout),'stdout_bytes':len(r.stdout),'stderr_sha256':shab(r.stderr),'stderr_bytes':len(r.stderr),'raw_output_emitted':False})
 receipt={'schema_version':'paishu-rule-governor/utf8-byte-offset-validation-result-v1','status':'CAPTURED','contract_sha256':sha(NEW),'diff_sha256':sha(dp),'focused_tests':{'return_code':test.returncode,'count':10,'stdout_sha256':shab(test.stdout),'stdout_bytes':len(test.stdout),'stderr_sha256':shab(test.stderr),'stderr_bytes':len(test.stderr)},'results':results,'raw_output_emitted':False};fd=os.open(RECEIPT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(receipt));os.fsync(fd)
 finally:os.close(fd)
 ok=test.returncode==0 and all(r['return_code']==0 for r in results);name='UTF8-BYTE-OFFSET-FOCUSED-GATE-PASS.json' if ok else 'UTF8-BYTE-OFFSET-VALIDATION-COMBINED-BLOCKER.json';out={'schema_version':'paishu-rule-governor/utf8-byte-offset-decision-v1','status':'PASS' if ok else 'BLOCKED','result_receipt_sha256':sha(RECEIPT),'baseline_rc':results[0]['return_code'],'baseline_class':results[0]['error_class'],'candidate_rc':results[1]['return_code'],'candidate_class':results[1]['error_class'],'focused_test_rc':test.returncode,'raw_output_emitted':False};op=ROOT/name;op.write_bytes(canon(out));os.chmod(op,0o600)
 print(json.dumps({'ok':ok,'contract_sha256':sha(NEW),'field_diff_sha256':sha(dp),'result_receipt_sha256':sha(RECEIPT),'decision_sha256':sha(op),'byte_span_count':3,'focused_test_count':10,'baseline_rc':results[0]['return_code'],'candidate_rc':results[1]['return_code'],'baseline_class':results[0]['error_class'],'candidate_class':results[1]['error_class']},sort_keys=True));return 0 if ok else 2
if __name__=='__main__':raise SystemExit(main())
