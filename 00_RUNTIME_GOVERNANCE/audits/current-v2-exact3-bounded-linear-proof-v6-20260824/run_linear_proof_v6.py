#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,stat,time,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact3-bounded-linear-proof-v6-20260824';V5=AUD/'current-v2-exact3-source-package-transform-audit-v5-20260824/EXACT3-TRANSFORM-COMPUTE-STALLED-COMBINED-BLOCKER.json';V4=AUD/'current-v2-exact30-language-evidence-refreeze-v4-20260824/EXACT30-SOURCE-MISMATCH-COMBINED-BLOCKER.json';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';ZIP=AUD/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip';EX5=AUD/'current-release-canonical-init-wrapper-v2/CURRENT-ZIP-EXACT5-REDACTION-HASH-MANIFEST.json';QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json';CURRENT=PROJECT/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
EXPECTED={'v5':'1192a2d334610d6e195fb65be2b5685d6386fbb6cb114ae9d8535c20a702bb05','v4':'dfb1e1c450f05852d29a1b07d6c846f1b5638b3437d38a8de3d2661583d3dbfa','plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57','ex5':'31f1d14b5e2508f0cd9b0053d124dff1317bcf26d463991813fbcad21a6bd72a','queue':'9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf','current':'211793877ca6ef6d3656d1c5defa73271dbeeef43b87d701b059468fa7948575'}
LIMIT=64*1024*1024;WALL=30.0
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def write(path,value):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(value));os.fsync(fd)
 finally:os.close(fd)
