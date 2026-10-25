#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,shutil,stat,subprocess,tempfile
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-markdown-focused-validator-v11-20260824';B10=AUD/'current-v2-exact30-transition-validation-v10-20260824/EXACT30-FOCUSED-OWNER-TEST-COMBINED-BLOCKER.json';LEDGER=AUD/'current-v2-exact30-transition-validation-v10-20260824/EXACT30-PRE-POST-TRANSITION-LEDGER.json';RECEIPT=AUD/'current-v2-exact30-transition-validation-v10-20260824/EXACT30-TRANSITION-VALIDATION-RECEIPT.json';CANDROOT=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';VALIDATOR=Path('/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py');QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json';CURRENT=PROJECT/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
EXPECTED={'b':'37e5d0e561fb80bcfa36fb1b9087ed6982d923895ddc182d92bc075270f7c18f','l':'4b4ff38b86476f316b1dce7d8b2ce2e8d7d08efe7e324e0d2c2ce5499954b315','r':'2dae1084ea02c2c0fcc4cae0facce3ce09b13b9745c4b47410822308b37e1d30','v':'1fd66498c219616fd9249eacdf16c458412ea9065a9d887fd716aeef03907762','q':'9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf','c':'211793877ca6ef6d3656d1c5defa73271dbeeef43b87d701b059468fa7948575'}
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def tree_digest(root):
 rows=[]
 for p in sorted(x for x in root.rglob('*') if x.is_file() and not x.is_symlink()):rows.append({'path_sha256':shab(p.relative_to(root).as_posix().encode()),'sha256':sha(p),'mode':f'{stat.S_IMODE(p.stat().st_mode):04o}'})
 return shab(canon(rows)),len(rows)
def classify(rc,out,err):
 if rc==0:return 'PASS'
 text=(out+err).decode('utf-8','replace').lower()
 if 'description' in text and ('angle' in text or '<' in text or '>' in text):return 'DESCRIPTION_ANGLE_BRACKETS'
 if 'frontmatter' in text or 'yaml' in text:return 'FRONTMATTER_VALIDATION'
 if 'description' in text:return 'DESCRIPTION_VALIDATION'
 return 'VALIDATOR_NONZERO_UNCLASSIFIED'
