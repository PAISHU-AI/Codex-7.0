"""Review-only default. External stage-only preparation requires exact Root review, never claims or publishes Current."""
import argparse,hashlib,json,os,runpy,subprocess,sys,time
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
B=P/'00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/rights-bulk-resume-04'
DRIVER=B/'NATIVE-TRUSTED-V8.py'
DRIVER_SHA='75473018104435560b7947c4b91dd35035616dfef8ba3660c9030dc80590d8d9'
ROOT='00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/root-observations/ROOT-RESUME-04-CURRENT-SOURCE-V8-ENVELOPE.json'
ROOT_SHA='138f646acc556dcbf37897a275691120d96cdf1127e893db7154686ec5415f9b'
PRE=B/'CURRENT-EXPECTED-PRESTATE-172.json'
BUILDER_SHA='b8adf56c579fea2c79fee871418dfd2634a152b7ddc625ef5af63779efa20417'
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def prepare(a):
 assert sha(P/'scripts/build_current_package.py')==BUILDER_SHA, 'builder Source drift'
 assert DRIVER.is_file() and not DRIVER.is_symlink() and sha(DRIVER)==DRIVER_SHA
 n=runpy.run_path(str(DRIVER));e=n['engine'];q=n['queue']();t='VERIFY-BUILD-CURRENT-PACKAGE'
 assert q['run_id']=='run-20261002-sol-source-attribution-successor' and q['revision']==a.expected_revision
 assert os.environ['PAISHU_CURRENT_PROFILE_ENVELOPE']==ROOT and os.environ['PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256']==ROOT_SHA
 ap=Path(a.approval).absolute();assert ap.parent==B.parent/'root-observations' and ap.is_file() and not ap.is_symlink() and sha(ap)==a.approval_sha256
 auth=json.loads(ap.read_text())
 if q['tasks'][t]['status']=='WAITING_APPROVAL':e.validate_approval(auth,q,t,queue_path=n['QUEUE'])
 else:
  assert q['tasks'][t]['approval']==auth
  e.validate_remediation_approval_engine_binding(auth,q)
 assert auth['binding_revision']==172 and auth['decision']=='approved' and len(auth['target_realpaths'])==6
 assert PRE.is_file() and not PRE.is_symlink() and json.loads(PRE.read_text())==auth['current_pre_hashes']
 for path,value in auth['current_pre_hashes'].items():
  p=Path(path);assert p.is_file() and not p.is_symlink() and sha(p)==value
 settlement=q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']
 e.validate_fresh_memory_settlement(settlement,'SUCCEEDED');e.validate_current_profile_live_binding(q,settlement);e.validate_v8_current_prestate(q,settlement,auth['current_pre_hashes'])
 argv=[sys.executable,'-B',str(P/'scripts/build_current_package.py'),'--expected-prestate',str(PRE),*e.selected_build_arguments(settlement)]
 if a.execute_after_platform_permission:
  assert q['tasks'][t]['status']=='READY' and q['tasks'][t]['approval']==auth
 else:assert q['tasks'][t]['status'] in ('WAITING_APPROVAL','READY')
 return n,q,argv
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--expected-revision',type=int,required=True);ap.add_argument('--approval',required=True);ap.add_argument('--approval-sha256',required=True);ap.add_argument('--expected-caller-sha256');ap.add_argument('--execute-after-platform-permission',action='store_true');ap.add_argument('--stage-only',action='store_true');a=ap.parse_args();assert not a.execute_after_platform_permission, 'stage caller cannot publish';n,q,argv=prepare(a)
 stage=Path('/private/tmp/paishu-current-source-attribution-review-20261002');argv += ['--stage-only-output',str(stage)]
 if a.stage_only:
  assert not a.execute_after_platform_permission
  assert a.expected_caller_sha256 and sha(Path(__file__))==a.expected_caller_sha256
  dest=Path('/private/tmp/paishu-current-source-attribution-review-20261002');assert not dest.exists() and not dest.is_symlink() and dest.parent.is_dir()
  started=time.monotonic();r=subprocess.run(argv,cwd=P,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False)
  (B/'CURRENT-STAGE-ACTUAL.stdout.txt').write_bytes(r.stdout);(B/'CURRENT-STAGE-ACTUAL.stderr.txt').write_bytes(r.stderr)
  receipt={'argv':argv,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-started,'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'Root_envelope_sha256':ROOT_SHA,'stage_path':str(dest),'native_claimed':False,'Current_published':False}
  (B/'CURRENT-STAGE-ACTUAL-RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt));sys.exit(r.returncode)
 if not a.execute_after_platform_permission:print(json.dumps({'review_only':True,'revision':q['revision'],'argv':argv,'prestate_sha256':sha(PRE),'Queue_claimed':False,'Current_writes':False}));sys.exit(0)
 assert a.expected_caller_sha256 and sha(Path(__file__))==a.expected_caller_sha256
 e=n['engine'];q=e.claim_task(n['QUEUE'],'VERIFY-BUILD-CURRENT-PACKAGE','sol-primary',600,q['revision']);started=time.monotonic();r=subprocess.run(argv,cwd=P,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False)
 (B/'CURRENT-BUILDER-ACTUAL.stdout.txt').write_bytes(r.stdout);(B/'CURRENT-BUILDER-ACTUAL.stderr.txt').write_bytes(r.stderr)
 receipt={'queue_claim_revision':q['revision'],'argv':argv,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-started,'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'caller_sha256':sha(Path(__file__)),'Root_approval_path':a.approval,'Root_approval_sha256':a.approval_sha256,'Root_envelope_sha256':ROOT_SHA}
 (B/'CURRENT-BUILDER-ACTUAL-RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt));sys.exit(r.returncode)
