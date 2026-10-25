"""Read-only Root acceptance of seven genuine P native gates and physical logs."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=Path(__file__).parent
D=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-license-successor-repair-p.json'
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(E)=='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
sp=importlib.util.spec_from_file_location('root_p_required',E)
m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(P),'queue_id':'queue-b4338a1fc282c8e06cd840f1',
 'envelope_relative_path':str((O/'ROOT-LINEAGE-O-V8-CURRENT-PROFILE-ENVELOPE.json').relative_to(P)),
 'envelope_sha256':'293ca68200f75a3c2cb979c85ffb7e200eaf33cdbd8f023d11bf14bede9a2f97'}
q=m.load_queue(Q)
keys=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY',
      'VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
proof={}
for k in keys:
 t=q['tasks'][k]
 assert t['status']=='SUCCEEDED' and t['attempts']==1, k
 row={'status':t['status'],'attempts':1,
      'result_native_canonical_sha256':hashlib.sha256(m.canonical_json(t['result'])).hexdigest()}
 ce=t['command_evidence']
 if ce is not None:
  assert ce['exit_code']==0,k
  row['command_evidence']=ce
  row['physical_matching_logs']={}
  for stream in ['stdout','stderr']:
   digest=ce[stream+'_sha256'];size=ce[stream+'_bytes']
   matched=[str(f) for f in D.glob(k+'*.'+stream) if f.stat().st_size==size and sha(f)==digest]
   assert matched,(k,stream)
   row['physical_matching_logs'][stream]=matched
 else:
  if k=='VERIFY-BUILD-CURRENT-PACKAGE':
   actual=json.loads((D/'P-CURRENT6-ACTUAL-BUILD-COMMAND-RECEIPT.json').read_text())
   assert actual['exit_code']==0
   for stream in ['stdout','stderr']:
    assert sha(D/('P-CURRENT6-ACTUAL-BUILD.'+stream))==actual[stream+'_sha256']
   assert json.loads((D/'P-CURRENT6-ACTUAL-BUILD-RESULT.json').read_text())==t['result']
   row['actual_command_receipt_sha256']=sha(D/'P-CURRENT6-ACTUAL-BUILD-COMMAND-RECEIPT.json')
  else:
   assert k=='VERIFY-REGISTRY-DISCOVERY'
   row['root_fresh_physical_registry_acceptance_sha256']=sha(O/'ROOT-LINEAGE-P173-FRESH-PROFILE-INDEPENDENT-ACCEPTANCE.json')
 proof[k]=row
current=json.loads((O/'ROOT-LINEAGE-P-CURRENT6-PHYSICAL-CRC-PROJECTION-ACCEPTANCE.json').read_text())
for row in current['six_delivery_targets']:
 assert sha(Path(row['path']))==row['sha256']
value={'schema':'paishu/root-lineage-p-required7-scoped-acceptance-v1','accepted':True,
 'scope':'P actual internal Current required seven; global remains partial',
 'queue_path':str(Q),'queue_sha256':sha(Q),'revision':q['revision'],'required7':proof,
 'all_succeeded':True,'actual_logs_verified':True,'raw_HostMemory_parity':False,
 'public_distribution_accepted':False,'global_accepted':False,'runtime_writes':0}
f=O/'ROOT-LINEAGE-P-REQUIRED7-SCOPED-INDEPENDENT-ACCEPTANCE.json'
assert not f.exists();f.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'revision':q['revision'],'accepted':True,'sha256':sha(f)}))
