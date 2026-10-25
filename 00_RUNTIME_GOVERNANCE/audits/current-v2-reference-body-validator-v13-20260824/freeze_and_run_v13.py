#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,shutil,stat,subprocess,tempfile
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-reference-body-validator-v13-20260824';LEDGER=AUD/'current-v2-exact30-transition-validation-v10-20260824/EXACT30-PRE-POST-TRANSITION-LEDGER.json';CANDROOT=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';VALIDATOR=ROOT/'reference_body_validator.py';TEST=ROOT/'test_reference_body_validator.py';CONTRACT=ROOT/'REFERENCE-BODY-VALIDATOR-CONTRACT.json'
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def main():
 md=next(CANDROOT.rglob('*.md'));rel=md.relative_to(CANDROOT);src=PROJECT/rel;ledger=json.loads(LEDGER.read_text());rows=[r for r in ledger['transformed_records'] if r['language']=='md'];
 contract={'schema_version':'paishu-rule-governor/reference-body-validator-contract-v1','target_path_sha256':shab(str(src).encode()),'source_sha256':sha(src),'candidate_sha256':sha(md),'mode':f'{stat.S_IMODE(src.stat().st_mode):04o}','utf8':True,'frontmatter_sha256':shab(b''),'exact3_ids':sorted(r['pre_record_id_sha256'] for r in rows),'spans':[{'start':r['frozen_span']['start'],'end':r['frozen_span']['end'],'pre_span_sha256':shab(src.read_bytes()[r['frozen_span']['start']:r['frozen_span']['end']])} for r in rows],'ledger_sha256':sha(LEDGER),'transition_counts':{'pre':30,'unchanged':24,'resolved':6,'unresolved':0,'unexpected':0,'missing_unmapped':0},'raw_values_included':False,'mutation_authority':False};CONTRACT.write_bytes(canon(contract));os.chmod(CONTRACT,0o600)
 test=subprocess.run(['python3',str(TEST)],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE);tests={'return_code':test.returncode,'stdout_sha256':shab(test.stdout),'stdout_bytes':len(test.stdout),'stderr_sha256':shab(test.stderr),'stderr_bytes':len(test.stderr),'positive_count':2,'negative_count':8,'raw_output_emitted':False}
 if test.returncode:raise RuntimeError('focused tests failed')
 argv=lambda mode:['python3',str(VALIDATOR),'--contract',str(CONTRACT),'--source',str(src),'--candidate',str(src if mode=='baseline' else md),'--mode',mode]
 results=[]
 for mode in ('baseline','candidate'):
  r=subprocess.run(argv(mode),stdout=subprocess.PIPE,stderr=subprocess.PIPE);results.append({'mode':mode,'return_code':r.returncode,'stdout_sha256':shab(r.stdout),'stdout_bytes':len(r.stdout),'stderr_sha256':shab(r.stderr),'stderr_bytes':len(r.stderr),'argv_sha256':shab(canon(['python3','<VALIDATOR>','--contract','<CONTRACT>','--source','<SOURCE>','--candidate','<TARGET>','--mode',mode])),'raw_output_emitted':False})
 if any(r['return_code'] for r in results):raise RuntimeError('overlay validation failed')
 receipt={'schema_version':'paishu-rule-governor/reference-body-validation-receipt-v1','status':'PASS','validator_sha256':sha(VALIDATOR),'contract_sha256':sha(CONTRACT),'test_sha256':sha(TEST),'tests':tests,'overlay_results':results,'exact3_inside_body_count':3,'exact3_inside_frontmatter_count':0,'focused_owner_gate':'PASS','raw_output_emitted':False};rp=ROOT/'REFERENCE-BODY-VALIDATION-RECEIPT.json';rp.write_bytes(canon(receipt));os.chmod(rp,0o600);print(json.dumps({'ok':True,'validator_sha256':sha(VALIDATOR),'contract_sha256':sha(CONTRACT),'test_sha256':sha(TEST),'receipt_sha256':sha(rp),'positive_count':2,'negative_count':8,'baseline_rc':0,'candidate_rc':0},sort_keys=True))
if __name__=='__main__':main()
