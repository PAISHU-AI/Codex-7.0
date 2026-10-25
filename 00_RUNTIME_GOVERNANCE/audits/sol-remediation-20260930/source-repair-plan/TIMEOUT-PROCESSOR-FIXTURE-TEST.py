import runpy,copy,json,hashlib,sys,importlib.util,tempfile,subprocess
from pathlib import Path
n=runpy.run_path('/private/tmp/paishu-sol-native-final.py');e=n['engine'];qpath=n['QUEUE'];r=n['REPORT']/'source-repair-plan';work=Path(tempfile.mkdtemp(prefix='paishu-timeout-terminal-test.',dir='/private/tmp')).resolve()
orig=e.load_queue(qpath);catpath=Path(orig['catalog_path']);oldcat=e.read_json(catpath);newcat=r/'TIMEOUT-CATALOG-CANDIDATE.json'
fixture=work/'queue205.json';fixture.write_bytes(qpath.read_bytes());fixture.chmod(0o600)
proc=runpy.run_path(str(r/'TIMEOUT-TERMINAL-PROCESSOR.py'))
proc['install_exact_terminal_reader'](e,orig,qpath,oldcat)
for name in ['read_json','read_private_json_with_sha','sha256_file','atomic_write','locked']:
 fn=getattr(e,name)
 def io(path,*a,_fn=fn,**kw):return _fn(fixture if Path(path)==qpath else path,*a,**kw)
 setattr(e,name,io)
summary='TEST ONLY owned IO isolated Root processor fixture; no production authorization.'
a={**e.supersede_authorization_bindings(orig,qpath),'schema_version':e.SUPERSEDE_AUTH_SCHEMA,'operation':e.SUPERSEDE_OPERATION,'decision':'approved','approver':'test-fixture','rationale':'Owned fixture exact205 processor validation','approval_evidence_summary':summary,'approval_evidence_sha256':e.sha256_bytes(summary.encode()),'issued_at':e.now(),'expires_on_drift':True,'external_side_effect':False,'data_leaves_device':False,'sensitive_data_included':False,'raw_session_content_included':False}
auth=work/'authorization.json';e.atomic_write(auth,a)
term=e.supersede(qpath,auth,205,e.sha256_file(qpath));print('actual_supersede',term['revision'],term['state']);e.load_queue(qpath);print('terminal_corrected_validator_PASS')
for name in ['read_json','sha256_file']:
 fn=getattr(e,name)
 def catalogio(path,*a,_fn=fn,**kw):return _fn(newcat if Path(path)==catpath else path,*a,**kw)
 setattr(e,name,catalogio)
succpath=work/'successor.json';audit=n['PROJECT']/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260930-132702'
succ=e.successor_from_terminated(qpath,catpath,n['PROJECT'],succpath,'test-timeout-successor',audit);print('actual_successor',succ['revision'],succ['catalog_sha256'])
# Separate fresh unchanged Canonical engine; no processor functions installed.
spec=importlib.util.spec_from_file_location('independent_timeout_stock',Path(e.__file__));stock=importlib.util.module_from_spec(spec);sys.modules[spec.name]=stock;spec.loader.exec_module(stock)
for name in ['read_json','sha256_file']:
 fn=getattr(stock,name)
 def catio(path,*a,_fn=fn,**kw):return _fn(newcat if Path(path)==catpath else path,*a,**kw)
 setattr(stock,name,catio)
stock.load_queue(succpath);print('independent_unchanged_canonical_successor_load_PASS')
subscript=work/'independent-stock-subprocess.py'
subscript.write_text("""import runpy,sys,json
from pathlib import Path
n=runpy.run_path('/private/tmp/paishu-sol-native-final.py');e=n['engine']
catpath=Path(sys.argv[1]);candidate=Path(sys.argv[2]);q=Path(sys.argv[3])
for name in ['read_json','sha256_file']:
 fn=getattr(e,name)
 def fixtureio(p,*a,_fn=fn,**k):return _fn(candidate if Path(p)==catpath else p,*a,**k)
 setattr(e,name,fixtureio)
v=e.load_queue(q)
print(json.dumps({'valid':True,'revision':v['revision'],'catalog_sha256':v['catalog_sha256'],'engine_sha256':e.engine_sha256(),'processor_installed':False}))
""")
sp=subprocess.run([sys.executable,'-B',str(subscript),str(catpath),str(newcat),str(succpath)],capture_output=True,timeout=60)
if sp.returncode:raise AssertionError(sp.stderr.decode())
print('independent_fresh_subprocess',sp.stdout.decode().strip())

print('source_engine_sha',stock.engine_sha256(),'production_queue_sha',hashlib.sha256(qpath.read_bytes()).hexdigest())
result={'status':'PASS','fixture':str(work),'terminal_revision':term['revision'],'successor_stock_canonical_load':'PASS','production_sha':hashlib.sha256(qpath.read_bytes()).hexdigest(),'source_engine_sha':stock.engine_sha256()}
(work/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(str(work/'RESULT.json'))
# Exact mutation-negative checks use only owned copies.
checks=[]
for name,mutator in [('definition_drift',lambda x:x['tasks']['VERIFY-RESTORE']['definition'].__setitem__('timeout_seconds',601)),('historic_approval_drift',lambda x:x['tasks']['REMEDIATE-APPROVAL-GATE']['approval'].__setitem__('engine_sha256','0'*64)),('event_prefix_drift',lambda x:x['events'][0].__setitem__('detail','tampered')),('marker_drift',lambda x:x['engine_transitions'][1].__setitem__('queue_revision',999))]:
 bad=copy.deepcopy(term);mutator(bad)
 try:e.validate_queue_data(bad,path=qpath,verify_catalog=False)
 except Exception as ex:checks.append({'case':name,'status':'correctly_rejected','error':str(ex)})
 else:raise AssertionError(name+' unexpectedly passed')
bad=copy.deepcopy(orig);bad['revision']=204
try:proc['install_exact_terminal_reader'](stock,bad,qpath,oldcat)
except Exception as ex:checks.append({'case':'original_proof_drift','status':'correctly_rejected','error':str(ex)})
else:raise AssertionError('original drift unexpectedly accepted')
checks.append({'case':'processor_not_used_for_fresh_successor','status':'PASS','canonical_module':stock.__name__})
for name,mutate in [('different_run',lambda x:x.__setitem__('run_id','wrong-run')),('original_catalog_mismatch',lambda x:x.__setitem__('catalog_sha256','0'*64))]:
 bad=copy.deepcopy(orig);mutate(bad)
 try:proc['install_exact_terminal_reader'](stock,bad,qpath,oldcat)
 except Exception as ex:checks.append({'case':name,'status':'correctly_rejected','error':str(ex)})
 else:raise AssertionError(name+' unexpectedly accepted')
try:e.supersede(qpath,auth,205,'f14654c344d75c30aff160e21cb9293dfcc80f4c1e8198a9bb8d44a741fb1359')
except Exception as ex:checks.append({'case':'replayed_old_termination','status':'correctly_rejected','error':str(ex)})
else:raise AssertionError('termination replay unexpectedly accepted')
result['independent_subprocess']=json.loads(sp.stdout)
result['negative_checks']=checks;result['processor_sha256']=hashlib.sha256((r/'TIMEOUT-TERMINAL-PROCESSOR.py').read_bytes()).hexdigest()
(work/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');(r/'TIMEOUT-PROCESSOR-TEST-RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(checks))
