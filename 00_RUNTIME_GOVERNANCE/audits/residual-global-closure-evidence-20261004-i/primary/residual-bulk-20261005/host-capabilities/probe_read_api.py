"""Bounded no-database-write probes; Source imports execute no main()."""
import sys, pathlib, importlib.util, json, hashlib, datetime, unittest.mock
sys.dont_write_bytecode=True
R=pathlib.Path.cwd()
D=R/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/host-capabilities'
N=R/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/next6-source-apply/native-i/finding-repair-j/native-j'
S=R/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/repetition_store.py'
cases=[]
def guard(event,args):
 if event=='open':
  mode=args[1]; flags=args[2]
  if (isinstance(mode,str) and any(c in mode for c in 'wax+')) or (isinstance(flags,int) and flags & (1|2|64|512|1024)):
   raise RuntimeError('write-open forbidden during read probe')
 if event in {'sqlite3.connect','socket.connect','subprocess.Popen','os.remove','os.mkdir','os.rename','os.chmod'}:raise RuntimeError('side effect forbidden during read probe: '+event)
sys.addaudithook(guard)
spec=importlib.util.spec_from_file_location('bounded_repetition_read_probe',S)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for name in ['J-AUDIT-REDACTED-FINGERPRINT.json','J-REMEDIATE-REDACTED-FINGERPRINT.json']:
 payload=json.loads((N/name).read_text());before=json.dumps(payload,sort_keys=True)
 result=m.validate_fingerprint(payload)
 assert json.dumps(payload,sort_keys=True)==before
 cases.append({'case':name,'passed':True,'validation_status':result['validation_status'],'signature':m.signature(result),'database_access':False,'timestamp_normalized_to_seconds':result['observed_at']})
for kwargs,error in [({'minimum_occurrences':2},'minimum_occurrences'),({'minimum_runs':1},'minimum_runs')]:
 try:m.candidates(D/'absent-probe.sqlite3',**kwargs)
 except m.StoreError as e:
  assert error in str(e);cases.append({'case':'reject-'+error+'-before-open','passed':True,'error':str(e),'database_access':False})
 else:raise AssertionError('missing error')
try:m.connect_existing(D/'absent-probe.sqlite3',query_only=True)
except m.StoreError as e:
 assert str(e)=='database does not exist';cases.append({'case':'missing-database-fails-closed','passed':True,'error':str(e),'database_created':False})
else:raise AssertionError('missing error')
# This case is instrumentation only, not a Host DB query or real SQLite result.
class ReadCursor:
 def fetchall(self):return []
class ReadConnection:
 def execute(self,sql,params):
  assert sql.strip().startswith('SELECT ')
  assert params==(3,2)
  self.sql=sql
  return ReadCursor()
 def close(self):pass
c=ReadConnection()
with unittest.mock.patch.object(m,'connect_existing',return_value=c) as mocked:
 assert m.candidates(D/'absent-probe.sqlite3')==[]
 mocked.assert_called_once_with(D/'absent-probe.sqlite3',query_only=True)
cases.append({'case':'candidates-readonly-routing-instrumentation','passed':True,'scope':'mocked connection; not persisted Host state','sql_statement':'SELECT aggregate only','minimum_occurrences':3,'minimum_runs':2,'private_database_access':False})
print(json.dumps({'schema_version':'paishu-cio/bounded-read-api-probe-v1','checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_sha256':hashlib.sha256(S.read_bytes()).hexdigest(),'cases':cases,'passed':len(cases),'side_effect_guard':'Python audit hook denies write-open, sqlite-connect, network, subprocess, filesystem mutation','Host_DB_read':False,'persisted_repetition_write':False,'Source_Live_Current_Queue_Memory_write':False},ensure_ascii=False,indent=2))
