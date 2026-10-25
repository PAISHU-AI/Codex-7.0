#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,shutil,stat,subprocess,zipfile
from pathlib import Path
ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2");PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");OLD=ROOT/"current-six-staging";NEW=ROOT/"current-six-public-v2";OLDZIP=OLD/"PAISHU-Codex-Current.zip";NEWZIP=NEW/"PAISHU-Codex-Current.zip";QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json";EX59=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT59.json";EX37=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT37-SOURCE-BACKED.json";EX21=ROOT/"security-owner-exact21-v1/EXACT21-PRIVATE-SECURITY-REVIEW.json";EXACT7_DIGEST="acdd09d7634bb764c5725b730fe4e4c2601d348b3bd8ca4d02585e986ad4281f";OLDZIP_SHA="bb6ce3d0b806d987ba3cd89d27768e23ec95705297e5ffd5d7245e21b4f81e8b";REPL='<REDACTED_EXAMPLE>';NAMES=["PAISHU-Codex-Current.zip","PAISHU-Codex-Current.SHA256.txt","PAISHU-Codex-Current.install.sh","PAISHU-Codex-Current.install.sh.SHA256.txt","PAISHU-Codex-Current.system-prompt-runtime.txt","PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt"]
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 d=hashlib.sha256()
 with Path(p).open('rb') as h:
  for b in iter(lambda:h.read(1024*1024),b''):d.update(b)
 return d.hexdigest()
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def exclusive(path,payload):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,payload);os.fsync(fd)
 finally:os.close(fd)
