from execute_upgraded_current_v6 import *

def main():
    review=json.loads((HERE/'PRIMARY-FIXED6-V2-REVIEW.json').read_bytes());assert review['status']=='scope_pass'
    q=json.loads(QUEUE.read_bytes());sys.path.insert(0,str(PROJECT/PREFIX/'scripts'))
    import task_queue as r
    import postbuild_terminal_partial as t
    t.complete(q)
    vcpath=OBS/'ROOT-CURRENT-REFRESH-VERIFY-CONTEXT-V2.json';vc=json.loads(vcpath.read_bytes())
    ref=lambda p:{'relative_path':str(p.relative_to(PROJECT)),'sha256':digest(p)}
    rows=[]
    for task in t.TASKS:
        files=list(Path(vc['evidence_directory']).glob(task+'-*.COMMAND.json'));assert len(files)==1
        command=json.loads(files[0].read_bytes());assert command['exit_code']==0
        rows.append({'task_id':task,'command':ref(files[0])})
    refs={'build':ref(HERE/'NEW-CURRENT-ACCEPTANCE-V6.json'),'build_command':ref(HERE/'ACTUAL-UPGRADE-BUILD/COMMAND.json'),'fixed_six':rows}
    acceptance={'schema_version':'paishu/root-postbuild-current-seven-acceptance-v1','decision':'accepted','queue_id':q['queue_id'],'epoch_sha256':t.sha(q[t.FIELD]),'context_sha256':q[t.FIELD]['context_sha256'],'source_code_hashes':vc['source_code_hashes'],'current_post_hashes':vc['current_post_hashes'],**refs,'scope':'Current-internal-build-plus-fixed-six','global_accepted':False,'raw_memory_parity':False}
    refs['independent_acceptance']=save(HERE/'CURRENT-SEVEN-ACCEPTANCE-V6.json',acceptance)
    closeout=OBS/'ROOT-TERMINAL-20261007-INDEPENDENT-CLOSEOUT-ACCEPTANCE.json'
    assert digest(closeout)=='9968d87c8e7e9c109f6b468be91a3631fe6b8007a3508a72ecfd6a8fb22952ee'
    refs['closeout']=ref(closeout)
    os.environ.update(vc['caller_environment_bindings']);r.V8_ROOT_PROFILE_CONTEXT=copy.deepcopy(vc['root_profile_context'])
    from postbuild_resume_bridge import NativeBridge
    bridge=NativeBridge(r,vc,readonly_inspection=True);t.validate_actual_seven(bridge,q,refs)
    a=r.current_profile_memory_snapshot(q);b=r.current_profile_memory_snapshot(q);assert a==b
    pair={side:save(HERE/('TERMINAL-V2-MEMORY-'+side.upper()+'.json'),snap) for side,snap in [('before',a),('after',b)]}
    req=json.loads((HERE/'CONTINUE-LIFECYCLE-REQUEST-V2.json').read_bytes())
    req.update(operation='terminal-partial',predecessor=json.loads((HERE/'FIXED6-V2-COMPLETED-PREDECESSOR.json').read_bytes()),fresh_pair=pair,acceptance=refs,new_evidence_directory=vc['evidence_directory'])
    req['final_names']={k:v.replace('REFRESH-CONTINUE','REFRESH-TERMINAL').replace('REFRESH-VERIFY','REFRESH-TERMINAL-VERIFY') for k,v in req['final_names'].items()}
    rr=save(HERE/'TERMINAL-LIFECYCLE-REQUEST-V2.json',req)
    argv=[PYTHON,'-B',str(PROJECT/PREFIX/'scripts/prepare_source_upgrade_draft.py'),'--lifecycle-request',str(PROJECT/rr['relative_path']),'--lifecycle-request-sha256',rr['sha256'],'--output-directory',str(OBS/'ROOT-CURRENT-REFRESH-TERMINAL-DRAFTS-V2')]
    cp=subprocess.run(argv,cwd=PROJECT,capture_output=True)
    save(HERE/'TERMINAL-DRAFT-V2-ACTUAL.json',{'argv':argv,'exit_code':cp.returncode,'stdout':cp.stdout.decode(),'stderr':cp.stderr.decode()})
    assert cp.returncode==0,cp.stderr.decode()
    print(json.dumps({'actual_seven_validated':True,'request':rr}))

if __name__=='__main__':main()
