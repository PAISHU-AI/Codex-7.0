from execute_upgraded_current_v6 import *

def main():
    sys.path.insert(0,str(PROJECT/PREFIX/'scripts'));import task_queue as r;import postbuild_terminal_partial as t
    raw=QUEUE.read_bytes();q=json.loads(raw);qsha=hashlib.sha256(raw).hexdigest()
    assert q['revision']==268 and qsha=='73f7378e8a7dc4046c57e3a57d0fc9851e605187c23dd9569b315dccb78c2016'
    assert q[t.FIELD]['attempts'][-1]['status']=='FAILED' and q[t.FIELD]['native_frame']['active_attempt'] is None
    p=HERE/'R268-RESTORE-FAILED-RAW.json';assert p.read_bytes()==raw
    ref=lambda p:{'relative_path':str(p.relative_to(PROJECT)),'sha256':digest(p)}
    previous=OBS/'ROOT-CURRENT-REFRESH-VERIFY-CONTEXT-V2.json';prev=json.loads(previous.read_bytes())
    actual=HERE/'NATIVE-VERIFY-RESTORE-V2-ACTUAL.json';a=json.loads(actual.read_bytes());assert a['exit_code']==0 and a['queue_post_sha256']==qsha
    files=list(Path(prev['evidence_directory']).glob('VERIFY-RESTORE-*.COMMAND.json'));assert len(files)==1
    a['command']=ref(files[0]);save(HERE/'R268-RESTORE-FAILED-ACTUAL-WITH-COMMAND.json',a)
    actual=HERE/'R268-RESTORE-FAILED-ACTUAL-WITH-COMMAND.json'
    history=t.archived_bridge(r,prev);history.validate(q,check_metadata=False)
    h={'schema_version':'paishu/root-postbuild-completed-history-acceptance-v1','decision':'accepted','queue_id':q['queue_id'],'queue_revision':q['revision'],'queue_raw_sha256':qsha,'context_raw_sha256':digest(previous),'epoch_sha256':t.sha(q[t.FIELD]),'native_base_sha256':r.sha256_bytes(r.canonical_json(history.base(q))),'readonly_receipt':ref(actual),'source_code_hashes':prev['source_code_hashes'],'live_code_hashes':prev['live_code_hashes'],'current_post_hashes':prev['current_post_hashes'],'mutation_authority':False}
    hr=save(HERE/'R268-RESTORE-FAILED-HISTORY-V2.json',h)
    refs={'queue_archive':ref(p),'previous_context':ref(previous),'readonly_receipt':ref(actual),'history_acceptance':hr}
    t.validate_archive(r,PROJECT,refs)
    out=save(HERE/'R268-RESTORE-FAILED-PREDECESSOR.json',refs);print(json.dumps({'failed_history_validated':True,'predecessor':out}))

if __name__=='__main__':main()
