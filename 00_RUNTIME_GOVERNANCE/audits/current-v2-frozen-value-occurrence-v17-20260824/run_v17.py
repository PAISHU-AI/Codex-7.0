#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,subprocess
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-frozen-value-occurrence-v17-20260824';V16=AUD/'current-v2-exact3-utf8-byte-offset-v16-20260824';BLOCK=V16/'UTF8-BYTE-OFFSET-VALIDATION-COMBINED-BLOCKER.json';RESULT=V16/'UTF8-BYTE-OFFSET-VALIDATION-RESULT.json';CONTRACT=V16/'UTF8-BYTE-OFFSET-REFERENCE-BODY-CONTRACT.json';V13=AUD/'current-v2-reference-body-validator-v13-20260824/reference_body_validator.py';OLDTEST=AUD/'current-v2-reference-body-validator-v13-20260824/test_reference_body_validator.py';VALID=ROOT/'reference_body_validator.py';TEST=ROOT/'test_reference_body_validator.py';SOURCE=PROJECT/'portable-runtime/.codex/skills/tauri/references/llms-full.md';CAND=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates/portable-runtime/.codex/skills/tauri/references/llms-full.md';RECEIPT=ROOT/'OCCURRENCE-VALIDATION-RESULT.json'
EXPECTED={'b':'6baa33b8ad13ffa9daf1c0e5e79d35b033f8df1358c1a2f57921c6098545f177','r':'c5fca3ac845def15d0d365260e8587472560bb1bdb69246ba91ed4205203a4b7','c':'d73a4f11b4b2c6d99288c6505286af3e75c556503f915e6771c2a1062264605d','v13':'49e216c04d2184efdad205d5104b6ad7bfcb0d48aa4556f0896e4bff67e95b26','test':'58ec456d17d7dab6a37bbbdae23ba63bc88152dc3fc55e3413245ba25d08c3b0','cand':'68e4a9faa0ceff5dbeee2673d2766ef0e4dc4cff29271972694a2ca6b79397d7'}
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def positions(data,value):
 out=[];i=0
 while True:
  i=data.find(value,i)
  if i<0:return out
  out.append(i);i+=len(value)
def main():
 for p,k in ((BLOCK,'b'),(RESULT,'r'),(CONTRACT,'c'),(V13,'v13'),(OLDTEST,'test'),(CAND,'cand')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 c=json.loads(CONTRACT.read_text());s=SOURCE.read_bytes();p=CAND.read_bytes();grouped={}
 for index,row in enumerate(c['spans'],1):
  value=s[row['start']:row['end']];h=row['pre_span_sha256'];g=grouped.setdefault(h,{'value':value,'targeted':0});g['targeted']+=1
 rows=[]
 for index,row in enumerate(c['spans'],1):
  value=s[row['start']:row['end']];g=grouped[row['pre_span_sha256']];sp=positions(s,value);cp=positions(p,value);target_starts={x['start'] for x in c['spans'] if x['pre_span_sha256']==row['pre_span_sha256']};mapped=[]
  for pos in sp:
   if pos in target_starts:continue
   shift=sum(len(b'<REDACTED_EXAMPLE>')-(x['end']-x['start']) for x in c['spans'] if x['start']<pos)
   mapped.append(pos+shift)
  rows.append({'span_index':index,'pre_span_sha256':row['pre_span_sha256'],'source_count':len(sp),'targeted_count':1,'candidate_expected_count':len(mapped),'candidate_actual_count':len(cp),'source_position_set_sha256':shab(canon(sp)),'candidate_position_set_sha256':shab(canon(cp)),'mapped_expected_position_set_sha256':shab(canon(mapped)),'candidate_only_count':len(set(cp)-set(mapped)),'raw_values_included':False})
 expected=[(1,1,0,0),(2,1,1,1),(1,1,0,0)]
 if [(r['source_count'],r['targeted_count'],r['candidate_expected_count'],r['candidate_actual_count']) for r in rows]!=expected or any(r['candidate_only_count'] for r in rows):raise RuntimeError('occurrence ledger drift')
 ledger={'schema_version':'paishu-rule-governor/frozen-value-occurrence-ledger-v1','status':'PASS','rows':rows,'source_distinct_value_count':2,'span_count':3,'candidate_only_total':0,'raw_values_included':False};lp=ROOT/'FROZEN-VALUE-OCCURRENCE-LEDGER.json';lp.write_bytes(canon(ledger));os.chmod(lp,0o600)
 diff={'schema_version':'paishu-rule-governor/v13-v17-validator-field-diff-v1','v13_sha256':EXPECTED['v13'],'v17_sha256':sha(VALID),'only_logical_change':'global_zero_rule_to_per_value_occurrence_conservation','poststate_frontmatter_structure_transition_unchanged':True,'contract_sha256':EXPECTED['c'],'raw_values_included':False};dp=ROOT/'V13-V17-VALIDATOR-FIELD-DIFF.json';dp.write_bytes(canon(diff));os.chmod(dp,0o600)
 test=subprocess.run(['python3',str(TEST)],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE);results=[]
 for mode,target in (('baseline',SOURCE),('candidate',CAND)):
  argv=['python3',str(VALID),'--contract',str(CONTRACT),'--source',str(SOURCE),'--candidate',str(target),'--mode',mode];r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE);x={'error_class':'OUTPUT_PARSE','error_count':1}
  try:x=json.loads(r.stdout)
  except Exception:pass
  results.append({'mode':mode,'return_code':r.returncode,'error_class':x.get('error_class'),'error_count':x.get('error_count'),'stdout_sha256':shab(r.stdout),'stdout_bytes':len(r.stdout),'stderr_sha256':shab(r.stderr),'stderr_bytes':len(r.stderr),'raw_output_emitted':False})
 receipt={'schema_version':'paishu-rule-governor/frozen-value-occurrence-validation-result-v1','status':'CAPTURED','ledger_sha256':sha(lp),'validator_sha256':sha(VALID),'field_diff_sha256':sha(dp),'test_sha256':sha(TEST),'tests':{'return_code':test.returncode,'count':13,'stdout_sha256':shab(test.stdout),'stdout_bytes':len(test.stdout),'stderr_sha256':shab(test.stderr),'stderr_bytes':len(test.stderr)},'results':results,'raw_output_emitted':False};fd=os.open(RECEIPT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(receipt));os.fsync(fd)
 finally:os.close(fd)
 ok=test.returncode==0 and all(r['return_code']==0 for r in results);name='OCCURRENCE-FOCUSED-GATE-PASS.json' if ok else 'OCCURRENCE-VALIDATION-COMBINED-BLOCKER.json';out={'schema_version':'paishu-rule-governor/frozen-value-occurrence-decision-v1','status':'PASS' if ok else 'BLOCKED','result_receipt_sha256':sha(RECEIPT),'test_rc':test.returncode,'baseline_rc':results[0]['return_code'],'baseline_class':results[0]['error_class'],'candidate_rc':results[1]['return_code'],'candidate_class':results[1]['error_class'],'raw_output_emitted':False};op=ROOT/name;op.write_bytes(canon(out));os.chmod(op,0o600)
 print(json.dumps({'ok':ok,'ledger_sha256':sha(lp),'validator_sha256':sha(VALID),'field_diff_sha256':sha(dp),'test_sha256':sha(TEST),'result_receipt_sha256':sha(RECEIPT),'decision_sha256':sha(op),'test_count':13,'baseline_rc':results[0]['return_code'],'candidate_rc':results[1]['return_code']},sort_keys=True));return 0 if ok else 2
if __name__=='__main__':raise SystemExit(main())
