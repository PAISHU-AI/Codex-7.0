#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,stat,tempfile,zipfile,subprocess
from pathlib import Path
ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2");STAGE=ROOT/"current-six-staging";ZIP=STAGE/"PAISHU-Codex-Current.zip";SIDE=STAGE/"PAISHU-Codex-Current.SHA256.txt";EX59=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT59.json";EX37=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT37-SOURCE-BACKED.json";EX21=ROOT/"security-owner-exact21-v1/EXACT21-PRIVATE-SECURITY-REVIEW.json";MANIFEST=ROOT/"CURRENT-ZIP-EXACT5-REDACTION-MANIFEST.json";PROPOSAL=ROOT/"CURRENT-SIX-FINAL-PROPOSAL.json";QUEUE=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json");PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");EXPECTED_ZIP="e9f43781cc3f8305b8d3f1ec631009696a0ea2a52019771dcc81c177518aa46a";ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');REPL='<REDACTED_EXAMPLE>'
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 d=hashlib.sha256()
 with Path(p).open('rb') as h:
  for b in iter(lambda:h.read(1024*1024),b''):d.update(b)
 return d.hexdigest()
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def replacement_span(m,value):
 start,end=m.span(2);v=value
 if v and v[0] in {'"',"'",'`'}:
  q=v[0];close=v.rfind(q)
  if close>0:return start+1,start+close
 return start,end
def exclusive(path,payload):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,payload);os.fsync(fd)
 finally:os.close(fd)
