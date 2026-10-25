"""Actual read-only restored-runtime preflight; owned temp HOME inside original source guard."""
import runpy,json,os,subprocess,time,hashlib
from pathlib import Path
n=runpy.run_path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/rights-bulk-resume-04/NATIVE-TRUSTED-V8.py');e=n['engine'];q=n['queue']();b=n['REPORT']
settlement=q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement'];e.validate_fresh_memory_settlement(settlement,'SUCCEEDED');e.validate_current_profile_live_binding(q,settlement)
assert q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']=='SUCCEEDED'
env=dict(os.environ);removed=['PAISHU_CURRENT_PROFILE_PROJECT','PAISHU_CURRENT_PROFILE_QUEUE_ID','PAISHU_CURRENT_PROFILE_ENVELOPE','PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256','CODEX_HOME','PAISHU_CURRENT_PROFILE_QUEUE','PAISHU_R16_GUARD_ACTIVE']
for key in removed:env.pop(key,None)
env.update(PAISHU_PACKAGE_SOURCE_SHA256=settlement['profile_binding']['source_manifest_sha256'],PAISHU_RIGHTS_SELECTION=str(b/'final-source-selection/FINAL-SOURCE-SELECTION-POLICY.json'),PAISHU_RIGHTS_SELECTION_SHA256='d3d417ab3eec87dac2358c9e2dfead0b978b291532a31dd59a5132742aad09c1',PAISHU_RIGHTS_SELECTION_SCOPE='current-internal-only')
argv=['bash',str(n['PROJECT']/'scripts/verify_restored_runtime.sh')];started=time.monotonic();r=subprocess.run(argv,cwd=n['PROJECT'],env=env,stdin=subprocess.DEVNULL,capture_output=True,timeout=600,check=False)
for stream in ['stdout','stderr']:(b/('RESTORE-CURRENT-PREFLIGHT.'+stream+'.txt')).write_bytes(getattr(r,stream))
report={'argv':argv,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-started,'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'source_manifest_sha256':env['PAISHU_PACKAGE_SOURCE_SHA256'],'policy_sha256':env['PAISHU_RIGHTS_SELECTION_SHA256'],'removed_fields':removed,'Root_authority_source':'actual new138f646a/d3d417 native successful settlement and Root Source/actualZIP acceptance; rawSourceSHA separate from ZIP projection','R16_outer_stub':False,'Host_memory_write_authorized':False,'native_restore_claimed':False,'source_writes':False}
(b/'RESTORE-CURRENT-PREFLIGHT-RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));raise SystemExit(r.returncode)
