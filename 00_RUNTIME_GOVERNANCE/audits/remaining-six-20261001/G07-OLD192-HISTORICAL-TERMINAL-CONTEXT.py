"""One exact historical terminal reader. Never accepts fresh claims or new source parity."""
import argparse,copy,hashlib,importlib.util,json,os,subprocess,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');B=P/'00_RUNTIME_GOVERNANCE/audits/remaining-six-20261001'
OLD=P/'00_RUNTIME_GOVERNANCE/queues/queue-20260930-sol-release-source-env-successor.json'
PROOF=B/'G07-OLD192-IMMUTABLE-PROOF.json';OLD_SHA='f7f7812bbaaf6d9e6eb7089c08fe3b99a62b0388d7c7be3219b5df56bb83d20e'
SNAP='yonghu-preferences/references/skill-inventory-snapshot.json';PRE='1add55ea7a3a0b44d17cc53e989f7e1055ae2db075efd8aae4146348206a3758';POST='4f5e09fd3e5cae0c7afcddb9ebd0c6cb2855d21084545daab0d83e1000bfdfec'
ENGINE='ea1a6ba8e74148a1b4f3060acf3e759c438aed4051332a535b554133b6f018cd'
ROOTREL='00_RUNTIME_GOVERNANCE/audits/sol-remediation-20260930/source-env-successor-evidence/ROOT-SOURCE-ENV-V8-ENVELOPE-APPROVED.json';ROOTSHA='0b021db2f75daa775ea519dc81bb15dfbf84b9cfcbe45bfa4f475dde09319770'
sha=lambda data:hashlib.sha256(data).hexdigest()
def file_bytes(path):
 assert path.is_file() and not any(x.is_symlink() for x in [path,*path.parents]);return path.read_bytes()
