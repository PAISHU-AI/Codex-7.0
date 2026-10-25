#!/usr/bin/env python3
import hashlib,json,os,tempfile
from pathlib import Path
S=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733')
P=json.loads((S/'TREE-HANDLER-LIVE-AGENT-SYNC-A2-PROPOSAL.json').read_text()); h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else 'missing'
rows=P['exact_targets']; existing=[x for x in rows if x['target_pre_sha256']!='missing']; missing=[x for x in rows if x['target_pre_sha256']=='missing']; preimages={}
for x in rows:
 src=Path(x['source_path']); dst=Path(x['target_path'])
 if src.is_symlink() or dst.is_symlink() or not dst.parent.is_dir() or dst.parent.is_symlink() or h(src)!=x['source_sha256'] or h(dst)!=x['target_pre_sha256']: raise SystemExit('preflight drift')
for x in existing: preimages[x['target_path']]=(Path(x['target_path']).read_bytes(),x['target_pre_mode'])
created=[]
def replace(dst,data,mode=0o644):
 fd,tmp=tempfile.mkstemp(prefix='.'+dst.name+'.',dir=dst.parent)
 try:
  os.write(fd,data);os.fchmod(fd,mode);os.fsync(fd);os.close(fd);fd=-1;os.replace(tmp,dst);dfd=os.open(dst.parent,os.O_RDONLY);os.fsync(dfd);os.close(dfd)
 finally:
  if fd>=0:os.close(fd)
  if os.path.exists(tmp):os.unlink(tmp)
try:
 for x in missing:
  src=Path(x['source_path']);dst=Path(x['target_path']);fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,x['source_mode'])
  try:os.write(fd,src.read_bytes());os.fchmod(fd,x['source_mode']);os.fsync(fd)
  finally:os.close(fd)
  created.append(dst);dfd=os.open(dst.parent,os.O_RDONLY);os.fsync(dfd);os.close(dfd)
 for x in existing:replace(Path(x['target_path']),Path(x['source_path']).read_bytes(),x['source_mode'])
 for x in rows:
  if h(Path(x['target_path']))!=x['source_sha256']:raise RuntimeError('posthash mismatch')
except Exception:
 for path,(data,mode) in preimages.items():replace(Path(path),data,mode)
 for path in reversed(created):
  if path.exists() and not path.is_symlink():path.unlink()
 raise
receipt={'schema_version':'paishu-ceo-agent/tree-handler-live-agent-sync-receipt-v1','proposal_sha256':'990654a3fe5c5695d46df9e5a49e1de8a3a2dfb4a234bd6e418962ea8b348bf2','target_set_digest':P['target_set_digest'],'plan_digest':P['plan_digest'],'targets':[{'path':x['target_path'],'pre_sha256':x['target_pre_sha256'],'post_sha256':h(Path(x['target_path']))} for x in rows],'rollback_used':False,'other_live_changed':False,'current_changed':False,'global_queue_changed':False}
(S/'TREE-HANDLER-LIVE-AGENT-SYNC-RECEIPT.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'ok':True,'target_count':len(rows)}))