def main():
 for p,k in ((B10,'b'),(LEDGER,'l'),(RECEIPT,'r'),(VALIDATOR,'v'),(QUEUE,'q'),(CURRENT,'c')):
  if p.is_symlink() or not p.is_file() or sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 md=[p for p in CANDROOT.rglob('*.md') if p.is_file() and not p.is_symlink()]
 if len(md)!=1:raise RuntimeError('candidate identity drift')
 candidate=md[0];rel=candidate.relative_to(CANDROOT);parts=rel.parts;i=parts.index('skills');skill_root=PROJECT/Path(*parts[:i+2]);skill_rel=Path(*parts[i+2:]);source=skill_root/skill_rel
 baseline_digest,baseline_count=tree_digest(skill_root);candidate_sha=sha(candidate);ledger=json.loads(LEDGER.read_text());exact3=[r for r in ledger['transformed_records'] if r['language']=='md']
 if len(exact3)!=3:raise RuntimeError('exact3 ledger drift')
 text=source.read_text();inside=0
 if source.name=='SKILL.md' and text.startswith('---'):
  close=text.find('\n---',4);front=text[:close+4] if close>=0 else ''
  dm=re.search(r'(?ms)^description\s*:\s*(?:[>|][-+]?\s*\n(?P<block>(?:^[ \t]+.*\n?)+)|(?P<single>.*)$)',front)
  if dm:
   start,end=dm.span('block') if dm.group('block') is not None else dm.span('single')
   inside=sum(start<=r['frozen_span']['start'] and r['frozen_span']['end']<=end for r in exact3)
 results=[]
 tokenized_argv=['python3',str(VALIDATOR),'<OVERLAY_ROOT>'];argv_hash=shab(canon(tokenized_argv))
 with tempfile.TemporaryDirectory(prefix='v11-focused-',dir='/private/tmp') as td:
  td=Path(td)
  for label,use_candidate in (('baseline',False),('candidate',True)):
   overlay=td/label;shutil.copytree(skill_root,overlay)
   if use_candidate:(overlay/skill_rel).write_bytes(candidate.read_bytes());os.chmod(overlay/skill_rel,stat.S_IMODE(candidate.stat().st_mode))
   digest,count=tree_digest(overlay);run=subprocess.run(['python3',str(VALIDATOR),str(overlay)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
   results.append({'label':label,'validator_sha256':EXPECTED['v'],'overlay_tree_digest':digest,'overlay_file_count':count,'argv_sha256':argv_hash,'return_code':run.returncode,'stdout_sha256':shab(run.stdout),'stdout_bytes':len(run.stdout),'stderr_sha256':shab(run.stderr),'stderr_bytes':len(run.stderr),'error_class':classify(run.returncode,run.stdout,run.stderr),'raw_output_emitted':False})
 evidence={'schema_version':'paishu-rule-governor/current-v2-markdown-focused-validator-evidence-v1','status':'CAPTURED','baseline_source_tree_digest':baseline_digest,'baseline_source_file_count':baseline_count,'candidate_sha256':candidate_sha,'candidate_set_digest':'f0029c58244ea04981f03be1cab022a59a8016d42c511e9419b606570d1b7d0b','exact3_inside_description_count':inside,'exact3_count':3,'results':results,'raw_output_emitted':False};ep=ROOT/'MARKDOWN-FOCUSED-VALIDATOR-EVIDENCE.json';ep.write_bytes(canon(evidence));os.chmod(ep,0o600)
 base,cand=results
 if base['return_code']!=0:
  out={'schema_version':'paishu-rule-governor/current-v2-markdown-focused-validator-blocker-v1','status':'OWNER_BASELINE_VALIDATION','evidence_sha256':sha(ep),'baseline_error_class':base['error_class'],'candidate_error_class':cand['error_class'],'exact3_inside_description_count':inside,'raw_output_emitted':False,'queue_sha256':EXPECTED['q'],'current_zip_sha256':EXPECTED['c']};op=ROOT/'OWNER-BASELINE-VALIDATION-BLOCKER.json'
 elif cand['return_code']!=0 and cand['error_class']=='DESCRIPTION_ANGLE_BRACKETS' and inside==3:
  out={'schema_version':'paishu-rule-governor/current-v2-markdown-placeholder-correction-proposal-v1','status':'waiting_candidate_correction_authorization','mutation_authority':False,'evidence_sha256':sha(ep),'candidate_sha256':candidate_sha,'exact3_inside_description_count':inside,'correction':'replace angle-bracket placeholder with REDACTED_EXAMPLE at exact3 spans','candidate_write':False};out['plan_digest']=shab(canon(out));op=ROOT/'MARKDOWN-PLACEHOLDER-CORRECTION-PROPOSAL.json'
 elif base['return_code']==0 and cand['return_code']==0:
  out={'schema_version':'paishu-rule-governor/current-v2-markdown-validation-continuation-proposal-v1','status':'waiting_continue_validation_authorization','mutation_authority':False,'evidence_sha256':sha(ep),'failure_non_reproducible':True};out['plan_digest']=shab(canon(out));op=ROOT/'MARKDOWN-CONTINUE-VALIDATION-PROPOSAL.json'
 else:
  out={'schema_version':'paishu-rule-governor/current-v2-markdown-focused-validator-blocker-v1','status':'MANUAL_CHECK','evidence_sha256':sha(ep),'baseline_error_class':base['error_class'],'candidate_error_class':cand['error_class'],'exact3_inside_description_count':inside,'raw_output_emitted':False};op=ROOT/'MARKDOWN-FOCUSED-VALIDATOR-MANUAL-BLOCKER.json'
 op.write_bytes(canon(out));os.chmod(op,0o600);print(json.dumps({'ok':True,'evidence_sha256':sha(ep),'decision_sha256':sha(op),'decision_status':out['status'],'baseline_return_code':base['return_code'],'baseline_error_class':base['error_class'],'candidate_return_code':cand['return_code'],'candidate_error_class':cand['error_class'],'exact3_inside_description_count':inside,'raw_output_emitted':False},sort_keys=True))
if __name__=='__main__':main()