def load_context():
 assert sha(file_bytes(PROOF))==OLD_SHA
 baseline=B/'root-observations/ROOT-HISTORICAL-192-F7-BASELINE-ACCEPTANCE.json'
 assert sha(file_bytes(baseline))=='060d7dcbe8a9179ea5792273275620013dd5e0cca6f8dc7cd0f7de41a2c9620e'
 acceptance=P/'00_RUNTIME_GOVERNANCE/audits/sol-remediation-20260930/source-env-successor-evidence/ROOT-NATIVE-SCOPE-CLOSEOUT-ACCEPTANCE-192.json'
 assert sha(file_bytes(acceptance))=='07ab5d7df9f15cc8b857a6c2744361fbc2aa48023abcfe4856ff9af88fed7ff8'
 old=json.loads(file_bytes(PROOF));assert old['revision']==192 and old['state']=='PARTIAL' and old['current_stage']=='CLOSEOUT' and old.get('termination') is None
 assert not any(r['lease'] is not None or r['status'] in ['READY','RUNNING','WAITING_APPROVAL','FAILED'] for r in old['tasks'].values())
 os.environ.update({'PAISHU_CURRENT_PROFILE_PROJECT':str(P),'PAISHU_CURRENT_PROFILE_QUEUE_ID':old['queue_id'],'PAISHU_CURRENT_PROFILE_ENVELOPE':ROOTREL,'PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256':ROOTSHA})
 entry=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';sys.path[:0]=[str(entry.parent),str(P/'scripts')]
 spec=importlib.util.spec_from_file_location('exact_terminal_old192',entry);e=importlib.util.module_from_spec(spec);sys.modules[spec.name]=e;spec.loader.exec_module(e);assert e.engine_sha256()==ENGINE
 receipt=B/'root-observations/ROOT-G07-EXACT2-ACTUAL-TRANSACTION.json';assert sha(file_bytes(receipt))=='afcadcc1a3ebfa02b80b6503ea30eb24b77af6df7cabc4e09466bf03992ed25d'
 for target in [P/'portable-runtime/.codex/skills'/SNAP,Path('/Users/hinchamtsang/.codex/skills')/SNAP]:assert sha(file_bytes(target))==POST and target.stat().st_mode&0o777==0o644
 import zipfile,rights_source_selection as v1,rights_source_selection_v2 as v2
 archive=P/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip';assert sha(file_bytes(archive))=='ed9185207e620bc5abda4b612cba43c4f620494448735003b1caef1c337e095d'
 with zipfile.ZipFile(archive) as z:prior=z.read('PAISHU-Codex-Current/portable-runtime/.codex/skills/'+SNAP)
 assert sha(prior)==PRE
 policy_path=P/'00_RUNTIME_GOVERNANCE/audits/sol-remediation-20260930/source-env-successor-evidence/CTO-FINAL-SELECTION-POLICY.json';assert sha(file_bytes(policy_path))=='4e82c049e74af838f23831ba06d7e2ace1657f604f07d26a71b0ef9d2b234ecb';policy=json.loads(file_bytes(policy_path))
 current=v1.selected_inventory(P);historic=copy.deepcopy(current);hits=[r for r in historic if r['path']==SNAP];assert len(hits)==1 and hits[0]['sha256']==POST
 hits[0]['sha256']=PRE;hits[0]['size']=len(prior)
 assert v1.sha(v1.packed(historic))==policy['selected_source_inventory_sha256']
 live,private_count=v2.live_source_inventory(Path('/Users/hinchamtsang/.codex/skills'));livehits=[r for r in live if r['path']==SNAP];assert len(livehits)==1 and livehits[0]['sha256']==POST;livehits[0]['sha256']=PRE;livehits[0]['size']=len(prior)
 assert v1.parity_view(live)==v1.parity_view(historic)
 normal=e.handler_argv
 def guarded(queue,task_id,path):
  if Path(path)==OLD and queue.get('run_id')==old['run_id']:
   assert queue['tasks']==old['tasks'] and queue['catalog_sha256']==old['catalog_sha256'] and queue['predecessor']==old['predecessor']
   changing={'revision','state','cancel_requested','termination','updated_at','events'}
   assert {k:v for k,v in queue.items() if k not in changing}=={k:v for k,v in old.items() if k not in changing}
   assert queue['audit_lineage']==old['audit_lineage'] and queue['post_audit_lineage']==old['post_audit_lineage']
   if queue['revision']==192:assert e.canonical_json(queue)==e.canonical_json(old)
   else:
    assert queue['revision']==193 and queue['state']=='CANCELLED' and queue['cancel_requested'] is True
    assert queue['events'][:len(old['events'])]==old['events'] and len(queue['events'])==len(old['events'])+1
    marker=queue['termination'];assert marker['source_queue_pre_sha256']==OLD_SHA and marker['source_revision']==192 and marker['termination_revision']==193 and marker['disposition']=='superseded' and marker['engine_sha256']==ENGINE
   record=queue['tasks'][task_id]
   if record['definition']['kind']=='command' and record['status']=='SUCCEEDED':return list(record['command_evidence']['argv'])
   return normal(queue,task_id,path) # Reconstruct only other immutable old terminal records; never dispatch or permit another Queue.
  raise e.QueueError('exact historical terminal context forbids other queue/path/run or normal fresh dispatch')
 e.handler_argv=guarded
 def no_fresh(*args,**kwargs):raise e.QueueError('historical terminal context cannot claim/execute/approve/complete tasks')
 e.claim_task=no_fresh;e.execute_task=no_fresh;e.approve_task=no_fresh;e.complete_task=no_fresh
 return e,old,{'historical_selected_inventory_digest':v1.sha(v1.packed(historic)),'actual_current_selected_inventory_digest':v1.sha(v1.packed(current)),'snapshot_only_proven_delta':True,'live_private_entries_metadata_only':private_count,'Source_engine_sha256':e.engine_sha256(),'historical_only':True,'fresh_claim_dispatch_authority':False}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--operation',choices=['review','supersede','successor'],default='review');ap.add_argument('--authorization');ap.add_argument('--authorization-sha256');ap.add_argument('--expected-caller-sha256');a=ap.parse_args();e,old,proof=load_context()
 if a.operation=='review':
  assert sha(file_bytes(OLD))==OLD_SHA;e.validate_queue_termination_source(old,OLD);print(json.dumps({'review_only':True,'old192_historical_strict_validation':True,'proof':proof}));return
 assert a.expected_caller_sha256 and sha(file_bytes(Path(__file__)))==a.expected_caller_sha256
 authpath=Path(a.authorization);assert a.authorization_sha256 and sha(file_bytes(authpath))==a.authorization_sha256
 auth=json.loads(file_bytes(authpath));assert auth.get('decision')=='approved' and auth.get('schema_version')==e.SUPERSEDE_AUTH_SCHEMA and auth.get('queue_path')==str(OLD) and auth.get('queue_pre_sha256')==OLD_SHA and auth.get('binding_revision')==192
 if a.operation=='supersede':
  assert sha(file_bytes(OLD))==OLD_SHA;out=e.supersede(OLD,authpath,192,OLD_SHA);assert out['tasks']==old['tasks'];assert out['events'][:len(old['events'])]==old['events'];(B/'G07-OLD192-ACTUAL-SUPERSEDE-RECEIPT.json').write_text(json.dumps({'revision':out['revision'],'state':out['state'],'post_sha256':sha(file_bytes(OLD)),'proof':proof,'all_old_tasks_preserved':True,'old_event_prefix_preserved':True,'Source_Live_Current_Host_writes':False},indent=2)+'\n');print(out['revision'],out['state'])
 else:
  outpath=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261001-sol-remaining-lifecycle-successor.json';audit=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261001-093000';assert not outpath.exists() and not audit.exists()
  terminal=json.loads(file_bytes(OLD));assert terminal['revision']==193 and terminal['termination']['authorization_sha256']==a.authorization_sha256
  q=e.successor_from_terminated(OLD,Path(old['catalog_path']),P,outpath,'run-20261001-sol-remaining-lifecycle-successor',audit);print(json.dumps({'revision':q['revision'],'state':q['state'],'stage':q['current_stage'],'path':str(outpath),'historical_reader_not_installed':True}))
if __name__=='__main__':main()
