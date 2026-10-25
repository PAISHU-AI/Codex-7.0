"""Root-governed exact14 transaction; old native SUCCEEDED task not rerun."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');N=Path(__file__).resolve().parent;O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sys.dont_write_bytecode
ap=argparse.ArgumentParser();ap.add_argument('--transaction-authorization',type=Path,required=True);ap.add_argument('--transaction-sha256',required=True);ap.add_argument('--writer-authorization',type=Path,required=True);ap.add_argument('--writer-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
plan_path=N/'DERIVED14-DIRECT-EXACT-PLAN.json';assert sha(plan_path)=='cad9b946e3e95ea74a198e96169b90606d91c213f60f827f442a24fca4c088c2';plan=json.loads(plan_path.read_bytes())
for p,digest in [(a.transaction_authorization,a.transaction_sha256),(a.writer_authorization,a.writer_sha256)]:
 assert p.is_absolute() and p.parent==O and p.resolve()==p and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o600 and sha(p)==digest
writer=json.loads(a.writer_authorization.read_bytes());assert writer['schema']=='paishu/root-postbuild-derived14-direct-writer-a1-v1' and writer['approved'] is True and writer['plan_sha256']==sha(plan_path) and writer['caller_sha256']==sha(Path(__file__)) and writer['transaction_authorization_sha256']==a.transaction_sha256 and writer['old_native_task_reexecution_authorized'] is False and writer['Live_Current_Queue_HostMemory_DB_authorized'] is False
liveplan=N/'LIVE2-EXACT-PLAN.json';assert sha(liveplan)=='39ee6b0ab891c1767d0e29643e85c11564c4051eeccdd003bd500fb10d6ee7e3';guards=json.loads(liveplan.read_bytes())
qpath=Path(plan['queue_binding']['queue_path']);q=json.loads(qpath.read_bytes());assert sha(qpath)==plan['queue_binding']['queue_sha256'] and q['revision']==185 and q['tasks']['REMEDIATE-REFRESH-MANIFESTS']['status']=='SUCCEEDED'
def watches(*, after=False):
 for row in guards['source3_post']+guards['protected']:
  p=Path(row['path'])
  if after and str(p) in {str(P/x['relative_path']) for x in plan['targets']}:continue
  assert p.is_file() and not p.is_symlink() and sha(p)==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode']
 for row in guards['targets']:
  p=Path(row['target']);assert p.is_file() and not p.is_symlink() and sha(p)==row['post_sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode']
watches()
txp=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/exact_manifest_transaction.py';assert sha(txp)=='4c0fd8f064b199a7f64adbde70c78140b2c8293cb2bf6217e322d8d2f7606843';assert sha(Path(plan['generator_path']))=='37bedfc61591b06cc4fc553df6460709a688fa7a0002b2a906f245f84b0502fb'
spec=importlib.util.spec_from_file_location('derived14_direct_tx',txp);tx=importlib.util.module_from_spec(spec);spec.loader.exec_module(tx);assert tx.validate_plan(plan)=='ready'
expected={'schema_version':tx.AUTH,'approved':True,'plan_id':plan['plan_id'],'plan_sha256':sha(plan_path),'queue_binding':plan['queue_binding'],'target_realpaths':[str(P/x['relative_path'])for x in plan['targets']]};assert json.loads(a.transaction_authorization.read_bytes())==expected
if not a.apply:print(json.dumps({'preflight':'PASS','targets':14,'writes':0,'old_SUCCEEDED_task_not_reexecuted':True}));raise SystemExit(0)
receipt=N/'DERIVED14-DIRECT-ACTUAL-RECEIPT.json';assert not receipt.exists();result=tx.apply(plan_path,a.transaction_authorization);receipt.write_text(json.dumps(result,indent=2)+'\n');watches(after=True);assert sha(qpath)==plan['queue_binding']['queue_sha256'];print(json.dumps(result))
