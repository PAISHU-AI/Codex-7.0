#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,stat,zipfile
from collections import Counter
from pathlib import Path

PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=PROJECT/'00_RUNTIME_GOVERNANCE/audits';STAGE=ROOT/'current-v2-final-release-staging-20260824';ZIP=STAGE/'PAISHU-Codex-Current.zip'
BLOCKER=ROOT/'CURRENT-V2-FROZEN-ZIP-SECRET-REVIEW-BLOCKER.json';REVIEW=ROOT/'CURRENT-V2-FROZEN-ZIP-PRIVATE-SECRET-REVIEW.json';QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json'
OUT=ROOT/'CURRENT-V2-EXACT76-DEPENDENCY-REVIEW.json';PROFILE=ROOT/'CURRENT-V2-EXACT76-SANITATION-PROFILE.json';PROPOSAL=ROOT/'CURRENT-V2-EXACT76-REBUILD-PROPOSAL.json'
EXPECTED={'blocker':'a349fcffa56028ba9b52580e4f2f665d70350123d40bf00042849ada9ce8e013','review':'f3552af001b89152a2f21ed899a4135b8ceacbbc005eb08b6126c7953c93ccde','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57','queue':'9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def write(path,value):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(value));os.fsync(fd)
 finally:os.close(fd)
def exact_matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def main():
 if any(p.exists() or p.is_symlink() for p in (OUT,PROFILE,PROPOSAL)):raise RuntimeError('output exists')
 if sha(BLOCKER)!=EXPECTED['blocker'] or sha(REVIEW)!=EXPECTED['review'] or sha(ZIP)!=EXPECTED['zip'] or sha(QUEUE)!=EXPECTED['queue']:raise RuntimeError('binding drift')
 review=json.loads(REVIEW.read_text());frozen={r['record_id_sha256']:r for r in review['records'] if r['final_classification']!='safe_noncredential'}
 if len(frozen)!=76:raise RuntimeError('exact76 drift')
 records=[]
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  selected_members={r['member_path_sha256'] for r in frozen.values()}
  if not selected_members<=set(names):raise RuntimeError('member map drift')
  for path_hash in sorted(selected_members):
   name=names[path_hash];data=z.read(name);member_sha=shab(data)
   try:text=data.decode('utf-8')
   except UnicodeDecodeError:raise RuntimeError('selected member not text')
   relative=name.split('/',1)[1] if '/' in name else name;source=PROJECT/relative
   source_ok=source.is_file() and not source.is_symlink();source_sha=sha(source) if source_ok else None;source_mode=f'{stat.S_IMODE(source.stat().st_mode):04o}' if source_ok else None;byte_parity=source_ok and source.read_bytes()==data
   parts=Path(relative).parts;optional_zone=any(p in {'tests','test','examples','example','fixtures','fixture'} for p in parts) or Path(relative).name.startswith('test_')
   code_runtime=Path(relative).suffix in {'.py','.js','.mjs','.ts','.sh','.toml','.json','.yaml','.yml'} and not optional_zone
   owner_root=None
   if 'portable-runtime' in parts and 'skills' in parts:
    try:i=parts.index('skills');owner_root=PROJECT/Path(*parts[:i+2])
    except Exception:pass
   dependency_blobs=[];dependency_hit=False
   if owner_root and owner_root.is_dir():
    for entry in ('SKILL.md','AGENT_RUNTIME.md','MANIFEST.md'):
     p=owner_root/entry
     if p.is_file() and not p.is_symlink():
      blob=p.read_bytes();dependency_blobs.append(shab(blob))
      try:dependency_hit=dependency_hit or Path(relative).name in blob.decode('utf-8') or str(Path(relative).relative_to(owner_root)).replace('\\','/') in blob.decode('utf-8')
      except (UnicodeDecodeError,ValueError):pass
   for index,(kind,value,match) in enumerate(exact_matches(text)):
    context=text[max(0,match.start()-240):min(len(text),match.end()+240)];rid=shab(canon({'member':path_hash,'member_sha':member_sha,'kind':kind,'index':index,'context':shab(context.encode()),'value':shab(value.encode())}))
    if rid not in frozen:continue
    lower=value.lower();clower=context.lower();nonliteral=(value.startswith(('$','${')) or 'os.environ' in value or 'getenv(' in value or 'process.env' in value or value=='<REDACTED_EXAMPLE>' or any(x in lower for x in ('placeholder','example','dummy','changeme','your_','your-','fake','sample')))
    if kind=='private_key' or (code_runtime and not nonliteral):disp='block_required_runtime_literal';reason='required_runtime_literal_or_private_key'
    elif nonliteral:disp='retain_nonliteral_with_evidence';reason='explicit_nonliteral_or_placeholder'
    elif optional_zone and not dependency_hit:disp='exclude_optional_member';reason='optional_test_example_without_owner_dependency'
    elif Path(relative).suffix.lower() in {'.md','.txt','.rst'}:disp='package_only_redact_required_documentation';reason='documentation_literal_requires_exact_package_redaction'
    else:disp='block_required_runtime_literal';reason='dependency_or_execution_ambiguity'
    records.append({'record_id_sha256':rid,'member_path_sha256':path_hash,'member_sha256':member_sha,'canonical_source_path_sha256':shab(str(source).encode()) if source_ok else None,'canonical_source_sha256':source_sha,'canonical_source_mode':source_mode,'source_byte_parity':byte_parity,'dependency_class':'optional_test_or_example' if optional_zone else ('runtime_or_config' if code_runtime else 'documentation_or_reference'),'owner_dependency_reference':dependency_hit,'dependency_evidence_digest':shab(canon(sorted(dependency_blobs))),'disposition':disp,'redacted_reason':reason,'context_sha256':shab(context.encode()),'matched_value_sha256':shab(value.encode()),'raw_path_included':False,'raw_value_included':False,'raw_context_included':False})
 if set(r['record_id_sha256'] for r in records)!=set(frozen):raise RuntimeError('frozen record reconciliation drift')
 counts=Counter(r['disposition'] for r in records);blocking=counts['block_required_runtime_literal'];ambiguous=sum(not r['source_byte_parity'] and r['disposition'] not in {'retain_nonliteral_with_evidence'} for r in records)
 artifact={'schema_version':'paishu-security-owner/current-v2-exact76-dependency-review-v1','status':'RESOLVABLE' if blocking==0 and ambiguous==0 else 'BLOCKED','zip_sha256':EXPECTED['zip'],'record_count':76,'record_set_digest':shab(canon(records)),'disposition_counts':dict(sorted(counts.items())),'blocking_count':blocking,'source_mismatch_ambiguity_count':ambiguous,'raw_paths_included':False,'raw_values_included':False,'raw_context_included':False,'records':records,'zip_modified':False}
 write(OUT,artifact)
 if artifact['status']=='RESOLVABLE':
  profile={'schema_version':'paishu-rule-governor/current-v2-exact76-sanitation-profile-v1','status':'FROZEN','review_sha256':sha(OUT),'zip_pre_sha256':EXPECTED['zip'],'record_count':76,'records':[{k:r[k] for k in ('record_id_sha256','member_path_sha256','member_sha256','context_sha256','matched_value_sha256','disposition','dependency_evidence_digest')} for r in records],'exclusion_member_set_digest':shab(canon(sorted(set(r['member_path_sha256'] for r in records if r['disposition']=='exclude_optional_member')))),'redaction_record_set_digest':shab(canon(sorted(r['record_id_sha256'] for r in records if r['disposition']=='package_only_redact_required_documentation'))),'retained_record_set_digest':shab(canon(sorted(r['record_id_sha256'] for r in records if r['disposition']=='retain_nonliteral_with_evidence'))),'replacement_literal_sha256':shab(b'<REDACTED_EXAMPLE>'),'raw_included':False}
  write(PROFILE,profile);proposal={'schema_version':'paishu-rule-governor/current-v2-exact76-rebuild-proposal-v1','status':'authorized_by_option1_for_one_package_only_candidate','profile_sha256':sha(PROFILE),'source_zip_sha256':EXPECTED['zip'],'source_or_runtime_write':False,'current_apply_authority':False,'target_digest':shab(canon(profile['records']))};proposal['plan_digest']=shab(canon(proposal));write(PROPOSAL,proposal)
 print(json.dumps({'ok':artifact['status']=='RESOLVABLE','artifact_sha256':sha(OUT),'record_set_digest':artifact['record_set_digest'],'disposition_counts':artifact['disposition_counts'],'blocking_count':blocking,'ambiguity_count':ambiguous,'profile_sha256':sha(PROFILE) if PROFILE.exists() else None,'proposal_sha256':sha(PROPOSAL) if PROPOSAL.exists() else None},sort_keys=True))
 return 0 if artifact['status']=='RESOLVABLE' else 2
if __name__=='__main__':raise SystemExit(main())
