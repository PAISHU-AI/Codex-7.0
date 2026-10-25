#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,stat,tempfile
from pathlib import Path

ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
AUTH=ROOT/"00_RUNTIME_GOVERNANCE/evolution/promotion-cleaner-release-candidates-20260821/A2-AUTHORIZATION.json"
ROWS=[
 ("00_RUNTIME_GOVERNANCE/evolution/paishu-cleaner-agent/p0-inode-unlink-v1-20260821/staging/paishu-cleaner-agent/scripts/cleanup_engine.py","portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py","c55af9f8f3a0b321bb1e9f14f28dfbc3e9c84b377a2054dcc36a0c0e1c36f2b5","b38b85f0d6e1f52d4ef7c15981c6cfcc2ac728b3b88291a9ed6ecf96d49c20bd"),
 ("00_RUNTIME_GOVERNANCE/evolution/paishu-cleaner-agent/p0-inode-unlink-v1-20260821/staging/paishu-cleaner-agent/contracts/cleanup-safety-contract.md","portable-runtime/.codex/agents/paishu-cleaner-agent/contracts/cleanup-safety-contract.md","5f016bb03e0d66d5ce44371651453c184f7ef7efbc6108389e0c11e13c5e2c7b","34c33fa007f3f41be9b119fd1ed09b69c53413504508bb4906694bbfb70830c2"),
 ("00_RUNTIME_GOVERNANCE/evolution/paishu-cleaner-agent/p0-inode-unlink-v1-20260821/integration-staging/paishu-cleaner-agent/tests/test_cleanup_engine.py","portable-runtime/.codex/agents/paishu-cleaner-agent/tests/test_cleanup_engine.py","db6627ff776eaa441b733cf7323b7ee3bd061299ee81fc51f110803e397ddf55","588cb78ac03ab1432c7219ed77a32118906a9dc7a0a8f2f60e4765eeb5929271"),
 ("00_RUNTIME_GOVERNANCE/evolution/project-release/release-cleaner-report-gate-v1-20260821/staging/scripts/final_release_check.sh","scripts/final_release_check.sh","f6ba8e87693735918d735c7b51bd8cd693e3775e701740be2b54dfad13ebe9fc","e8886bac77a89c4db91d40de64d8e846dc4a72c3b1037ff10280dcf141084b79"),
 ("00_RUNTIME_GOVERNANCE/evolution/project-release/release-cleaner-report-gate-v1-20260821/staging/scripts/clean_after_delivery.py","scripts/clean_after_delivery.py","4428de2befab00120774258e4dfdd023dcf362e71e9f9aa22dc2bbb5a05cbef4","905405ebcbed2928accd0bc31ca0fe56fb9fa91cb12ab1da4eb1d5995b8e1915"),
 ("00_RUNTIME_GOVERNANCE/evolution/project-release/release-cleaner-report-gate-v1-20260821/integration-staging/tests/test_post_delivery_closeout_contract.py","tests/test_post_delivery_closeout_contract.py","cbd94b74c649044caae250398512f7478191161b085f6a362d1f72236af2f5d0","089ba26eb0264242dc6b268861f20976fb6c09b573f6ea5070a1fc769f7b7cdd"),
 ("00_RUNTIME_GOVERNANCE/evolution/project-release/release-cleaner-report-gate-v1-20260821/integration-staging/tests/test_current_only_asset_policy.py","tests/test_current_only_asset_policy.py","caea7584e58061a3d370de786a564fe46c54f816461583672edb96c4b9ec81b9","caea7584e58061a3d370de786a564fe46c54f816461583672edb96c4b9ec81b9"),
 ("00_RUNTIME_GOVERNANCE/evolution/project-release/release-cleaner-report-gate-v1-20260821/integration-staging/tests/test_active_consumer_docs_contract.py","tests/test_active_consumer_docs_contract.py","21f378af43b6467e426ce9d6be276bd52cf9fb86059ee8497f542d752beccd13","21f378af43b6467e426ce9d6be276bd52cf9fb86059ee8497f542d752beccd13")]
def sha(b):return hashlib.sha256(b).hexdigest()
def atomic(p,b,m):
 fd,n=tempfile.mkstemp(prefix=".paishu-promote-",dir=p.parent);t=Path(n)
 try:
  os.fchmod(fd,m)
  with os.fdopen(fd,"wb") as h:h.write(b);h.flush();os.fsync(h.fileno())
  os.replace(t,p)
 finally:
  if t.exists():t.unlink()
def main():
 auth=json.loads(AUTH.read_text(encoding="utf-8"))
 if AUTH.is_symlink() or stat.S_IMODE(AUTH.stat().st_mode)!=0o600 or auth!={"schema_version":"paishu/cleaner-release-candidate-promotion-authorization-v1","approved":True,"action_class":"A2","candidates":["p0-inode-unlink-v1-20260821","release-cleaner-report-gate-v1-20260821"],"cleanup":False,"current":False,"live":False}:raise SystemExit("authorization drift")
 checked=[]
 for src_rel,dst_rel,pre,post in ROWS:
  s=ROOT/src_rel;d=ROOT/dst_rel
  if s.is_symlink() or d.is_symlink() or not s.is_file() or not d.is_file():raise SystemExit("unsafe target")
  sb=s.read_bytes();db=d.read_bytes()
  if sha(sb)!=post or sha(db)!=pre:raise SystemExit("binding drift")
  checked.append((d,sb,db,stat.S_IMODE(s.stat().st_mode),stat.S_IMODE(d.stat().st_mode),dst_rel,post))
 done=[]
 try:
  for row in checked:
   d,sb,db,sm,dm,rel,post=row;atomic(d,sb,sm)
   if sha(d.read_bytes())!=post:raise RuntimeError("post drift")
   done.append(row)
 except BaseException:
  for d,sb,db,sm,dm,rel,post in reversed(done):atomic(d,db,dm)
  raise
 receipt={"schema_version":"paishu/cleaner-release-candidate-promotion-receipt-v1","target_count":8,"mutation_performed":True,"cleanup_performed":False,"current_mutated":False,"posts":[{"path":r[5],"sha256":r[6]} for r in checked]};out=ROOT/'00_RUNTIME_GOVERNANCE/evolution/promotion-cleaner-release-candidates-20260821/RECEIPT.json';data=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode();fd=os.open(out,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,"wb") as h:h.write(data);h.flush();os.fsync(h.fileno())
 print(json.dumps({"ok":True,"target_count":8,"receipt":str(out)}));return 0
if __name__=="__main__":raise SystemExit(main())
