"""Independent Root transaction executor, not a Primary self-promotion entry."""
import argparse,hashlib,json,os,stat,tempfile
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/terminal-source-epoch-v4'
PLAN=O/'SOURCE5-EXACT-CAS-PLAN.json'
PLAN_SHA='a400d7a210b429ad41cb15338a8779088cba45e08bb814bcc61997bfaf58b964'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(row):
 t=Path(row['target']);c=Path(row['candidate'])
 assert t.is_relative_to(P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts') and t.is_file() and not t.is_symlink()
 assert t.resolve()==t and sha(t)==row['pre_sha256'] and stat.S_IMODE(t.stat().st_mode)==row['mode']
 assert c.resolve()==c and not c.is_symlink() and sha(c)==row['post_sha256']
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
 assert a.authorization.parent==P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/root-observations'
 assert a.authorization.is_file() and not a.authorization.is_symlink() and sha(a.authorization)==a.authorization_sha256
 auth=json.loads(a.authorization.read_bytes());plan=json.loads(PLAN.read_bytes());assert sha(PLAN)==PLAN_SHA
 assert auth['schema']=='paishu/root-terminal-source5-cas-authorization-v1' and auth['decision']=='approved' and auth['actor']=='independent-root-rule-governor'
 assert auth['plan_sha256']==PLAN_SHA and auth['caller_sha256']==sha(Path(__file__)) and auth['rows']==plan['rows']
 assert auth['queue_observation_sha256']==sha(Q)==plan['real_queue_observation_sha256']
 assert len(plan['rows'])==5
 for row in plan['rows']:check(row)
 if not a.apply:print(json.dumps({'preflight':'passed','source_writes':0}));return
 written=[]
 try:
  # Publish the entry last: no mixed parts can execute through its old pins.
  for row in plan['rows'][1:]+plan['rows'][:1]:
   check(row);t=Path(row['target']);data=Path(row['candidate']).read_bytes();fd,name=tempfile.mkstemp(prefix='.root-source5-',dir=t.parent)
   try:
    with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),row['mode'])
    check(row);os.replace(name,t)
   finally:
    if os.path.exists(name):os.unlink(name)
   assert sha(t)==row['post_sha256'];written.append({'path':str(t),'post_sha256':sha(t),'mode':stat.S_IMODE(t.stat().st_mode)})
  assert sha(Q)==plan['real_queue_observation_sha256']
 except Exception as e:
  print(json.dumps({'status':'failed','already_written':written,'exception':str(e)}));raise
 receipt={'status':'passed','actor':'independent-root-rule-governor','authorization_sha256':sha(a.authorization),'plan_sha256':PLAN_SHA,'actual5':written,'queue_unchanged':True,'Live_Current_HostMemory_writes':False}
 target=a.authorization.parent/'ROOT-TERMINAL-SOURCE5-ACTUAL-CAS-RECEIPT.json';assert not target.exists();target.write_text(json.dumps(receipt,indent=2)+'\n');target.chmod(0o600);print(json.dumps(receipt))
if __name__=='__main__':main()
