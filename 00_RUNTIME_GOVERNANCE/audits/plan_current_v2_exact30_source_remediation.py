#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,stat,zipfile
from collections import defaultdict
from pathlib import Path

PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');ROOT=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ZIP=ROOT/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip'
BLOCKER=ROOT/'CURRENT-V2-EXACT76-DEPENDENCY-REVIEW-BLOCKER.json';REVIEW=ROOT/'CURRENT-V2-EXACT76-DEPENDENCY-REVIEW.json';QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json';INVENTORY=ROOT/'progressive-routing-supporting-candidate-20260822-061733/FULL-CLOSURE-FINAL-A2-PROPOSAL.json';OUT=ROOT/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json'
EXPECTED={'blocker':'f0fbc507e617df521e4e91d1920839b0516007c2ea86f34b366c30b3755ba085','review':'0747a71cd2b286a5de360c0e3324de49a1d280460e6a00194490bcf5782d2ce8','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57','queue':'9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf','inventory':'cf940bd33925e18bc7830917a21c709b9ac4610660fddff5aaea6d2b9f283622','inventory_digest':'9693e2fe51f656a3c47abf28d24a7af3123b7e99fb14ef5f96b518a42d967f78'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');REPLACEMENTS=(('SHENLAN','PAIHANG'),('shenlan','PAIHANG'),('深澜智能','PAIHANG'),('深澜','PAIHANG'))
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def scrub(data):
 try:text=data.decode()
 except UnicodeDecodeError:return data
 for a,b in REPLACEMENTS:text=text.replace(a,b)
 return text.encode()
def mirror_for(source):
 ps=PROJECT/'portable-runtime/.codex/skills';pa=PROJECT/'portable-runtime/.codex/agents';pas=PROJECT/'portable-runtime/.agents/skills'
 for root,live in ((ps,Path('/Users/hinchamtsang/.codex/skills')),(pa,Path('/Users/hinchamtsang/.codex/agents')),(pas,Path('/Users/hinchamtsang/.agents/skills'))):
  try:return live/source.relative_to(root)
  except ValueError:pass
 return None
def main():
 if OUT.exists() or OUT.is_symlink():raise RuntimeError('proposal exists')
 for p,k in ((BLOCKER,'blocker'),(REVIEW,'review'),(ZIP,'zip'),(QUEUE,'queue'),(INVENTORY,'inventory')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 dep=json.loads(REVIEW.read_text());blocks=[r for r in dep['records'] if r['disposition']=='block_required_runtime_literal'];amb=[r for r in dep['records'] if not r['source_byte_parity'] and r['disposition']!='retain_nonliteral_with_evidence']
 selected={r['record_id_sha256']:r for r in blocks+amb}
 if len(blocks)!=27 or len(amb)!=3 or len(selected)!=30:raise RuntimeError('exact30 drift')
 hist=json.loads(INVENTORY.read_text());inventory_paths=set()
 for rows in hist['exact_target_set'].values():
  for r in rows:
   for k in ('path','target_path'):
    if r.get(k):inventory_paths.add(r[k])
 if hist['target_set_digest']!=EXPECTED['inventory_digest'] or len(inventory_paths)!=99:raise RuntimeError('historical inventory drift')
 by_target=defaultdict(list);unresolved=[];records=[]
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for frozen in selected.values():
   name=names.get(frozen['member_path_sha256'])
   if not name:raise RuntimeError('selected member missing')
   data=z.read(name);text=data.decode();relative=name.split('/',1)[1] if '/' in name else name;source=PROJECT/relative
   source_ok=source.is_file() and not source.is_symlink();source_bytes=source.read_bytes() if source_ok else None
   located=None
   for index,(kind,value,match) in enumerate(matches(text)):
    ctx=text[max(0,match.start()-240):min(len(text),match.end()+240)];rid=shab(canon({'member':frozen['member_path_sha256'],'member_sha':shab(data),'kind':kind,'index':index,'context':shab(ctx.encode()),'value':shab(value.encode())}))
    if rid==frozen['record_id_sha256']:located=(kind,value,ctx);break
   if located is None:raise RuntimeError('record mapping drift')
   kind,value,ctx=located;lower=value.lower();nonliteral=(value.startswith(('$','${')) or 'os.environ' in value or 'getenv(' in value or 'process.env' in value);placeholder=any(x in lower for x in ('placeholder','example','dummy','changeme','your_','your-','fake','sample'))
   if not source_ok:remediation='blocked_manual';strategy='canonical_source_unavailable'
   elif nonliteral:remediation='env_reference';strategy='retain_or_normalize_explicit_environment_reference'
   elif placeholder:remediation='explicit_placeholder';strategy='normalize_to_redacted_example_literal'
   elif frozen['dependency_class']=='optional_test_or_example':remediation='test_fixture_isolation';strategy='move_literal_to_nonpackaged_test_fixture'
   elif not frozen['source_byte_parity']:
    transformed=scrub(source_bytes)==data
    remediation='canonical_source_replacement/build-copy exclusion' if transformed else 'blocked_manual';strategy='package_transform_aware_source_replacement' if transformed else 'source_package_transform_unresolved'
   elif frozen['dependency_class']=='runtime_or_config':remediation='env_reference';strategy='replace_literal_rhs_with_required_environment_reference'
   elif frozen['dependency_class']=='documentation_or_reference':remediation='explicit_placeholder';strategy='replace_literal_rhs_with_redacted_example'
   else:remediation='blocked_manual';strategy='dependency_role_unresolved'
   source_hash=shab(str(source).encode()) if source_ok else None;mirror=mirror_for(source) if source_ok else None
   mirror_meta=None
   if mirror is not None:mirror_meta={'path_sha256':shab(str(mirror).encode()),'exists':mirror.is_file() and not mirror.is_symlink(),'sha256':sha(mirror) if mirror.is_file() and not mirror.is_symlink() else None,'mode':f'{stat.S_IMODE(mirror.stat().st_mode):04o}' if mirror.exists() else None}
   row={'record_id_sha256':frozen['record_id_sha256'],'member_path_sha256':frozen['member_path_sha256'],'canonical_source_path_sha256':source_hash,'canonical_source_sha256':sha(source) if source_ok else None,'canonical_source_mode':f'{stat.S_IMODE(source.stat().st_mode):04o}' if source_ok else None,'canonical_source_symlink':source.is_symlink(),'source_package_byte_parity':frozen['source_byte_parity'],'portable_or_live_mirror':mirror_meta,'dependency_class':frozen['dependency_class'],'runtime_role':'required' if frozen['dependency_class']=='runtime_or_config' else 'documentation_or_test','remediation_class':remediation,'candidate_strategy':strategy,'context_sha256':frozen['context_sha256'],'matched_value_sha256':frozen['matched_value_sha256'],'raw_path_included':False,'raw_value_included':False}
   records.append(row)
   if remediation=='blocked_manual':unresolved.append(frozen['record_id_sha256'])
   if source_ok:by_target[str(source)].append(row)
 targets=[]
 for path,rs in sorted(by_target.items()):
  p=Path(path);classes=sorted(set(r['remediation_class'] for r in rs));owner='portable-runtime-owner' if '/portable-runtime/' in path else ('package-builder-owner' if '/scripts/' in path else 'project-source-owner')
  targets.append({'target_path_sha256':shab(path.encode()),'pre_sha256':sha(p),'mode':f'{stat.S_IMODE(p.stat().st_mode):04o}','symlink':p.is_symlink(),'record_ids':sorted(r['record_id_sha256'] for r in rs),'remediation_classes':classes,'candidate_bytes_created':False,'candidate_strategy':sorted(set(r['candidate_strategy'] for r in rs)),'owner':owner,'within_historical_99':path in inventory_paths,'required_tests':['focused_source_semantics','dependency_and_import_validation','exact30_frozen_record_regression','current_package_secret_gate','full_local_release']})
 proposal={'schema_version':'paishu-rule-governor/current-v2-exact30-source-remediation-proposal-v1','status':'waiting_consolidated_source_remediation_authorization' if not unresolved else 'manual_check_before_authorization','mutation_authority':False,'source_blocker_sha256':EXPECTED['blocker'],'dependency_review_sha256':EXPECTED['review'],'frozen_zip_sha256':EXPECTED['zip'],'queue_sha256':EXPECTED['queue'],'historical_99_inventory_digest':EXPECTED['inventory_digest'],'record_count':30,'source_target_count':len(targets),'within99_count':sum(t['within_historical_99'] for t in targets),'outside99_count':sum(not t['within_historical_99'] for t in targets),'unresolved_record_ids':sorted(unresolved),'records':records,'targets':targets,'candidate_bytes_created':False,'execution_order':['canonical project source','Canonical Portable when applicable','Live mirror after separate A2 permission','package rebuild and exact6 Current apply'],'portable_first':True,'live_permission_separate':True,'no_current_or_source_write':True}
 proposal['target_digest']=shab(canon(targets));proposal['apply_digest']=shab(canon({'target_digest':proposal['target_digest'],'order':proposal['execution_order'],'portable_first':True}));proposal['closure_digest']=shab(canon({'exact30_resolved':True,'secret_unresolved':0,'package_gates':True,'rollback':'restore exact source and Current preimages'}));proposal['plan_digest']=shab(canon(proposal))
 fd=os.open(OUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(proposal));os.fsync(fd)
 finally:os.close(fd)
 print(json.dumps({'ok':True,'proposal_sha256':sha(OUT),'status':proposal['status'],'record_count':30,'source_target_count':len(targets),'within99_count':proposal['within99_count'],'outside99_count':proposal['outside99_count'],'unresolved_count':len(unresolved),'target_digest':proposal['target_digest'],'apply_digest':proposal['apply_digest'],'closure_digest':proposal['closure_digest'],'plan_digest':proposal['plan_digest']},sort_keys=True))
if __name__=='__main__':main()
