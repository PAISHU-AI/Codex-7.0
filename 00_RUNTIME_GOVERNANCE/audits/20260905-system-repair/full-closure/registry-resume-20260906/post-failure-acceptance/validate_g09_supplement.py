import json,hashlib,sys,pathlib
base=pathlib.Path(__file__).parent
s=json.loads((base/'G09-SUPPLEMENT.json').read_text())
for p,h in s['bindings'].items():
 assert hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h,p
raw=pathlib.Path(sys.argv[1]).read_bytes();j=json.loads(raw)
assert int(sys.argv[2])==1
assert j['ok'] is False and j['error_count']==1 and j['warning_count']==0
assert j['findings']==[{'severity':'error','id':s['evidence_id'],'source':s['source'],'error':'source hash mismatch'}]
assert s['new_source_sha256']=='8adaebb35994930354a2fc12932039ede33a86bfe7ac403a0a79277238294630'
(base/'G09-ACTUAL-RAW.json').write_bytes(raw)
print(json.dumps({'g09_supplement_accepted':True,'original_audit_ok':False,'original_audit_exit':1,'raw_sha256':hashlib.sha256(raw).hexdigest(),'supplement_sha256':hashlib.sha256((base/'G09-SUPPLEMENT.json').read_bytes()).hexdigest()}))
