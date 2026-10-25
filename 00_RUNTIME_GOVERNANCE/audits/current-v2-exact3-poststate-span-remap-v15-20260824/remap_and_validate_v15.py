#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,stat,subprocess
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact3-poststate-span-remap-v15-20260824';V13=AUD/'current-v2-reference-body-validator-v13-20260824';VALID=V13/'reference_body_validator.py';OLD=V13/'REFERENCE-BODY-VALIDATOR-CONTRACT.json';TEST=V13/'test_reference_body_validator.py';V14R=AUD/'current-v2-reference-body-overlay-capture-v14-20260824/OVERLAY-RESULT-RECEIPT.json';V14B=AUD/'current-v2-reference-body-overlay-capture-v14-20260824/CANDIDATE-TRANSACTION-VALIDATOR-BLOCKER.json';TMAP=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-TRANSFORMATION-MAP.json';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';CAND=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates/portable-runtime/.codex/skills/tauri/references/llms-full.md';SOURCE=PROJECT/'portable-runtime/.codex/skills/tauri/references/llms-full.md';NEW=ROOT/'REVISED-REFERENCE-BODY-VALIDATOR-CONTRACT.json';RECEIPT=ROOT/'REVISED-CONTRACT-VALIDATION-RESULT.json'
EXPECTED={'r':'41b52c76b221102bbb25bd547512a23db18cb2add1090012278e9448607c15be','b':'290680eeecb17843e19a04b44ce2efd334fdff9b348107b3380838c8a8ebaa54','v':'49e216c04d2184efdad205d5104b6ad7bfcb0d48aa4556f0896e4bff67e95b26','old':'77634bbc4573e4ea073a77e067c849cb5897583edd7aa47aff1290188c858541','test':'58ec456d17d7dab6a37bbbdae23ba63bc88152dc3fc55e3413245ba25d08c3b0','cand':'68e4a9faa0ceff5dbeee2673d2766ef0e4dc4cff29271972694a2ca6b79397d7'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PLACE='<REDACTED_EXAMPLE>'
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def span(m,value):
 s,e=m.span(2)
 if value and value[0] in {'"',"'",'`'}:
  c=value.rfind(value[0])
  if c>0:return s+1,s+c
 return s,e
def main():
 for p,k in ((V14R,'r'),(V14B,'b'),(VALID,'v'),(OLD,'old'),(TEST,'test'),(CAND,'cand')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 tmap=json.loads(TMAP.read_text());plan=json.loads(PLAN.read_text());by={r['record_id_sha256']:r for r in plan['records']};ids=[r['record_id_sha256'] for r in tmap['records'] if r['transformation']!='retain_no_change' and by[r['record_id_sha256']]['canonical_source_sha256']==sha(SOURCE)]
 if len(ids)!=3:raise RuntimeError('exact3 set drift')
 text=SOURCE.read_text();available=[]
 for m in ASSIGN.finditer(text):available.append({'hash':shab(m.group(2).encode()),'value':m.group(2),'m':m,'used':False})
 spans=[];expected=text
 for rid in ids:
  row=by[rid];hits=[x for x in available if not x['used'] and x['hash']==row['matched_value_sha256']]
  if not hits:raise RuntimeError('span identity drift')
  h=hits[0];h['used']=True;s,e=span(h['m'],h['value']);spans.append({'record_id_sha256':rid,'start':s,'end':e,'pre_span_sha256':shab(text[s:e].encode())})
 if len(spans)!=3 or any(a['end']>b['start'] for a,b in zip(sorted(spans,key=lambda x:x['start']),sorted(spans,key=lambda x:x['start'])[1:])):raise RuntimeError('span overlap')
 for r in sorted(spans,key=lambda x:x['start'],reverse=True):expected=expected[:r['start']]+PLACE+expected[r['end']:]
 if shab(expected.encode())!=EXPECTED['cand'] or expected.encode()!=CAND.read_bytes():raise RuntimeError('candidate reconstruction drift')
 old=json.loads(OLD.read_text());new=dict(old);new['spans']=[{k:r[k] for k in ('start','end','pre_span_sha256')} for r in spans];NEW.write_bytes(canon(new));os.chmod(NEW,0o600)
 stable={k:v for k,v in old.items() if k!='spans'}=={k:v for k,v in new.items() if k!='spans'}
 diff={'schema_version':'paishu-rule-governor/reference-body-contract-span-remap-diff-v1','old_contract_sha256':EXPECTED['old'],'new_contract_sha256':sha(NEW),'exact3_ids':sorted(ids),'span_count':3,'spans_nonoverlap':True,'candidate_reconstructed':True,'only_spans_and_dependent_sha_changed':stable,'raw_values_included':False};dp=ROOT/'CONTRACT-SPAN-REMAP-FIELD-DIFF.json';dp.write_bytes(canon(diff));os.chmod(dp,0o600)
 test=subprocess.run(['python3',str(TEST)],cwd=V13,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 results=[]
 for mode,target in (('baseline',SOURCE),('candidate',CAND)):
  argv=['python3',str(VALID),'--contract',str(NEW),'--source',str(SOURCE),'--candidate',str(target),'--mode',mode];r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE);x={'error_class':'OUTPUT_PARSE','error_count':1}
  try:x=json.loads(r.stdout)
  except Exception:pass
  results.append({'mode':mode,'return_code':r.returncode,'error_class':x.get('error_class'),'error_count':x.get('error_count'),'stdout_sha256':shab(r.stdout),'stdout_bytes':len(r.stdout),'stderr_sha256':shab(r.stderr),'stderr_bytes':len(r.stderr),'raw_output_emitted':False})
 receipt={'schema_version':'paishu-rule-governor/revised-reference-body-validation-result-v1','status':'CAPTURED','validator_sha256':EXPECTED['v'],'test_sha256':EXPECTED['test'],'revised_contract_sha256':sha(NEW),'field_diff_sha256':sha(dp),'focused_tests':{'return_code':test.returncode,'positive_count':2,'negative_count':8,'stdout_sha256':shab(test.stdout),'stdout_bytes':len(test.stdout),'stderr_sha256':shab(test.stderr),'stderr_bytes':len(test.stderr)},'results':results,'raw_output_emitted':False};fd=os.open(RECEIPT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(receipt));os.fsync(fd)
 finally:os.close(fd)
 ok=test.returncode==0 and all(r['return_code']==0 for r in results)
 name='REFERENCE-BODY-FOCUSED-GATE-PASS.json' if ok else 'REVISED-CONTRACT-VALIDATION-COMBINED-BLOCKER.json';out={'schema_version':'paishu-rule-governor/revised-reference-body-validation-decision-v1','status':'PASS' if ok else 'BLOCKED','result_receipt_sha256':sha(RECEIPT),'baseline_rc':results[0]['return_code'],'baseline_class':results[0]['error_class'],'candidate_rc':results[1]['return_code'],'candidate_class':results[1]['error_class'],'focused_test_rc':test.returncode,'raw_output_emitted':False};op=ROOT/name;op.write_bytes(canon(out));os.chmod(op,0o600)
 print(json.dumps({'ok':ok,'remap_audit_sha256':sha(dp),'revised_contract_sha256':sha(NEW),'result_receipt_sha256':sha(RECEIPT),'decision_sha256':sha(op),'span_count':3,'focused_test_count':10,'baseline_rc':results[0]['return_code'],'candidate_rc':results[1]['return_code']},sort_keys=True));return 0 if ok else 2
if __name__=='__main__':raise SystemExit(main())
