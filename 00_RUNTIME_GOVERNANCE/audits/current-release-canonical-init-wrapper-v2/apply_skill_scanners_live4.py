#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,os,stat,tempfile
from pathlib import Path
P=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills");L=Path("/Users/hinchamtsang/.codex/skills");ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2");N=["ad-copywriter","master-voice-writer","sdse-strategic-diagnosis","skill-forge"];PRE="2f30cd9d6c8f5b1671e98a99191d42ba85306414b03ba84ca027504aa8526f19";POST="17496beb6b963a8abeebedd8d61b1f09fcc73ff45097e46ef08bfa5e21fd9254"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def atom(p,b,m):
 fd,x=tempfile.mkstemp(prefix=f'.{p.name}.',dir=p.parent)
 try:
  os.fchmod(fd,m)
  with os.fdopen(fd,'wb') as h:h.write(b);h.flush();os.fsync(h.fileno())
  os.replace(x,p)
 finally:
  try:os.unlink(x)
  except:pass
def main():
 a=argparse.ArgumentParser();a.add_argument('--authorization',type=Path,required=True);a.add_argument('--receipt',type=Path,required=True);a.add_argument('--apply',action='store_true');x=a.parse_args();auth=json.loads(x.authorization.read_text())
 if not x.apply or x.authorization.is_symlink() or stat.S_IMODE(x.authorization.stat().st_mode)!=0o600 or auth.get('decision')!='approved' or auth.get('entry_sha256')!=sha(Path(__file__).resolve()):raise RuntimeError('auth drift')
 rows=[]
 for n in N:
  s=P/n/'scripts/audit_next_read.py';t=L/n/'scripts/audit_next_read.py'
  if sha(s)!=POST or sha(t)!=PRE or s.is_symlink() or t.is_symlink() or stat.S_IMODE(s.stat().st_mode)!=0o644 or stat.S_IMODE(t.stat().st_mode)!=0o644:raise RuntimeError('target drift')
  rows.append((s,t,t.read_bytes()))
 changed=[]
 try:
  for s,t,b in rows:atom(t,s.read_bytes(),0o644);changed.append((t,b))
  if any(sha(t)!=POST for _,t,_ in rows):raise RuntimeError('posthash drift')
 except BaseException:
  for t,b in reversed(changed):atom(t,b,0o644)
  raise
 r={'schema_version':'paishu-rule-governor/skill-scanners-live4-receipt-v1','status':'APPLIED','target_count':4,'pre_sha256':PRE,'post_sha256':POST,'entry_sha256':sha(Path(__file__).resolve()),'rollback_used':False};fd=os.open(x.receipt,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600);os.write(fd,(json.dumps(r,sort_keys=True)+'\n').encode());os.close(fd);print(json.dumps(r,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
