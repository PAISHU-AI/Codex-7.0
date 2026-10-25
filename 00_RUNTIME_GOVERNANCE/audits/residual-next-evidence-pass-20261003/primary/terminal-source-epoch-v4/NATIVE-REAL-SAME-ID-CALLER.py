"""Exact sequential same-ID native API caller; --apply needs independent Root authorization."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/terminal-source-epoch-v4'
ENTRY=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
EXPECTED_ENGINE='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json'
OLD='12635bc6b158413e9fafac55fdb79c8cd29320f3595b4a4118509655b5cc59fa'
NEW=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-next-evidence-successor-f.json'
AUDIT=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261003-210000'
RUN='run-20261003-residual-next-evidence-successor-f'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument('--authorization',type=Path,required=True);a.add_argument('--authorization-sha256',required=True);a.add_argument('--apply',action='store_true');v=a.parse_args()
 if sha(ENTRY)!=EXPECTED_ENGINE:raise RuntimeError('promoted Source engine mismatch')
 if sha(Q)!=OLD or NEW.exists() or AUDIT.exists():raise RuntimeError('exact lineage prestate drift')
 if not v.authorization.is_absolute() or v.authorization.is_symlink() or sha(v.authorization)!=v.authorization_sha256:raise RuntimeError('Root authorization bytes mismatch')
 sys.path.insert(0,str(ENTRY.parent));sys.path.insert(0,str(P/'scripts'))
 spec=importlib.util.spec_from_file_location('exact_f_native_source',ENTRY);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(P),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json','envelope_sha256':'373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d'}
 control=P/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/root-observations/ROOT-V5-199-HISTORICAL-CONTROL.json'
 if sha(control)!='c528bf0f3669269fab878b27e575fc5776acf2ed691f5224c7da2b685a1ece89':raise RuntimeError('independent Root historical control drift')
 m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(control),'receipt_sha256':sha(control)}
 q=m.read_private_json_with_sha(Q)[0];auth=m.read_private_json_with_sha(v.authorization)[0];m.validate_supersede_authorization(auth,q,Q)
 if not v.apply:print(json.dumps({'preflight':'pass','queue_write':False}));return
 tasks={k:hashlib.sha256(m.canonical_json(r)).hexdigest()for k,r in q['tasks'].items()};events=q['events']
 stopped=m.supersede(Q,v.authorization,199,OLD)
 if stopped['revision']!=200 or stopped['state']!='CANCELLED' or stopped['events'][:len(events)]!=events or {k:hashlib.sha256(m.canonical_json(r)).hexdigest()for k,r in stopped['tasks'].items()}!=tasks:raise RuntimeError('native terminal preservation mismatch; successor stopped')
 fresh=m.successor_from_terminated(Q,Path(q['catalog_path']),P,NEW,RUN,AUDIT)
 if fresh['queue_id']!=q['queue_id'] or fresh['revision']!=0 or fresh['run_id']!=RUN or any(r.get('lease') or r.get('approval') or r.get('result') or r.get('attempts',0) for r in fresh['tasks'].values()):raise RuntimeError('native successor freshness mismatch')
 result={'old_queue_sha256':sha(Q),'old_revision':200,'new_queue_sha256':sha(NEW),'new_revision':0,'same_id':fresh['queue_id'],'source_engine_sha256':sha(ENTRY),'native_authorization_sha256':sha(v.authorization),'task_hashes_preserved':True,'event_prefix_preserved':True,'source_live_current_memory_writes':0}
 (O/'NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
