#!/usr/bin/env python3
import hashlib,json,os,re,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');S=ROOT/'00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733';T=ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_progressive_routing.py';C=S/'progressive-validator-root-fix-staging/tests/test_progressive_routing.py';P=S/'PROGRESSIVE-VALIDATOR-TEST-ONLY-CORRECTION-A2-PROPOSAL.json'
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert h(P)=='18df6d0e8ecbb76e044f066a10535796a5dc29d6fff3157cf856bbc05656f37f' and h(T)=='7f7be2ae85167ae5f31151a626a2a7ad648fea12333acd85defe8312f5c19ed5' and h(C)=='868fe73ad9c33dbe22edb1a2a259dba669c0b75568f742332d222a13d789e451'
pre=T.read_bytes()
def replace(data):
 fd,tmp=tempfile.mkstemp(prefix='.'+T.name+'.',dir=T.parent);os.write(fd,data);os.fchmod(fd,0o644);os.fsync(fd);os.close(fd);os.replace(tmp,T);dfd=os.open(T.parent,os.O_RDONLY);os.fsync(dfd);os.close(dfd)
try:
 replace(C.read_bytes());assert h(T)=='868fe73ad9c33dbe22edb1a2a259dba669c0b75568f742332d222a13d789e451'
 focused=subprocess.run([sys.executable,'-B','-m','unittest','-v','test_progressive_routing.py'],cwd=T.parent,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
 if focused.returncode:raise RuntimeError('focused tests failed')
 compile(T.read_text(),str(T),'exec')
 secret=re.compile(r'(?i)(api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)\s*[:=]\s*[A-Za-z0-9_./+\-=]{16,}|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|\bsk-[A-Za-z0-9_-]{20,}|\bgh[opusr]_[A-Za-z0-9]{20,}')
 if secret.search(T.read_text()):raise RuntimeError('secret scan')
 full=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/validate_paishu_ceo_agent.py'),'--portable-only'],cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300)
 if full.returncode:raise RuntimeError('full validator failed')
 summary=json.loads(full.stdout)
 receipt={'schema_version':'paishu-ceo-agent/progressive-test-only-portable-receipt-v1','proposal_sha256':h(P),'apply_target_digest':'bb3d20d2d31bb07b92c141a5cd02e636b26831571683e9df2f4987517d30e82f','plan_digest':'3752ff45f9859f0d1cb9e37be28f870ee76a4a0f852e4fc424667322a38847f2','pre_sha256':'7f7be2ae85167ae5f31151a626a2a7ad648fea12333acd85defe8312f5c19ed5','post_sha256':h(T),'focused_tests':'13/13','syntax':'pass','secret_hits':0,'full_validator':{'ok':summary['ok'],'unit_test_count':summary['unit_test_count'],'eval_pass':summary['executed_eval_pass_count'],'governance_master_pass':summary['governance_master_eval_pass_count'],'errors':summary['errors']},'rollback_used':False,'live_changed':False,'queue_changed':False}
 (S/'PROGRESSIVE-VALIDATOR-TEST-ONLY-PORTABLE-RECEIPT.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'ok':True,'post_sha256':h(T),'unit_tests':summary['unit_test_count']}))
except Exception:
 replace(pre)
 raise
