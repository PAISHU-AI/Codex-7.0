import sys,json
from pathlib import Path
import apply_source_slice as a
t=sys.argv[1];summary=sys.argv[2];refs=sys.argv[3:];assert refs
q=json.loads(a.QPATH.read_text());assert q['tasks'][t]['status']=='READY';assert q['tasks'][t]['definition']['action_class'] in ['A1','A2'];assert q['tasks'][t]['definition']['kind']!='command'
a.command('claim',t,['--worker','foreground-ceo','--lease-seconds','180']);rp=a.OUT/(t+'-RESULT.json');a.save(rp,{'schema_version':'paishu-ceo-agent/task-result-v1','task_id':t,'outcome':'SUCCEEDED','redacted_summary':summary,'evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False});q=a.command('complete',t,['--result',str(rp)]);print(q['revision'],[(k,v['status']) for k,v in q['tasks'].items() if v['status'] in ['READY','WAITING_APPROVAL']])