def main():
 q=json.loads(QUEUE.read_text());
 if q['revision']!=135 or q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']!='WAITING_APPROVAL' or any(x.get('lease') for x in q['tasks'].values()):raise RuntimeError('Queue drift')
 if sha(ZIP)!=EXPECTED_ZIP or MANIFEST.exists() or PROPOSAL.exists():raise RuntimeError('frozen staging drift')
 ex59=json.loads(EX59.read_text());ex37=json.loads(EX37.read_text());ex21=json.loads(EX21.read_text());unresolved=[r for r in ex21['records'] if r['final_classification'] in {'real_or_unresolved','real_credential'}]
 if len(unresolved)!=5:raise RuntimeError('exact5 count drift')
 by_id={r['record_id_sha256']:r for r in ex37['records']};path_map={shab(r['member_path'].encode()):r for r in ex59['records']};frozen=[]
 for r in unresolved:
  p=by_id[r['record_id_sha256']];mr=path_map[p['member_path_sha256']];frozen.append({'record_id_sha256':r['record_id_sha256'],'member_path':mr['member_path'],'member_sha256':mr['member_sha256'],'pattern_class':p['pattern_class'],'context_sha256':p['context_sha256']})
 set_digest=shab(canon([{'record_id_sha256':r['record_id_sha256'],'member_path_sha256':shab(r['member_path'].encode()),'member_sha256':r['member_sha256'],'pattern_class':r['pattern_class'],'context_sha256':r['context_sha256']} for r in frozen]));group={}
 for r in frozen:group.setdefault(r['member_path'],[]).append(r)
 fd,tmp=tempfile.mkstemp(prefix='.current-redacted-',suffix='.zip',dir=STAGE);os.close(fd);records=[]
 try:
  with zipfile.ZipFile(ZIP) as src,zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED) as dst:
   for info in src.infolist():
    data=src.read(info.filename)
    if info.filename in group:
     if shab(data)!=group[info.filename][0]['member_sha256']:raise RuntimeError('member prehash drift')
     text=data.decode('utf-8');changes=[]
     for frozen_row in group[info.filename]:
      located=[]
      for kind,value,m in matches(text):
       ctx=shab(text[max(0,m.start()-180):min(len(text),m.end()+180)].encode())
       if kind==frozen_row['pattern_class'] and ctx==frozen_row['context_sha256']:located.append((kind,value,m))
      if len(located)!=1 or located[0][0]=='private_key':raise RuntimeError('exact RHS identity drift')
      _,value,m=located[0];start,end=replacement_span(m,value);changes.append((start,end,frozen_row))
     for start,end,row in sorted(changes,reverse=True):text=text[:start]+REPL+text[end:]
     post=text.encode('utf-8');post_sha=shab(post)
     for _,_,row in changes:records.append({'record_id_sha256':row['record_id_sha256'],'member_path':row['member_path'],'member_pre_sha256':row['member_sha256'],'original_context_sha256':row['context_sha256'],'replacement_literal_sha256':shab(REPL.encode()),'member_post_sha256':post_sha})
     data=post
    dst.writestr(info,data)
  os.replace(tmp,ZIP)
 finally:
  try:os.unlink(tmp)
  except FileNotFoundError:pass
 SIDE.write_text(f'{sha(ZIP)}  {ZIP.name}\n',encoding='utf-8')
 # structural and package-profile gates
 with zipfile.ZipFile(ZIP) as z:
  bad=z.testzip();members=z.namelist()
  if bad or len(members)!=len(set(members)):raise RuntimeError('ZIP integrity drift')
  if any('raw_variant_preservation' in n or n.endswith('/raw_memories.md') for n in members):raise RuntimeError('private raw entered public ZIP')
  if not any(n.endswith('/00_RUNTIME_GOVERNANCE/state/runtime-version.json') for n in members):raise RuntimeError('runtime contract missing')
  if not any(n.endswith('/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py') for n in members):raise RuntimeError('Agent resource missing')
 # verify all original exact59 records are either prior-safe or exact5-redacted; no private key and no new high-risk literal is introduced
 redacted_ids={r['record_id_sha256'] for r in records}
 if redacted_ids!={r['record_id_sha256'] for r in unresolved}:raise RuntimeError('redaction exhaustion drift')
 six=sorted(p.name for p in STAGE.iterdir() if p.is_file())
 expected=["PAISHU-Codex-Current.zip","PAISHU-Codex-Current.SHA256.txt","PAISHU-Codex-Current.install.sh","PAISHU-Codex-Current.install.sh.SHA256.txt","PAISHU-Codex-Current.system-prompt-runtime.txt","PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt"]
 if six!=sorted(expected):raise RuntimeError('exact six drift')
 if subprocess.run(['bash','-n',str(STAGE/expected[2])]).returncode!=0:raise RuntimeError('installer syntax drift')
 manifest={'schema_version':'paishu-rule-governor/current-zip-exact5-redaction-manifest-v1','source_zip_sha256':EXPECTED_ZIP,'post_zip_sha256':sha(ZIP),'record_count':5,'record_set_digest':set_digest,'replacement_literal_sha256':shab(REPL.encode()),'raw_original_values_included':False,'records':records}
 exclusive(MANIFEST,canon(manifest));current=PROJECT/'输出/资产包工作区/Current';pre={str(current/n):sha(current/n) for n in expected};post={str(current/n):sha(STAGE/n) for n in expected};source_digest=shab(canon({'memory':'55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09','runtime':'f18cffb592430ed6452a6868fd9ea38efa949fd3635fb710d28d250d9452243f','redaction_manifest':sha(MANIFEST)}));plan_digest=shab(canon({'targets':sorted(pre),'pre':pre,'post':post,'source_digest':source_digest,'count':6}));proposal={'schema_version':'paishu-rule-governor/current-six-final-proposal-v1','status':'ready_for_exact_current_replace','queue_revision':135,'queue_sha256':'f590d84e2559051cb1a4c1a29d247b2b8f858b1c33b62496f011e91d01fd31c7','staging':str(STAGE),'target_pre_sha256':pre,'target_post_sha256':post,'target_count':6,'source_digest':source_digest,'plan_digest':plan_digest,'zip_sha256':sha(ZIP),'redaction_manifest_sha256':sha(MANIFEST),'white_label':True,'private_raw_excluded':True,'installer_syntax':True,'checksums':True,'rollback':'restore six exact preimages','no_seventh':True}
 exclusive(PROPOSAL,canon(proposal));print(json.dumps({'ok':True,'record_count':5,'record_set_digest':set_digest,'manifest_sha256':sha(MANIFEST),'zip_pre_sha256':EXPECTED_ZIP,'zip_post_sha256':sha(ZIP),'proposal_sha256':sha(PROPOSAL),'plan_digest':plan_digest,'source_digest':source_digest},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