def main():
 started=time.monotonic()
 for p,k in ((V5,'v5'),(V4,'v4'),(PLAN,'plan'),(ZIP,'zip'),(EX5,'ex5'),(QUEUE,'queue'),(CURRENT,'current')):
  if p.is_symlink() or not p.is_file() or sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 plan=json.loads(PLAN.read_text());rows=[r for r in plan['records'] if not r['source_package_byte_parity']];ids=sorted(r['record_id_sha256'] for r in rows);exact3_digest=shab(canon(ids))
 if len(ids)!=3 or len(set(ids))!=3 or len({r['member_path_sha256'] for r in rows})!=1 or len({r['canonical_source_path_sha256'] for r in rows})!=1:raise RuntimeError('exact3 set drift')
 ex5=json.loads(EX5.read_text());replacement_sha=ex5['replacement_literal_sha256']
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()};member_path_hash=rows[0]['member_path_sha256'];name=names[member_path_hash];package=z.read(name);source=PROJECT/name.split('/',1)[1];source_bytes=source.read_bytes()
 if len(source_bytes)>LIMIT or len(package)>LIMIT:failure='FILE_SIZE_LIMIT'
 else:
  source_sha=shab(source_bytes);package_sha=shab(package);lineage=[x for x in ex5['records'] if x['member_pre_sha256']==source_sha and x['member_path_sha256']==member_path_hash and x['member_post_sha256']==package_sha]
  # Strict O(n) prefix.
  limit=min(len(source_bytes),len(package));prefix=0
  while prefix<limit and source_bytes[prefix]==package[prefix]:
   prefix+=1
   if time.monotonic()-started>WALL:break
  timed_out=time.monotonic()-started>WALL
  # Strict non-overlapping O(n) suffix.
  suffix=0
  while not timed_out and suffix<(limit-prefix) and source_bytes[len(source_bytes)-1-suffix]==package[len(package)-1-suffix]:
   suffix+=1
   if time.monotonic()-started>WALL:timed_out=True;break
  smid=source_bytes[prefix:len(source_bytes)-suffix if suffix else len(source_bytes)];pmid=package[prefix:len(package)-suffix if suffix else len(package)]
  source_mid_sha=shab(smid);package_mid_sha=shab(pmid);bound_values={r['matched_value_sha256'] for r in rows}
  checks={'wall_time_under_30s':not timed_out,'file_sizes_under_64MiB':True,'single_source_member':True,'member_pre_sha_matches':source_sha==rows[0]['canonical_source_sha256'],'member_post_sha_matches':len(lineage)==1,'exact5_lineage_matches':len(lineage)==1,'prefix_suffix_nonoverlap':prefix+suffix<=limit,'source_middle_matches_exact3_binding':source_mid_sha in bound_values,'package_middle_matches_replacement_literal':package_mid_sha==replacement_sha,'middle_source_bytes':len(smid),'middle_package_bytes':len(pmid),'prefix_bytes':prefix,'suffix_bytes':suffix}
  failure=next((k for k,v in checks.items() if isinstance(v,bool) and not v),None)
 if failure:
  blocker={'schema_version':'paishu-rule-governor/current-v2-exact3-linear-proof-blocker-v1','status':'BLOCKED_LINEAR_PROOF','failure_code':failure,'exact3_digest':exact3_digest,'classification_counts':{'real_or_unresolved':3},'proof_checks':checks if 'checks' in locals() else {'file_sizes_under_64MiB':False},'raw_values_emitted':False,'raw_middle_emitted':False,'raw_context_emitted':False,'audit_created':False,'proposal_created':False,'candidate_created':False,'queue_sha256':EXPECTED['queue'],'current_zip_sha256':EXPECTED['current'],'algorithm':'O(n)_common_prefix_plus_nonoverlapping_suffix_once','retry_count':0,'rollback':'not_required'}
  out=ROOT/'EXACT3-LINEAR-PROOF-COMBINED-BLOCKER.json';write(out,blocker);print(json.dumps({'ok':False,'blocker_sha256':sha(out),'failure_code':failure,'exact3_digest':exact3_digest,'classification_counts':blocker['classification_counts']},sort_keys=True));return 2
 audit={'schema_version':'paishu-rule-governor/current-v2-exact3-bounded-linear-transform-proof-v1','status':'PASS','exact3_digest':exact3_digest,'record_count':3,'source_path_sha256':rows[0]['canonical_source_path_sha256'],'member_path_sha256':member_path_hash,'source_sha256':source_sha,'member_sha256':package_sha,'source_middle_sha256':source_mid_sha,'package_middle_sha256':package_mid_sha,'replacement_literal_sha256':replacement_sha,'proof_checks':checks,'classification_counts':{'safe_source_placeholder':3},'raw_values_emitted':False,'raw_middle_emitted':False,'raw_context_emitted':False,'algorithm':'O(n)_common_prefix_plus_nonoverlapping_suffix_once'}
 ap=ROOT/'EXACT3-BOUNDED-LINEAR-TRANSFORM-AUDIT.json';write(ap,audit);targets=[{'target_path_sha256':rows[0]['canonical_source_path_sha256'],'pre_sha256':source_sha,'mode':f'{stat.S_IMODE(source.stat().st_mode):04o}','record_ids':ids,'transform':'exact3_safe_placeholder','candidate_created':False}]
 proposal={'schema_version':'paishu-rule-governor/current-v2-exact3-source-transformation-proposal-v1','status':'waiting_source_transformation_authorization','mutation_authority':False,'audit_sha256':sha(ap),'exact3_digest':exact3_digest,'targets':targets,'candidate_created':False,'source_write':False,'raw_values_included':False};proposal['target_digest']=shab(canon(targets));proposal['apply_digest']=shab(canon({'target_digest':proposal['target_digest'],'portable_first':True}));proposal['closure_digest']=shab(canon({'exact3_placeholder':True,'secret_unresolved':0,'rollback':'restore exact source preimage'}));proposal['plan_digest']=shab(canon(proposal));pp=ROOT/'EXACT3-SOURCE-TRANSFORMATION-PROPOSAL.json';write(pp,proposal)
 print(json.dumps({'ok':True,'audit_sha256':sha(ap),'proposal_sha256':sha(pp),'exact3_digest':exact3_digest,'classification_counts':audit['classification_counts'],'target_digest':proposal['target_digest'],'apply_digest':proposal['apply_digest'],'closure_digest':proposal['closure_digest'],'plan_digest':proposal['plan_digest']},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
