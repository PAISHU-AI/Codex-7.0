import sys,json,importlib.util,hashlib
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D=Path(__file__).parent
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
Q=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261006-social-license-pointer-q.json'
sys.path[:0]=[str(E.parent),str(P/'scripts')]
s=importlib.util.spec_from_file_location('q_native_exact_approval',E);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(P),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/ROOT-PAYLOAD-CHANNEL-20261006-V8-CURRENT-PROFILE-ENVELOPE.json','envelope_sha256':'653630685484457ced4d1e83335fc3786d49fe83ac9843b13c86758ec60de5b3'}
q=m.load_queue(Q);assert q['revision']==115
rows=[]
for phase in ['A3','A4']:
 v=json.loads((D/('Q-'+phase+'-DEFERRED-RESULT-CANDIDATE.json')).read_text());rows.append(v)
for name,summary,refs in [
 ('REMEDIATE-APPLY-BARRIER','Both actual native children are validated deferred prerequisites only; physical14/Current6 not executed, finding not closed, G08 no Memory target.',['Q-A3-DEFERRED-RESULT-CANDIDATE.json','Q-A4-DEFERRED-RESULT-CANDIDATE.json']),
 ('REMEDIATE-PROJECT-RECORD','Actual Source2 Social license pointers accepted without changing original LICENSE/SKILL/attribution; SourceReview semanticNOOP36e1/7c64, Snapshot5a925/Live3 accepted. Q Source953/35/8 passed; ownership227 and all original upstream/vendor bytes retained; Source3/Source9 historical accepted. Categories203/68/67 do not grant whole/public rights. No HostMemory write; physical14/Current6 remain not executed.',['Root-Source9:c8840fcd49bfba1c8c1c3b9015972a6ad3edf8f8cebf8ddfba3265a3a8dc3814','Root-Live10:50b536e8c46860d5871f69df0f47b32f603c687ff714401e78acd560646bcdf5','Q-STATUS953:actual-native-SUCCEEDED'])]:
 rows.append({'schema_version':m.RESULT_SCHEMA,'task_id':name,'outcome':'SUCCEEDED','redacted_summary':summary,'evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False})
for v in rows:
 q=m.load_queue(Q);name=v['task_id'];r=q['tasks'][name];assert r['status']=='READY';m.validate_result(v,name,r,q)
 f=D/(name+'-DEFERRED-PREFIX-RESULT.json');assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n');before=m.sha256_file(Q);q=m.claim_task(Q,name,'ceo-primary',180,q['revision']);q=m.complete_task(Q,name,f,q['revision']);receipt=D/(name+'-DEFERRED-PREFIX-COMPLETION.json');assert not receipt.exists();receipt.write_text(json.dumps({'task_id':name,'revision':q['revision'],'queue_pre_sha256':before,'queue_sha256':m.sha256_file(Q),'record':q['tasks'][name]},indent=2)+'\n');print(name,q['revision'],m.sha256_file(Q))
