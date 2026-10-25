#!/usr/bin/env python3
from __future__ import annotations
import difflib,hashlib,json,math,os,re,stat,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact3-source-package-transform-audit-v5-20260824';V4=AUD/'current-v2-exact30-language-evidence-refreeze-v4-20260824/EXACT30-SOURCE-MISMATCH-COMBINED-BLOCKER.json';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';ZIP=AUD/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip';EX5=AUD/'current-release-canonical-init-wrapper-v2/CURRENT-ZIP-EXACT5-REDACTION-HASH-MANIFEST.json';QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json';CURRENT=PROJECT/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
EXPECTED={'v4':'dfb1e1c450f05852d29a1b07d6c846f1b5638b3437d38a8de3d2661583d3dbfa','plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57','ex5':'31f1d14b5e2508f0cd9b0053d124dff1317bcf26d463991813fbcad21a6bd72a','queue':'9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf','current':'211793877ca6ef6d3656d1c5defa73271dbeeef43b87d701b059468fa7948575'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def entropy(v):
 if not v:return 0
 n=len(v);return -sum((c/n)*math.log2(c/n) for c in Counter(v).values())
def main():
 for p,k in ((V4,'v4'),(PLAN,'plan'),(ZIP,'zip'),(EX5,'ex5'),(QUEUE,'queue'),(CURRENT,'current')):
  if p.is_symlink() or not p.is_file() or sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 plan=json.loads(PLAN.read_text());rows=[r for r in plan['records'] if not r['source_package_byte_parity']]
 ids=sorted(r['record_id_sha256'] for r in rows)
 if len(ids)!=3 or len(set(ids))!=3:raise RuntimeError('exact3 drift')
 exact3_digest=shab(canon(ids));ex5=json.loads(EX5.read_text())
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()};member_hashes={r['member_path_sha256'] for r in rows}
  if len(member_hashes)!=1:raise RuntimeError('member scope drift')
  member_path_hash=next(iter(member_hashes));name=names[member_path_hash];package_bytes=z.read(name);relative=name.split('/',1)[1];source=PROJECT/relative;source_bytes=source.read_bytes()
 if source.is_symlink() or sha(source)!=rows[0]['canonical_source_sha256']:raise RuntimeError('source drift')
 lineage=[x for x in ex5['records'] if x['member_pre_sha256']==sha(source)]
 exact5_lineage=(len(lineage)==1 and lineage[0]['member_path_sha256']==member_path_hash and lineage[0]['member_post_sha256']==shab(package_bytes))
 # Verify the package transform is exactly one replacement and otherwise byte-identical.
 opcodes=difflib.SequenceMatcher(None,source_bytes,package_bytes,autojunk=False).get_opcodes();changes=[x for x in opcodes if x[0]!='equal'];reversible=(len(changes)==1 and changes[0][0]=='replace' and exact5_lineage)
 package_text=package_bytes.decode('utf-8');source_text=source_bytes.decode('utf-8');records=[];unresolved=[]
 # Reconstruct only the three frozen package record IDs.
 matches=sorted([('private_key','',m) for m in PRIVATE.finditer(package_text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(package_text)],key=lambda x:x[2].start())
 found={}
 for index,(kind,value,m) in enumerate(matches):
  context=package_text[max(0,m.start()-240):min(len(package_text),m.end()+240)];rid=shab(canon({'member':member_path_hash,'member_sha':shab(package_bytes),'kind':kind,'index':index,'context':shab(context.encode()),'value':shab(value.encode())}))
  if rid in ids:found[rid]=(kind,value,m,context)
 if set(found)!=set(ids):raise RuntimeError('exact3 position drift')
 # Map positions across the single exact5 replacement.
 tag,i1,i2,j1,j2=changes[0] if changes else ('',0,0,0,0);delta=(i2-i1)-(j2-j1)
 for row in rows:
  kind,value,m,pcontext=found[row['record_id_sha256']];ps=m.span(2)
  if ps[0]>=j2:ss=(ps[0]+delta,ps[1]+delta)
  elif ps[1]<=j1:ss=ps
  else:ss=None
  unique=False;scontext_hash=None;safe_marker=False;credential=False
  if ss and 0<=ss[0]<ss[1]<=len(source_text):
   source_value=source_text[ss[0]:ss[1]];unique=shab(source_value.encode())==row['matched_value_sha256'];scontext=source_text[max(0,ss[0]-240):min(len(source_text),ss[1]+240)];scontext_hash=shab(scontext.encode());lower=scontext.lower();safe_marker=any(x in lower for x in ('example','sample','template','placeholder','test','演示','示例','模板'))
   stripped=source_value.strip('"\'` ,;)]}');credential=(kind=='private_key' or stripped.startswith(('sk-','ghp_','gho_','ghu_','ghs_','ghr_')) or (len(stripped)>=20 and entropy(stripped)>=4.3 and not safe_marker))
 classification='safe_source_placeholder' if reversible and unique and safe_marker and not credential else 'real_or_unresolved'
 if classification=='real_or_unresolved':unresolved.append(row['record_id_sha256'])
 records.append({'record_id_sha256':row['record_id_sha256'],'source_path_sha256':row['canonical_source_path_sha256'],'member_path_sha256':member_path_hash,'source_sha256':sha(source),'member_sha256':shab(package_bytes),'language':'Markdown','transform_class':'package_only_redaction' if exact5_lineage else 'generated_normalization','source_context_sha256':scontext_hash,'package_context_sha256':shab(pcontext.encode()),'redacted_reason':'exact5_lineage_and_unique_example_context' if classification=='safe_source_placeholder' else 'source_transform_or_placeholder_evidence_insufficient','final_classification':classification,'raw_value_included':False,'raw_context_included':False})
 if unresolved:
  blocker={'schema_version':'paishu-rule-governor/current-v2-exact3-transform-blocker-v1','status':'BLOCKED_REAL_OR_UNRESOLVED','exact3_digest':exact3_digest,'classification_counts':dict(Counter(r['final_classification'] for r in records)),'unresolved_record_ids':sorted(unresolved),'exact5_lineage':exact5_lineage,'single_reversible_replace':reversible,'raw_values_emitted':False,'raw_context_emitted':False,'proposal_created':False,'candidate_created':False,'queue_sha256':EXPECTED['queue'],'current_zip_sha256':EXPECTED['current'],'actual_write_scope':['new v5 staging','audit executor','this blocker'],'rollback':'not_required'}
  out=ROOT/'EXACT3-TRANSFORM-COMBINED-BLOCKER.json';out.write_bytes(canon(blocker));os.chmod(out,0o600);print(json.dumps({'ok':False,'blocker_sha256':sha(out),'exact3_digest':exact3_digest,'classification_counts':blocker['classification_counts']},sort_keys=True));return 2
 audit={'schema_version':'paishu-rule-governor/current-v2-exact3-transform-audit-v1','status':'PASS','exact3_digest':exact3_digest,'record_count':3,'records':records,'exact5_lineage':True,'single_reversible_replace':True,'raw_values_emitted':False,'raw_context_emitted':False}
 ap=ROOT/'EXACT3-SOURCE-TO-PACKAGE-TRANSFORM-AUDIT.json';ap.write_bytes(canon(audit));os.chmod(ap,0o600)
 targets=[{'target_path_sha256':rows[0]['canonical_source_path_sha256'],'pre_sha256':sha(source),'mode':f'{stat.S_IMODE(source.stat().st_mode):04o}','symlink':False,'record_ids':ids,'transform':'replace exact three frozen source literals with <REDACTED_EXAMPLE>','candidate_created':False}]
 proposal={'schema_version':'paishu-rule-governor/current-v2-exact3-source-transformation-proposal-v1','status':'waiting_source_transformation_authorization','mutation_authority':False,'audit_sha256':sha(ap),'exact3_digest':exact3_digest,'targets':targets,'raw_values_included':False,'candidate_created':False,'source_write':False}
 proposal['target_digest']=shab(canon(targets));proposal['apply_digest']=shab(canon({'target_digest':proposal['target_digest'],'portable_first':True}));proposal['closure_digest']=shab(canon({'exact3_placeholder':True,'secret_unresolved':0,'rollback':'restore exact source preimage'}));proposal['plan_digest']=shab(canon(proposal));pp=ROOT/'EXACT3-SOURCE-TRANSFORMATION-PROPOSAL.json';pp.write_bytes(canon(proposal));os.chmod(pp,0o600)
 print(json.dumps({'ok':True,'audit_sha256':sha(ap),'proposal_sha256':sha(pp),'exact3_digest':exact3_digest,'classification_counts':{'safe_source_placeholder':3},'target_digest':proposal['target_digest'],'apply_digest':proposal['apply_digest'],'closure_digest':proposal['closure_digest'],'plan_digest':proposal['plan_digest']},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
