"""One exact approved redacted store event; foreground native claims, no evolution."""
import runpy,json,hashlib,subprocess,sqlite3,os,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--approval',required=True);p.add_argument('--approval-sha256',required=True);a=p.parse_args()
ap=Path(a.approval);assert ap.is_file() and not ap.is_symlink() and hashlib.sha256(ap.read_bytes()).hexdigest()==a.approval_sha256
n=runpy.run_path(str(HERE/'NATIVE-TRUSTED-V8.py'));e=n['engine'];q=n['queue']();packet=json.loads((HERE/'REMEDIATE-REPETITION-STORE-EXACT-APPROVAL-PACKET.json').read_text())
approval=json.loads(ap.read_text())
assert approval['approved'] is True and approval['action_class']=='A2'
assert approval['packet_sha256']==hashlib.sha256((HERE/'REMEDIATE-REPETITION-STORE-EXACT-APPROVAL-PACKET.json').read_bytes()).hexdigest()
assert approval['queue_id']==q['queue_id'] and approval['run_id']==q['run_id']
for field in ('queue_revision','queue_sha256','task_id','store_path','store_pre_sha256','event_id','fingerprint_sha256','record_argv','query_argv'):assert approval[field]==packet[field]
assert q['revision']==packet['queue_revision'] and hashlib.sha256(n['QUEUE'].read_bytes()).hexdigest()==packet['queue_sha256']
for name,sha in [('store_path','store_pre_sha256'),('fingerprint_path','fingerprint_sha256'),('registered_cli_path','registered_cli_sha256')]:
 f=Path(packet[name]);assert f.is_file() and not f.is_symlink() and hashlib.sha256(f.read_bytes()).hexdigest()==packet[sha]
store=Path(packet['store_path']);tid=packet['task_id'];q=e.claim_task(n['QUEUE'],tid,'sol-primary',180,q['revision'])
record=subprocess.run(packet['record_argv'],cwd=n['PROJECT'],capture_output=True);(HERE/'REMEDIATE-REPETITION-RECORD.stdout.txt').write_bytes(record.stdout);(HERE/'REMEDIATE-REPETITION-RECORD.stderr.txt').write_bytes(record.stderr);assert record.returncode==0
receipt={'approval_path':str(ap),'approval_sha256':a.approval_sha256,'record_argv':packet['record_argv'],'record_exit_code':record.returncode,'record_stdout_sha256':hashlib.sha256(record.stdout).hexdigest(),'record_stderr_sha256':hashlib.sha256(record.stderr).hexdigest(),'event_id':packet['event_id'],'store_pre_sha256':packet['store_pre_sha256'],'store_post_sha256':hashlib.sha256(store.read_bytes()).hexdigest(),'HostMemory_Source_Current_Live_code_writes':0,'automatic_evolution':False}
rp=HERE/'REMEDIATE-REPETITION-ACTUAL-RECEIPT.json';rp.write_text(json.dumps(receipt,indent=2)+'\n')
def complete(task,summary,refs):
 global q
 v={'schema_version':e.RESULT_SCHEMA,'task_id':task,'outcome':'SUCCEEDED','redacted_summary':summary,'evidence_refs':[str(x.relative_to(n['PROJECT'])) for x in refs],'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False};out=HERE/(task+'.json');out.write_text(json.dumps(v,indent=2)+'\n');q=e.complete_task(n['QUEUE'],task,out,q['revision'])
complete(tid,'One exact redacted event actually recorded under independent Root approval and platform permission. Only repetitionSQLite state changed; no HostMemory/code/Current/evolution.',[rp,HERE/'REMEDIATE-FINGERPRINT.json'])
tid='REMEDIATE-CLOSEOUT-REPETITION-QUERY';q=e.claim_task(n['QUEUE'],tid,'sol-primary',180,q['revision']);query=subprocess.run(packet['query_argv'],cwd=n['PROJECT'],capture_output=True);(HERE/'REMEDIATE-REPETITION-QUERY.stdout.txt').write_bytes(query.stdout);(HERE/'REMEDIATE-REPETITION-QUERY.stderr.txt').write_bytes(query.stderr);assert query.returncode==0
qr=HERE/'REMEDIATE-REPETITION-QUERY-ACTUAL.json';qr.write_text(json.dumps({'argv':packet['query_argv'],'exit_code':query.returncode,'stdout_sha256':hashlib.sha256(query.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(query.stderr).hexdigest(),'result':json.loads(query.stdout),'query_read_only':True},indent=2)+'\n');complete(tid,'Actual registered readonly3occurrence/2independentrun query completed; no automatic qualification or promotion.',[qr]);print(json.dumps({'revision':q['revision'],'store_post_sha256':receipt['store_post_sha256'],'candidate_count':json.loads(query.stdout)['candidate_count']}))
