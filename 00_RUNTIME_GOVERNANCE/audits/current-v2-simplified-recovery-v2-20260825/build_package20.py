#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,math,os,re,shutil,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path

PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
STAGE=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/temp-current-v2'
OLDROOT=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2'
BUILDER=PROJECT/'scripts/build_current_package.py'; CURRENT=PROJECT/'输出/资产包工作区/Current'
NAMES=['PAISHU-Codex-Current.zip','PAISHU-Codex-Current.SHA256.txt','PAISHU-Codex-Current.install.sh','PAISHU-Codex-Current.install.sh.SHA256.txt','PAISHU-Codex-Current.system-prompt-runtime.txt','PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt']
QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json'
BLOCKER=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/SOURCE-OVERLAY-RECEIPT.json'
CANDROOT=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';CAND10=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/source10-candidates';SETS=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-credential-field-rebase-v23-20260824/EXACT31-SECURE-RESOLUTION-SETS.json';INDEX=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-exact31-deep-source-review-v20-20260824/EXACT31-RECONSTRUCTED-INDEX.json';ROTATION=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-credential-field-rebase-v23-20260824/CREDENTIAL-ROTATION-REQUEST.json'
EX59=OLDROOT/'CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT59.json';EX37=OLDROOT/'CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT37-SOURCE-BACKED.json';EX21=OLDROOT/'security-owner-exact21-v1/EXACT21-PRIVATE-SECURITY-REVIEW.json';PRINT=OLDROOT/'PRINT-IMAGE-PORTABLE-TREE-PLAN.json'
EXPECTED={'blocker':'8681fd08b7c3ee9e6e2cc636f92001761f10e8f81062ab2ec71fa48d23b34d82','queue':'9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf','old_zip':'211793877ca6ef6d3656d1c5defa73271dbeeef43b87d701b059468fa7948575','memory':'55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09','private_digest':'acdd09d7634bb764c5725b730fe4e4c2601d348b3bd8ca4d02585e986ad4281f','print_tree':'b52572a683065161a9284931f74fc2b1cc3c290a9244b91cbbc4d544df1be012'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');REPL='<REDACTED_EXAMPLE>'
NOOP_ID='82fc8bf45c3d4a30aeab92be58763a32fb42731660cedddda48442b71f45f1be'
PLACE=re.compile(r'(?i)(your[_-]?|replace|change[-_]?me|placeholder|example|dummy|fake|test|xxx|<[^>]+>|\$\{|\$[A-Z_]+|not[-_]?a[-_]?real)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|secretstr|env\[|os\.getenv|system\.getenv)');CODE=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.]*(?:\([^)]*\))?[;,)]?$')
def entropy(s):
 if not s:return 0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def safe_match(name,text,m,kind,value):
 if kind=='private_key':return False
 v=value.strip('"\'` ,;') if value else ''
 if len(v)>=20 and entropy(v)>=3.5 and re.fullmatch(r'[A-Za-z0-9_./+=:-]+',v or ''):return False
 if PLACE.search(v) or ENV.search(v) or CODE.fullmatch(v):return True
 ctx=text[max(0,m.start()-180):min(len(text),m.end()+180)];lower=name.lower();explicit=bool(re.search(r'(?i)(example|sample|placeholder|replace|dummy|fake|fixture|mock)',ctx));fence='```' in ctx
 return ((('/test' in lower or 'tests/' in lower) and explicit) or (('.example' in lower or '/examples/' in lower) and explicit) or (('/docs/' in lower or '/references/' in lower or lower.endswith('/skill.md')) and (explicit or fence)))
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def replacement_span(m,value):
 start,end=m.span(2)
 if value and value[0] in {'"',"'",'`'}:
  close=value.rfind(value[0])
  if close>0:return start+1,start+close
 return start,end
def module():
 scripts=BUILDER.parent.resolve(strict=True)
 if scripts!=PROJECT/'scripts' or BUILDER.is_symlink():raise RuntimeError('builder identity drift')
 before=list(sys.path);sys.path.insert(0,str(scripts))
 try:
  spec=importlib.util.spec_from_file_location('current_v2_builder',BUILDER);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
 finally:sys.path[:]=before
