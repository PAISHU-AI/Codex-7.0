#!/usr/bin/env python3
import hashlib,json,os,tempfile
from pathlib import Path
S=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733');P=json.loads((S/'PROGRESSIVE-VALIDATOR-LIVE-TWO-FILE-SYNC-A2-PROPOSAL.json').read_text());h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pre={}
for x in P['exact_targets']:
 src=Path(x['source_path']);dst=Path(x['target_path']);assert h(src)==x['source_sha256'] and h(dst)==x['target_pre_sha256'] and not src.is_symlink() and not dst.is_symlink();pre[str(dst)]=dst.read_bytes()
def replace(dst,data):
 fd,tmp=tempfile.mkstemp(prefix='.'+dst.name+'.',dir=dst.parent);os.write(fd,data);os.fchmod(fd,0o644);os.fsync(fd);os.close(fd);os.replace(tmp,dst);dfd=os.open(dst.parent,os.O_RDONLY);os.fsync(dfd);os.close(dfd)
try:
 for x in P['exact_targets']:replace(Path(x['target_path']),Path(x['source_path']).read_bytes())
 for x in P['exact_targets']:
  if h(Path(x['target_path']))!=x['source_sha256']:raise RuntimeError('parity')
except Exception:
 for path,data in pre.items():replace(Path(path),data)
 raise
r={'schema_version':'paishu-ceo-agent/progressive-validator-live-two-file-receipt-v1','proposal_sha256':'056433f7b22d7d6cb7d2a73c2c49767b9aaf4a15626bf0f08a88ce194907a557','target_set_digest':P['target_set_digest'],'plan_digest':P['plan_digest'],'targets':[{'path':x['target_path'],'pre_sha256':x['target_pre_sha256'],'post_sha256':h(Path(x['target_path']))} for x in P['exact_targets']],'rollback_used':False,'other_live_changed':False}
(S/'PROGRESSIVE-VALIDATOR-LIVE-TWO-FILE-SYNC-RECEIPT.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'ok':True,'targets':2}))
