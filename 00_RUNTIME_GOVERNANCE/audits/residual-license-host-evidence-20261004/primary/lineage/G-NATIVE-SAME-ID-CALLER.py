"""Exact native historical supersede/create/load; Root proof and authorization required."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/primary/lineage'
ENTRY=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
ENGINE='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-next-evidence-successor-f.json'
OLD='f9240599845201558188436f893ed29a12f9a4dd910030dd4c341123d2248625'
NEW=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-residual-license-host-successor-g.json'
AUDIT=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261004-030000'
RUN='run-20261004-residual-license-host-successor-g'
ROOT=P/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/root-observations'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument('--authorization',type=Path,required=True);a.add_argument('--authorization-sha256',required=True);a.add_argument('--historical-control',type=Path,required=True);a.add_argument('--historical-control-sha256',required=True);a.add_argument('--apply',action='store_true');v=a.parse_args()
 assert sha(ENTRY)==ENGINE and sha(Q)==OLD and not NEW.exists() and not AUDIT.exists()
 for path,digest in [(v.authorization,v.authorization_sha256),(v.historical_control,v.historical_control_sha256)]:
  assert path.is_absolute() and path.resolve()==path and not path.is_symlink() and path.is_relative_to(ROOT) and sha(path)==digest
 sys.path[:0]=[str(ENTRY.parent),str(P/'scripts')]
 spec=importlib.util.spec_from_file_location('actual_g_native_historical_source',ENTRY);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(P),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/root-observations/ROOT-F-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json','envelope_sha256':'fe5a5ba578660a24fc87bde42478b7467c83f342a68a5c465332c2d23fa936b9'}
 m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(v.historical_control),'receipt_sha256':v.historical_control_sha256}
 q=m.read_private_json_with_sha(Q)[0];auth=m.read_private_json_with_sha(v.authorization)[0]
 m.validate_supersede_authorization(auth,q,Q)
 if not v.apply:print(json.dumps({'historical_preflight':'pass','ordinary_today_Host_epoch_acceptance':False,'queue_write':False}));return
 tasks={k:sha256(m,r)for k,r in q['tasks'].items()};events=q['events']
 stopped=m.supersede(Q,v.authorization,199,OLD)
 assert stopped['revision']==200 and stopped['state']=='CANCELLED'
 assert stopped['events'][:len(events)]==events and {k:sha256(m,r)for k,r in stopped['tasks'].items()}==tasks
 fresh=m.successor_from_terminated(Q,Path(q['catalog_path']),P,NEW,RUN,AUDIT)
 assert fresh['queue_id']==q['queue_id'] and fresh['revision']==0 and fresh['run_id']==RUN
 assert not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in fresh['tasks'].values())
 loaded=m.load_queue(NEW);assert loaded['revision']==0 and loaded['run_id']==RUN
 result={'old_queue_sha256':sha(Q),'old_revision':200,'new_queue_sha256':sha(NEW),'new_revision':0,'same_id':fresh['queue_id'],'native_fresh_load_pass':True,'source_engine_sha256':sha(ENTRY),'native_authorization_sha256':sha(v.authorization),'Root_historical_control_sha256':v.historical_control_sha256,'all_task_records_preserved':True,'event_prefix_preserved':True,'fresh_G_memory_settlement_required':True,'F_memory_after_not_reused':True,'Source_Live_Current_Memory_writes':0}
 f=O/'G-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json';assert not f.exists();f.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
def sha256(m,value):return hashlib.sha256(m.canonical_json(value)).hexdigest()
if __name__=='__main__':main()
