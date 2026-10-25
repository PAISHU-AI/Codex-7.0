#!/usr/bin/env python3
import hashlib,json,os,tempfile
from pathlib import Path
S=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733')
P=json.loads((S/'TREE-HANDLER-RULE-GOVERNOR-PORTABLE-PROMOTION-PROPOSAL.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else 'missing'
for x in P['exact_targets']:
 src=Path(x['candidate_path']); dst=Path(x['path'])
 if src.is_symlink() or dst.is_symlink() or sha(src)!=x['post_sha256'] or sha(dst)!=x['pre_sha256']: raise SystemExit('preflight drift')
existing=[x for x in P['exact_targets'] if x['pre_sha256']!='missing']; missing=[x for x in P['exact_targets'] if x['pre_sha256']=='missing']
for x in missing:
 src=Path(x['candidate_path']); dst=Path(x['path']); fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try: os.write(fd,src.read_bytes()); os.fchmod(fd,0o644); os.fsync(fd)
 finally: os.close(fd)
 pfd=os.open(dst.parent,os.O_RDONLY); os.fsync(pfd); os.close(pfd)
for x in existing:
 src=Path(x['candidate_path']); dst=Path(x['path']); fd,tmp=tempfile.mkstemp(prefix='.'+dst.name+'.',dir=dst.parent)
 try:
  os.write(fd,src.read_bytes()); os.fchmod(fd,0o644); os.fsync(fd); os.close(fd); fd=-1; os.replace(tmp,dst); pfd=os.open(dst.parent,os.O_RDONLY); os.fsync(pfd); os.close(pfd)
 finally:
  if fd>=0: os.close(fd)
  if os.path.exists(tmp): os.unlink(tmp)
rows=[]
for x in P['exact_targets']:
 dst=Path(x['path']); post=sha(dst)
 if post!=x['post_sha256']: raise SystemExit('posthash mismatch')
 rows.append({'path':str(dst),'pre_sha256':x['pre_sha256'],'post_sha256':post})
receipt={'schema_version':'paishu-ceo-agent/tree-handler-portable-promotion-receipt-v1','proposal_sha256':'74ceb6abba871866e41627a6951a797501ba85d6baadf40c1465012a94ab9585','target_set_digest':P['target_set_digest'],'plan_digest':P['plan_digest'],'changed':rows,'task_queue_changed':False,'runtime_version_changed':False,'global_queue_changed':False,'live_changed':False,'current_changed':False}
(S/'TREE-HANDLER-PORTABLE-PROMOTION-RECEIPT.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'ok':True,'changed':len(rows)}))
