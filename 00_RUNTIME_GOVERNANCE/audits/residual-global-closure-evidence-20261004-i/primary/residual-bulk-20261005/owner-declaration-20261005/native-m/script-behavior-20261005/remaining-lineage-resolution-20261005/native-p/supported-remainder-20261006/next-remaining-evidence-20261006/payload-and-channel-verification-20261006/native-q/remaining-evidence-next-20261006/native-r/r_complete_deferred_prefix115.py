import sys,json,importlib.util,hashlib
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D=Path(__file__).parent
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261006-markdown-supplement-r.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
s=importlib.util.spec_from_file_location('r_native_deferred',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(P),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/ROOT-NEXT-20261006-R-V8-CURRENT-PROFILE-ENVELOPE.json','envelope_sha256':'4569d83ee999c39d047f4c7fc2d2e8fd253cd8f1638779e41356f7b3ea4fbfa3'}
q=m.load_queue(Q);assert q['revision']==115
rows=[]
for phase in ['A3','A4']:
 v=json.loads((D/('R-'+phase+'-DEFERRED-RESULT-CANDIDATE.json')).read_text());rows.append(v)
for name,summary,refs in [
 ('REMEDIATE-APPLY-BARRIER','Both actual native children are validated deferred prerequisites only; physical14/Current6 not executed, finding not closed, G08 no Memory target.',['R-A3-DEFERRED-RESULT-CANDIDATE.json','R-A4-DEFERRED-RESULT-CANDIDATE.json']),
 ('REMEDIATE-PROJECT-RECORD','Actual Source5 strict additive one-reference supplement accepted; SourceReview7481 preserves old338 records with new supplemental top metadata; Snapshot and Live semantic NOOP. R Source953/35/8 passed and isolated43+22 independently accepted; ownership227 and all original upstream/vendor bytes retained; Source3/Source9 historical accepted. Categories203/68/67 do not grant whole/public rights. No HostMemory write; physical14/Current6 remain not executed.',['Root-Source9:c8840fcd49bfba1c8c1c3b9015972a6ad3edf8f8cebf8ddfba3265a3a8dc3814','Root-Live10:50b536e8c46860d5871f69df0f47b32f603c687ff714401e78acd560646bcdf5','R-STATUS953:actual-native-SUCCEEDED'])]:
 rows.append({'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':'SUCCEEDED','redacted_summary':summary,'evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False})
for v in rows:
 q=m.load_queue(Q);name=v['task_id'];r=q['tasks'][name];assert r['status']=='READY';m.validate_result(v,name,r,q)
 f=D/(name+'-DEFERRED-PREFIX-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n');before=m.sha256_file(Q);q=m.claim_task(Q,name,'ceo-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision']);receipt=D/(name+'-DEFERRED-PREFIX-COMPLETION.json');assert not receipt.exists();receipt.write_text(json.dumps({'task_id':name,'revision':q['revision'],'queue_pre_sha256':before,'queue_sha256':m.sha256_file(Q),'record':q['tasks'][name]},indent=2)+'\n');print(name,q['revision'],m.sha256_file(Q))
