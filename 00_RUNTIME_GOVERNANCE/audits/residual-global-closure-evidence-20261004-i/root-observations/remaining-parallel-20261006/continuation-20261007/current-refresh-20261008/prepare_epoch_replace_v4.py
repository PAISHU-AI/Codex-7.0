from execute_upgraded_current_v6 import *

def main():
    assert json.loads(QUEUE.read_bytes())['revision']==274
    suite=json.loads((HERE/'CONSUMER-VALIDATOR-FULL-V5-ACTUAL.json').read_bytes());assert suite['exit_code']==0 and json.loads(suite['stdout'])['ok']
    physical=HERE/'PRIMARY-CURRENT-PHYSICAL-REVIEW-V8.json'
    assert physical.is_file()
    freshness=HERE/'INDEPENDENT-CURRENT-FRESHNESS-V8.json'
    f=json.loads(freshness.read_bytes());assert f['exit_code']==0 and json.loads(f['stdout'])['ok']
    command=HERE/'ACTUAL-FAILED-EPOCH-UPGRADE-BUILD/COMMAND.json';b=json.loads(command.read_bytes())
    assert b['outcome']=='SUCCEEDED' and b['exit_code']==0
    for p,h in b['current_post_hashes'].items():assert digest(Path(p))==h
    refresh=json.loads((OBS/'ROOT-CURRENT-REFRESH-20261008-CONTEXT-V8.json').read_bytes())
    acceptance=json.loads((HERE/'NEW-CURRENT-ACCEPTANCE.json').read_bytes())
    acceptance.update(actual_build_command_sha256=digest(command),current_post_hashes=b['current_post_hashes'],source_epoch_hashes=refresh['source_code_hashes'])
    result=acceptance['actual_build_result'];settle=result['current_build_settlement_receipt']
    settle.update(current_pre_hashes=b['current_pre_hashes'],current_post_hashes=b['current_post_hashes'],target_realpaths=sorted(b['current_post_hashes']))
    result['evidence_refs']=[str(p.relative_to(PROJECT))+'#sha256:'+digest(p) for p in (command,freshness,physical,HERE/'CONSUMER-VALIDATOR-FULL-V5-ACTUAL.json')]
    ar=save(HERE/'NEW-CURRENT-ACCEPTANCE-V8.json',acceptance)
    sys.path.insert(0,str(PROJECT/PREFIX/'scripts'))
    import task_queue as r
    q=json.loads(QUEUE.read_bytes());before=r.current_profile_memory_snapshot(q);after=r.current_profile_memory_snapshot(q)
    assert before==after and not after['raw_memory_parity']
    pair={s:save(HERE/('POSTBUILD-CONTINUE-V4-MEMORY-'+s.upper()+'.json'),v) for s,v in [('before',before),('after',after)]}
    pr=save(HERE/'POSTBUILD-ROOT-PROFILE-CONTEXT-V8.json',refresh['root_profile_context'])
    request=json.loads((HERE/'CONTINUE-LIFECYCLE-REQUEST.json').read_bytes())
    request.update(operation='completed-epoch-replace',predecessor=json.loads((HERE/'R274-FAILED-EPOCH-UPGRADED-PREDECESSOR.json').read_bytes()),new_current_acceptance=ar,new_root_profile_context=pr,fresh_pair=pair,new_evidence_directory=str(OBS/'current-refresh-fixed6-v4-20261008'))
    Path(request['new_evidence_directory']).mkdir(mode=0o700)
    request['final_names']={k:v.replace('.json','-V4.json') for k,v in request['final_names'].items()}
    rr=save(HERE/'CONTINUE-LIFECYCLE-REQUEST-V4.json',request)
    argv=[PYTHON,'-B',str(PROJECT/PREFIX/'scripts/prepare_source_upgrade_draft.py'),'--lifecycle-request',str(PROJECT/rr['relative_path']),'--lifecycle-request-sha256',rr['sha256'],'--output-directory',str(OBS/'ROOT-CURRENT-REFRESH-CONTINUE-DRAFTS-V4')]
    cp=subprocess.run(argv,cwd=PROJECT,capture_output=True)
    save(HERE/'CONTINUE-DRAFT-V4-ACTUAL.json',{'argv':argv,'exit_code':cp.returncode,'stdout':cp.stdout.decode(),'stderr':cp.stderr.decode()})
    assert cp.returncode==0,cp.stderr.decode()
    print(cp.stdout.decode());print(json.dumps({'acceptance':ar,'request':rr}))

if __name__=='__main__':main()