def main():
 if STAGE.exists() or STAGE.is_symlink():raise RuntimeError('staging not absent')
 if sha(BLOCKER)!=EXPECTED['blocker'] or sha(QUEUE)!=EXPECTED['queue'] or sha(CURRENT/NAMES[0])!=EXPECTED['old_zip']:raise RuntimeError('binding drift')
 q=json.loads(QUEUE.read_text());
 if q['revision']!=147 or q['state']!='PARTIAL' or q['current_stage']!='CLOSEOUT' or q.get('lease') is not None:raise RuntimeError('queue drift')
 os.mkdir(STAGE,0o700);os.chmod(STAGE,0o700)
 m=module();exact59=json.loads(EX59.read_text());exact37=json.loads(EX37.read_text());exact21=json.loads(EX21.read_text());printplan=json.loads(PRINT.read_text())
 path_map={shab(r['member_path'].encode()):r for r in exact59['records']};by_id={r['record_id_sha256']:r for r in exact37['records']};unresolved=[r for r in exact21['records'] if r['final_classification'] in {'real_or_unresolved','real_credential'}]
 if len(unresolved)!=5 or printplan['candidate_tree_digest']!=EXPECTED['print_tree'] or len(printplan['files'])!=8:raise RuntimeError('frozen profile drift')
 red_by_path={}
 candidate_hashes={sha(p) for p in CANDROOT.rglob('*') if p.is_file()}
 for r in unresolved:
  if r['record_id_sha256']==NOOP_ID:continue
  src=by_id[r['record_id_sha256']];member=path_map[src['member_path_sha256']];red_by_path.setdefault(member['member_path'],[]).append({'record_id_sha256':r['record_id_sha256'],'member_sha256':member['member_sha256'],'pattern_class':src['pattern_class'],'context_sha256':src['context_sha256']})
 secure_sets=json.loads(SETS.read_text());locators={r['record_id_sha256']:r for r in json.loads(INDEX.read_text())['locators']};package_by_path={}
 for row in secure_sets['package_records']:
  loc=locators[row['record_id_sha256']];package_by_path.setdefault(loc['member_path_sha256'],[]).append(loc)
 exclude_hashes={row['member_path_sha256'] for row in secure_sets['exclude_records']}
 rotation=json.loads(ROTATION.read_text());rotation_value_hash=rotation['value_sha256'];rotation_member_hash=rotation['member_path'].encode();rotation_member_path_hash=shab(rotation_member_hash)
 with tempfile.TemporaryDirectory(prefix='current-v2-',dir='/private/tmp') as td:
  tmp=Path(td);payload=tmp/m.PACKAGE_NAME;payload.mkdir()
  for rel in m.INCLUDED_PATHS:m.copy_item(PROJECT/rel,payload/rel)
  for candidate_root in (CANDROOT,CAND10):
   for candidate in candidate_root.rglob('*'):
    if candidate.is_file():
     target=payload/candidate.relative_to(candidate_root);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(candidate,target)
  managed=payload/'portable-runtime/.codex/skills/.system'
  if managed.exists():shutil.rmtree(managed)
  m.write_condensed_runtime_memory(payload);m.write_packaged_system_prompts(payload);m.scrub_package_brand_tree(payload)
  raw=tmp/'raw.zip';m.write_archive(payload,raw);m.write_external_installer(tmp);m.write_external_runtime_prompt(tmp)
  private_rows=[];print_rows=[];red_records=[];package_red_records=[];excluded20=[];all_before=[];all_after=[]
  with zipfile.ZipFile(raw) as src,zipfile.ZipFile(STAGE/NAMES[0],'w') as dst:
   for info in src.infolist():
    all_before.append(info.filename);data=src.read(info.filename)
    path_hash=shab(info.filename.encode())
    if path_hash in exclude_hashes:
     excluded20.append({'path_sha256':path_hash,'member_sha256':shab(data)});continue
    private='raw_variant_preservation' in info.filename or info.filename.endswith('/raw_memories.md')
    print_member='/portable-runtime/.codex/skills/print-image-reconstruction/' in info.filename
    if private:
     private_rows.append({'path_sha256':shab(info.filename.encode()),'sha256':shab(data)});continue
    if print_member:
     suffix=info.filename.split('/portable-runtime/.codex/skills/print-image-reconstruction/',1)[1];expected=next((x for x in printplan['files'] if x['path']==suffix),None)
     if expected is None or shab(data)!=expected['sha256']:raise RuntimeError('print exact8 drift')
     print_rows.append({'path_sha256':shab(info.filename.encode()),'sha256':shab(data)});continue
    if info.filename in red_by_path:
     if shab(data)!=red_by_path[info.filename][0]['member_sha256'] and shab(data) not in candidate_hashes:raise RuntimeError('redaction member drift')
     text=data.decode('utf-8');changes=[]
     for row in red_by_path[info.filename]:
      found=[]
      for kind,value,match in matches(text):
       ctx=shab(text[max(0,match.start()-180):min(len(text),match.end()+180)].encode())
       if kind==row['pattern_class'] and ctx==row['context_sha256']:found.append((value,match))
      if len(found)!=1:raise RuntimeError('redaction context drift')
      start,end=replacement_span(found[0][1],found[0][0]);changes.append((start,end,row))
     for start,end,row in sorted(changes,reverse=True):text=text[:start]+REPL+text[end:]
     data=text.encode();post=shab(data)
     for _,_,row in changes:red_records.append({'record_id_sha256':row['record_id_sha256'],'member_path_sha256':shab(info.filename.encode()),'member_pre_sha256':row['member_sha256'],'context_sha256':row['context_sha256'],'replacement_sha256':shab(REPL.encode()),'member_post_sha256':post})
    if path_hash in package_by_path:
     text=data.decode('utf-8');changes=[]
     for loc in package_by_path[path_hash]:
      found=[(value,match) for kind,value,match in matches(text) if shab(value.encode())==loc['value_sha256']]
      if len(found)!=1:raise RuntimeError('package20 locator drift')
      start,end=replacement_span(found[0][1],found[0][0]);changes.append((start,end,loc))
     for start,end,loc in sorted(changes,reverse=True):text=text[:start]+REPL+text[end:]
     data=text.encode()
     for _,_,loc in changes:package_red_records.append({'record_id_sha256':loc['record_id_sha256'],'path_sha256':path_hash,'post_member_sha256':shab(data)})
    dst.writestr(info,data);all_after.append(info.filename)
  if len(private_rows)!=7 or shab(canon(sorted([next(n for n in all_before if shab(n.encode())==r['path_sha256']) for r in private_rows])))!=EXPECTED['private_digest']:raise RuntimeError('private exact7 drift')
  if len(print_rows)!=8 or {r['sha256'] for r in print_rows}!={x['sha256'] for x in printplan['files']}:raise RuntimeError('print exact8 set drift')
  if len(red_records)!=4:raise RuntimeError('redaction exact5 drift')
  if len(package_red_records)!=19 or len(excluded20)!=1:raise RuntimeError('package20 count drift')
  for name in NAMES[2:]:shutil.copy2(tmp/name,STAGE/name)
  (STAGE/NAMES[1]).write_text(f'{sha(STAGE/NAMES[0])}  {NAMES[0]}\n')
 if sorted(p.name for p in STAGE.iterdir())!=sorted(NAMES):raise RuntimeError('exact6 drift')
 if subprocess.run(['bash','-n',str(STAGE/NAMES[2])]).returncode:raise RuntimeError('installer syntax')
 for side,target in ((NAMES[1],NAMES[0]),(NAMES[3],NAMES[2]),(NAMES[5],NAMES[4])):
  if (STAGE/side).read_text().split()[0]!=sha(STAGE/target):raise RuntimeError('checksum drift')
 retired=('SHENLAN','shenlan','深澜'); secret_hits=0;rotation_bound=0
 with zipfile.ZipFile(STAGE/NAMES[0]) as z:
  if z.testzip() is not None or len(z.namelist())!=len(set(z.namelist())):raise RuntimeError('zip integrity')
  if any('raw_variant_preservation' in n or n.endswith('/raw_memories.md') or '/print-image-reconstruction/' in n for n in z.namelist()):raise RuntimeError('exclusion residue')
  for info in z.infolist():
   data=z.read(info.filename)
   if any(x in info.filename for x in retired):raise RuntimeError('white label path')
   if b'\0' in data:continue
   try:text=data.decode()
   except UnicodeDecodeError:continue
   if any(x in text for x in retired):raise RuntimeError('white label content')
   for kind,value,match in matches(text):
    if shab(info.filename.encode())==rotation_member_path_hash and shab(value.encode())==rotation_value_hash:rotation_bound+=1;continue
    if not safe_match(info.filename,text,match,kind,value):secret_hits+=1
 if secret_hits:raise RuntimeError('unresolved secret hits')
 if rotation_bound!=1:raise RuntimeError('rotation boundary drift')
 pre={str(CURRENT/n):sha(CURRENT/n) for n in NAMES};post={str(CURRENT/n):sha(STAGE/n) for n in NAMES}
 receipt={'schema_version':'paishu-rule-governor/current-v2-package20-build-receipt-v1','status':'READY_RELEASE_BLOCKED_ROTATION','staging':str(STAGE),'mode':'0700','target_count':6,'pre_sha256':pre,'post_sha256':post,'zip_sha256':post[str(CURRENT/NAMES[0])],'redaction_count':5,'redaction_applied_count':4,'redaction_source_satisfied_count':1,'package20_redaction_count':19,'package20_exclusion_count':1,'redaction_unresolved_count':0,'redaction_extra_count':0,'private_exclusion_count':7,'print_exclusion_count':8,'secret_unresolved_count':0,'rotation_bound_count':1,'rotation_completed':False,'release_blocked_until_rotation':True,'white_label':True,'memory_digest':EXPECTED['memory'],'queue_sha256':EXPECTED['queue'],'old_current_zip_sha256':EXPECTED['old_zip'],'rollback':'restore exact six preimages','no_seventh':True}
 receipt['target_digest']=shab(canon({'targets':sorted(pre),'pre':pre,'post':post}));receipt['apply_digest']=shab(canon({'target_digest':receipt['target_digest'],'rollback':receipt['rollback']}));receipt['closure_digest']=shab(canon({'zip':receipt['zip_sha256'],'memory':EXPECTED['memory'],'secret':0,'private':0,'print':0}));receipt['plan_digest']=shab(canon(receipt))
 rp=STAGE.parent/'CURRENT-V2-EXACT6-BUILD-RECEIPT.json';rp.write_bytes(canon(receipt));os.chmod(rp,0o600)
 print(json.dumps({'ok':True,'receipt_sha256':sha(rp),**{k:receipt[k] for k in ['zip_sha256','target_digest','apply_digest','closure_digest','plan_digest']}},sort_keys=True))
if __name__=='__main__':main()