def main():
 q=json.loads(QUEUE.read_text());
 if q['revision']!=135 or q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']!='WAITING_APPROVAL' or any(x.get('lease') for x in q['tasks'].values()):raise RuntimeError('Queue drift')
 if sha(OLDZIP)!=OLDZIP_SHA or NEW.exists() or NEW.is_symlink():raise RuntimeError('candidate prestate drift')
 os.mkdir(NEW,0o700)
 exact59=json.loads(EX59.read_text());exact37=json.loads(EX37.read_text());exact21=json.loads(EX21.read_text());path_map={shab(r['member_path'].encode()):r['member_path'] for r in exact59['records']};by_id={r['record_id_sha256']:r for r in exact37['records']};unresolved=[r for r in exact21['records'] if r['final_classification'] in {'real_or_unresolved','real_credential'}]
 if len(unresolved)!=5:raise RuntimeError('exact5 drift')
 exact5=[]
 for r in unresolved:
  row=by_id[r['record_id_sha256']];exact5.append({'record_id_sha256':r['record_id_sha256'],'member_path':path_map[row['member_path_sha256']],'member_path_sha256':row['member_path_sha256'],'member_pre_sha256':row['member_sha256'],'context_sha256':row['context_sha256'],'replacement_literal_sha256':shab(REPL.encode())})
 excluded=[];member_post={};old_order=[];new_order=[]
 with zipfile.ZipFile(OLDZIP) as src,zipfile.ZipFile(NEWZIP,'w') as dst:
  for info in src.infolist():
   old_order.append(info.filename);private='raw_variant_preservation' in info.filename or info.filename.endswith('/raw_memories.md')
   if private:
    excluded.append({'member_path_sha256':shab(info.filename.encode()),'member_sha256':shab(src.read(info.filename)),'excluded':True});continue
   data=src.read(info.filename);dst.writestr(info,data);new_order.append(info.filename);member_post[shab(info.filename.encode())]=shab(data)
 if len(excluded)!=7 or shab(canon(sorted([next(n for n in old_order if shab(n.encode())==r['member_path_sha256']) for r in excluded])))!=EXACT7_DIGEST:raise RuntimeError('exact7 drift')
 if new_order!=[n for n in old_order if shab(n.encode()) not in {r['member_path_sha256'] for r in excluded}]:raise RuntimeError('member order drift')
 for r in exact5:
  post=member_post.get(r['member_path_sha256'])
  if post is None:raise RuntimeError('exact5 unexpectedly excluded')
  r['member_post_sha256']=post
 # copy remaining five exact artifacts; update ZIP sidecar only
 for name in NAMES[2:]:shutil.copy2(OLD/name,NEW/name)
 (NEW/NAMES[1]).write_text(f'{sha(NEWZIP)}  {NAMES[0]}\n',encoding='utf-8')
 # gates
 with zipfile.ZipFile(NEWZIP) as z:
  if z.testzip() is not None or len(z.namelist())!=len(set(z.namelist())):raise RuntimeError('ZIP integrity drift')
  if any('raw_variant_preservation' in n or n.endswith('/raw_memories.md') for n in z.namelist()):raise RuntimeError('private raw residue')
  if not any(n.endswith('/00_RUNTIME_GOVERNANCE/state/runtime-version.json') for n in z.namelist()):raise RuntimeError('runtime missing')
  if not any(n.endswith('/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py') for n in z.namelist()):raise RuntimeError('Agent missing')
  for info in z.infolist():
   if info.is_dir():continue
   data=z.read(info.filename)
   if b'\0' in data:continue
   try:text=data.decode('utf-8')
   except UnicodeDecodeError:continue
   if any(t in text or t in info.filename for t in ('SHENLAN','shenlan','深澜')):raise RuntimeError('white-label residue')
 if sorted(p.name for p in NEW.iterdir())!=sorted(NAMES):raise RuntimeError('exact6 drift')
 if subprocess.run(['bash','-n',str(NEW/NAMES[2])]).returncode!=0:raise RuntimeError('installer syntax')
 if (NEW/NAMES[3]).read_text().split()[0]!=sha(NEW/NAMES[2]) or (NEW/NAMES[5]).read_text().split()[0]!=sha(NEW/NAMES[4]) or (NEW/NAMES[1]).read_text().split()[0]!=sha(NEW/NAMES[0]):raise RuntimeError('sidecar drift')
 redaction={'schema_version':'paishu-rule-governor/current-zip-exact5-redaction-hash-manifest-v1','record_count':5,'replacement_literal_sha256':shab(REPL.encode()),'raw_original_values_included':False,'records':[{k:v for k,v in r.items() if k!='member_path'} for r in exact5]};redpath=ROOT/'CURRENT-ZIP-EXACT5-REDACTION-HASH-MANIFEST.json';exclusive(redpath,canon(redaction));expath=ROOT/'CURRENT-ZIP-EXACT7-EXCLUSION-HASH-MANIFEST.json';exclusive(expath,canon({'schema_version':'paishu-rule-governor/current-zip-exact7-exclusion-hash-manifest-v1','record_count':7,'path_set_digest':EXACT7_DIGEST,'raw_paths_included':False,'records':excluded}))
 current=PROJECT/'输出/资产包工作区/Current';pre={str(current/n):sha(current/n) for n in NAMES};post={str(current/n):sha(NEW/n) for n in NAMES};source_digest=shab(canon({'memory':'55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09','runtime':'f18cffb592430ed6452a6868fd9ea38efa949fd3635fb710d28d250d9452243f','redaction':sha(redpath),'exclusion':sha(expath)}));plan_digest=shab(canon({'targets':sorted(pre),'pre':pre,'post':post,'source_digest':source_digest,'count':6}));proposal={'schema_version':'paishu-rule-governor/current-six-public-final-proposal-v1','status':'ready_for_exact_current_replace','queue_revision':135,'queue_sha256':'f590d84e2559051cb1a4c1a29d247b2b8f858b1c33b62496f011e91d01fd31c7','staging':str(NEW),'target_pre_sha256':pre,'target_post_sha256':post,'target_count':6,'source_digest':source_digest,'plan_digest':plan_digest,'zip_sha256':sha(NEWZIP),'redaction_manifest_sha256':sha(redpath),'exclusion_manifest_sha256':sha(expath),'private_raw_excluded':True,'white_label':True,'installer_syntax':True,'checksums':True,'rollback':'restore exact six preimages','no_seventh':True};pp=ROOT/'CURRENT-SIX-PUBLIC-FINAL-PROPOSAL.json';exclusive(pp,canon(proposal));print(json.dumps({'ok':True,'new_zip_sha256':sha(NEWZIP),'redaction_manifest_sha256':sha(redpath),'exclusion_manifest_sha256':sha(expath),'proposal_sha256':sha(pp),'plan_digest':plan_digest,'source_digest':source_digest,'member_count_before':len(old_order),'member_count_after':len(new_order),'excluded_count':7},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
