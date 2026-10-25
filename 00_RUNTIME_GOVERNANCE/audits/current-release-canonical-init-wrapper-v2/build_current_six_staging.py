#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os,re,shutil,stat,sys,tempfile,zipfile
from pathlib import Path
PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");ROOT=PROJECT/"00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2";OUTPUT=ROOT/"current-six-staging";BUILDER=PROJECT/"scripts/build_current_package.py";CURRENT=PROJECT/"输出/资产包工作区/Current";NAMES=["PAISHU-Codex-Current.zip","PAISHU-Codex-Current.SHA256.txt","PAISHU-Codex-Current.install.sh","PAISHU-Codex-Current.install.sh.SHA256.txt","PAISHU-Codex-Current.system-prompt-runtime.txt","PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt"]
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json";EXPECTED_QUEUE="f590d84e2559051cb1a4c1a29d247b2b8f858b1c33b62496f011e91d01fd31c7"
def sha(p):
 d=hashlib.sha256()
 with Path(p).open('rb') as h:
  for b in iter(lambda:h.read(1024*1024),b''):d.update(b)
 return d.hexdigest()
def module():
 scripts=BUILDER.parent.resolve(strict=True)
 if scripts!=PROJECT/"scripts" or scripts.is_symlink() or not BUILDER.is_file() or BUILDER.is_symlink():raise RuntimeError('canonical scripts identity drift')
 before=list(sys.path);sys.path.insert(0,str(scripts))
 try:
  spec=importlib.util.spec_from_file_location('isolated_current_builder',BUILDER);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
 finally:sys.path[:]=before
def main():
 if sha(QUEUE)!=EXPECTED_QUEUE or json.loads(QUEUE.read_text())["revision"]!=135:raise RuntimeError('Queue drift')
 if OUTPUT.is_symlink() or not OUTPUT.is_dir() or stat.S_IMODE(OUTPUT.stat().st_mode)!=0o700 or any(OUTPUT.iterdir()):raise RuntimeError('existing staging is not exact empty mode0700')
 pre={str(CURRENT/n):sha(CURRENT/n) for n in NAMES}
 m=module()
 with tempfile.TemporaryDirectory(prefix='current-six-build-',dir=ROOT) as tmp:
  stage=Path(tmp);payload=stage/m.PACKAGE_NAME;payload.mkdir()
  for rel in m.INCLUDED_PATHS:
   src=PROJECT/rel
   if not src.exists():raise RuntimeError(f'missing source {rel}')
   m.copy_item(src,payload/rel)
  managed=payload/'portable-runtime/.codex/skills/.system'
  if managed.exists():shutil.rmtree(managed)
  m.write_condensed_runtime_memory(payload);m.write_packaged_system_prompts(payload);m.scrub_package_brand_tree(payload)
  archive=OUTPUT/f'{m.PACKAGE_NAME}.zip';m.write_archive(payload,archive)
  (OUTPUT/f'{m.PACKAGE_NAME}.SHA256.txt').write_text(f'{sha(archive)}  {archive.name}\n',encoding='utf-8')
  m.write_external_installer(OUTPUT);m.write_external_runtime_prompt(OUTPUT)
 actual=sorted(p.name for p in OUTPUT.iterdir() if p.is_file())
 if actual!=sorted(NAMES):raise RuntimeError('exact six staging drift')
 post={str(CURRENT/n):sha(OUTPUT/n) for n in NAMES}
 if (OUTPUT/NAMES[1]).read_text().split()[0]!=post[str(CURRENT/NAMES[0])]:raise RuntimeError('zip sidecar drift')
 if (OUTPUT/NAMES[3]).read_text().split()[0]!=post[str(CURRENT/NAMES[2])]:raise RuntimeError('installer sidecar drift')
 if (OUTPUT/NAMES[5]).read_text().split()[0]!=post[str(CURRENT/NAMES[4])]:raise RuntimeError('prompt sidecar drift')
 retired=('SHENLAN','shenlan','深澜');secret=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?i:(?:api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*[^\s<]{8,})')
 private_raw=False
 with zipfile.ZipFile(OUTPUT/NAMES[0]) as z:
  for info in z.infolist():
   if 'raw_variant_preservation' in info.filename or 'raw_memories.md' in info.filename:private_raw=True
   if any(t in info.filename for t in retired):raise RuntimeError('retired brand in member')
   if info.is_dir():continue
   data=z.read(info.filename)
   if b'\0' in data:continue
   try:text=data.decode('utf-8')
   except UnicodeDecodeError:continue
   if any(t in text for t in retired):raise RuntimeError('retired brand in content')
   if secret.search(text):raise RuntimeError('secret pattern in package')
 if private_raw:raise RuntimeError('private raw entered public Current')
 source_digest=hashlib.sha256((json.dumps({"memory":"55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09","runtime":"f18cffb592430ed6452a6868fd9ea38efa949fd3635fb710d28d250d9452243f"},sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()
 plan_seed={'targets':sorted(pre),'pre':pre,'post':post,'source_digest':source_digest,'exact_count':6};plan_digest=hashlib.sha256((json.dumps(plan_seed,sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()
 proposal={'schema_version':'paishu-rule-governor/current-six-build-proposal-v1','status':'ready_for_exact_current_replace','queue_revision':135,'queue_sha256':'f590d84e2559051cb1a4c1a29d247b2b8f858b1c33b62496f011e91d01fd31c7','staging':str(OUTPUT),'target_pre_sha256':pre,'target_post_sha256':post,'target_count':6,'source_digest':source_digest,'plan_digest':plan_digest,'zip_sha256':post[str(CURRENT/NAMES[0])],'white_label':True,'secret_scan':True,'private_raw_excluded':True,'rollback':'restore six exact preimages','no_seventh':True}
 pp=ROOT/'CURRENT-SIX-BUILD-PROPOSAL.json';pp.write_text(json.dumps(proposal,sort_keys=True,separators=(',',':'))+'\n');os.chmod(pp,0o600)
 print(json.dumps({'ok':True,'proposal':str(pp),'proposal_sha256':sha(pp),'plan_digest':plan_digest,'source_digest':source_digest,'zip_sha256':proposal['zip_sha256'],'pre':pre,'post':post},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
