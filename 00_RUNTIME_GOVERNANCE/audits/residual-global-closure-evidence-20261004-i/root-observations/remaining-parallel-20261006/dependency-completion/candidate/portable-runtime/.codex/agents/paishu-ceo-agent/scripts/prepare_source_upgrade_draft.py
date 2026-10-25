"""Read exact state; emit unauthorized drafts. No runtime/Queue mutations."""
import argparse, copy, hashlib, json, os
from pathlib import Path

def digest(raw):return hashlib.sha256(raw).hexdigest()
def packed(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(value):return digest(packed(value))
def delta(old,new):
    out={}
    for side in ('portable_entries','live_entries'):
        a={x['path']:x for x in old[side]};b={x['path']:x for x in new[side]}
        out[side]=[{'path':k,'before':a.get(k),'after':b.get(k)} for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)]
    return out
def need(ok,message):
    if not ok:raise ValueError(message)
def read(path,expected):
    p=Path(path);need(p.is_absolute() and p.resolve()==p and not any(q.is_symlink() for q in (p,*p.parents)),'unsafe path')
    raw=p.read_bytes();need(digest(raw)==expected,'input SHA drift');return json.loads(raw)
def main():
    a=argparse.ArgumentParser()
    for arg in ('previous-context','previous-context-sha256','queue-sha256','new-profile-context','new-profile-context-sha256','new-current-acceptance','new-current-acceptance-sha256','output-directory','final-context-name','final-migration-proof-name','final-root-authorization-name','fresh-memory-before','fresh-memory-before-sha256','fresh-memory-after','fresh-memory-after-sha256','new-evidence-directory'):a.add_argument('--'+arg,required=True)
    a.add_argument('--queue-revision',required=True,type=int);args=a.parse_args()
    previous=read(args.previous_context,args.previous_context_sha256);project=Path(previous['project_root']);qp=Path(previous['queue_path'])
    q=read(qp,args.queue_sha256);need(q['revision']==args.queue_revision,'Queue revision drift')
    epoch=q['postbuild_resume'];need('source_upgrade_parent' not in epoch,'one upgrade only')
    need(epoch['native_frame']['active_attempt'] is None and all(t.get('lease') is None for t in q['tasks'].values()),'active lease')
    need(epoch['context_sha256']==sha(previous) and len(epoch['attempts'])==6 and all(t['status']=='SUCCEEDED' for t in epoch['attempts']),'complete previous context required')
    profile=read(args.new_profile_context,args.new_profile_context_sha256)
    need(set(profile)=={'project_root','queue_id','envelope_relative_path','envelope_sha256'} and profile['project_root']==str(project) and profile['queue_id']==q['queue_id'],'new profile context binding')
    build=read(args.new_current_acceptance,args.new_current_acceptance_sha256)
    need(build['schema_version']=='paishu/root-postbuild-new-current-evidence-v1' and build['decision']=='accepted' and build['queue_id']==q['queue_id'] and build['no_source_or_memory_write'] is True,'independent accepted actual new build required')
    need(build['actual_build_result']['task_id']=='VERIFY-BUILD-CURRENT-PACKAGE' and build['actual_build_result']['outcome']=='SUCCEEDED' and build['actual_build_result']['runtime_mutation'] is True,'actual new build result required')
    out=Path(args.output_directory);need(out.is_absolute() and out.resolve()==out and out.parent.name=='root-observations' and out.is_relative_to(project/'00_RUNTIME_GOVERNANCE/audits'),'draft output scope')
    need(not out.exists(),'output collision');out.mkdir(mode=0o700)
    final=out.parent
    for name in (args.final_context_name,args.final_migration_proof_name,args.final_root_authorization_name):need(Path(name).name==name and name.endswith('.json'),'final name invalid')
    fresh_before=read(args.fresh_memory_before,args.fresh_memory_before_sha256)
    fresh_after=read(args.fresh_memory_after,args.fresh_memory_after_sha256)
    need(fresh_before==fresh_after,'fresh memory pair unstable')
    need(fresh_after['portable_entries']==epoch['settlement']['after']['portable_entries'],'Canonical memory drift')
    evidence=Path(args.new_evidence_directory)
    need(evidence.is_absolute() and evidence.resolve()==evidence and evidence.is_dir()
         and evidence.is_relative_to(project/'00_RUNTIME_GOVERNANCE/audits')
         and str(evidence)!=previous['evidence_directory'],'new independent evidence directory required')
    pair_refs={}
    for side,path,digest_value in [('before',args.fresh_memory_before,args.fresh_memory_before_sha256),
                                   ('after',args.fresh_memory_after,args.fresh_memory_after_sha256)]:
        relative=Path(path).relative_to(project).as_posix()
        need(relative.startswith('00_RUNTIME_GOVERNANCE/audits/') and '/root-observations/' in relative,'fresh pair Root path')
        pair_refs[side]={'relative_path':relative,'sha256':digest_value}
    change=delta(epoch['settlement']['after'],fresh_after)
    memory_binding={'old_snapshot_sha256':sha(epoch['settlement']['after']),'new_snapshot_sha256':sha(fresh_after),
        'stable_pair_sha256':sha({'before':fresh_before,'after':fresh_after}),'metadata_delta_sha256':sha(change),
        'observed_metadata_changes':bool(change['portable_entries'] or change['live_entries']),
        'actor_attribution':'unknown','portable_memory_unchanged':True,
        'host_memory_write_authorized':False,'canonical_memory_write_authorized':False,'fresh_pair_evidence':pair_refs}
    context=copy.deepcopy(previous)
    context['evidence_directory']=str(evidence)
    context['new_pair_evidence_refs']=[side+':'+pair_refs[side]['relative_path']+'#sha256:'+pair_refs[side]['sha256'] for side in ('before','after')]

    for key in ('successful_epoch_rebind','source_upgrade_rebind','source_upgrade_parent_sha256','authorization_sha256','caller_dependency_repair','release_source_applicability_repair','previous_epoch_sha256','renewal_revision','renewal_queue_sha256'):context.pop(key,None)
    source=build['source_epoch_hashes'];need(source and source!=previous['source_code_hashes'],'new Source required')
    for relative,expected in source.items():
        need(isinstance(relative,str) and relative.startswith(('scripts/','portable-runtime/.codex/agents/')) and '..' not in Path(relative).parts,'Source scope')
        target=project/relative;need(target.resolve()==target and not any(p.is_symlink() for p in (target,*target.parents)),'Source symlink')
        need(digest(target.read_bytes())==expected,'new Source drift')
    live=Path(previous['live_projection_root']);livepins=copy.deepcopy(previous['live_code_hashes'])
    for relative,binding in livepins.items():
        expected=source[binding['source_relative']];need(digest((live/relative).read_bytes())==expected,'new Live drift');binding['sha256']=expected
    current=build['current_post_hashes'];need(set(current)==set(previous['current_post_hashes']) and current!=previous['current_post_hashes'],'new exact Current6 required')
    for path,expected in current.items():need(digest(Path(path).read_bytes())==expected,'new Current drift')
    context.update(source_code_hashes=source,live_code_hashes=livepins,current_post_hashes=current,
        engine_sha256=digest((project/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py').read_bytes()),
        root_profile_context=profile,root_profile_sha256=profile['envelope_sha256'],source_epoch_changed=True,
        new_build_evidence={'result':build['actual_build_result']},
        new_current_acceptance_relative_path=str(Path(args.new_current_acceptance).relative_to(project)),
        new_current_acceptance_sha256=args.new_current_acceptance_sha256,
        authorization_relative_path=str((final/args.final_root_authorization_name).relative_to(project)),
        authorization_sha256='ROOT-FINALIZE-AUTH-SHA-REQUIRED')
    if previous.get('caller_environment_bindings') is not None:
        envelope=read(project/profile['envelope_relative_path'],profile['envelope_sha256'])
        context['caller_environment_bindings']={'PYTHONPATH':str(project/'scripts'),'PAISHU_CURRENT_PROFILE_QUEUE':str(qp),
            'PAISHU_CURRENT_PROFILE_PROJECT':str(project),'PAISHU_CURRENT_PROFILE_QUEUE_ID':q['queue_id'],
            'PAISHU_CURRENT_PROFILE_ENVELOPE':profile['envelope_relative_path'],'PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256':profile['envelope_sha256'],
            'PAISHU_RIGHTS_SELECTION':str(project/envelope['policy_relative_path']),'PAISHU_RIGHTS_SELECTION_SHA256':envelope['policy_sha256'],
            'PAISHU_RIGHTS_SELECTION_SCOPE':'current-internal-only',
            'PAISHU_PACKAGE_SOURCE_SHA256':digest((project/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json').read_bytes())}
    binding={'previous_context_relative_path':str(Path(args.previous_context).relative_to(project)),
        'previous_context_sha256':args.previous_context_sha256,
        'approval_relative_path':str((final/args.final_migration_proof_name).relative_to(project)),
        'approval_sha256':'ROOT-FINALIZE-MIGRATION-SHA-REQUIRED'}
    context.update(source_upgrade_rebind=binding,source_upgrade_parent_sha256='ROOT-FINALIZE-PARENT-SHA-REQUIRED')
    proof={'schema_version':'paishu/root-postbuild-source-upgrade-rebind-v2','decision':'draft-unapproved',
        'scope':'one-source-upgrade-new-fixed-six','queue_id':q['queue_id'],
        'issued_at':'ROOT-CURRENT-ISSUE-TIME-REQUIRED','expires_at':'ROOT-BOUNDED-EXPIRY-REQUIRED',
        'queue_sha256':args.queue_sha256,'queue_revision':args.queue_revision,'previous_epoch_sha256':sha(epoch),
        'previous_context_sha256':args.previous_context_sha256,'successful_attempts_sha256':sha(epoch['attempts']),
        'failed_history_sha256':sha(epoch['native_frame']['epoch_history']),'new_source_code_hashes':source,
        'new_live_code_hashes':livepins,'new_engine_sha256':context['engine_sha256'],
        'new_root_profile_sha256':profile['envelope_sha256'],'new_current_post_hashes':current,
        'new_caller_environment_sha256':sha(context.get('caller_environment_bindings',{})),
        'new_current_acceptance_sha256':args.new_current_acceptance_sha256,
        'memory_snapshot_rebind':memory_binding,'new_evidence_directory':str(evidence),
        'historical_success_only':True,'new_fixed_six_success_inherited':False,
        'host_memory_write_authorized':False,'source_current_write_authorized':False,'public_distribution_authorized':False}
    instructions={'status':'draft-unapproved','mutation_authority':False,'production_operation_performed':False,
        'finalization':['Root independently accept new Source/Live pins, actual Current build, sealed old success, exact fresh metadata pair and unknown-actor delta',
        'Root fill proof decision approved and current issued/expires; write exact final proof 0600',
        'Set context.source_upgrade_rebind.approval_sha256 to final proof bytes SHA',
        'Set context.source_upgrade_parent_sha256 to sha({schema_version:paishu/postbuild-source-upgrade-parent-v1,epoch:exact Queue.postbuild_resume,**context.source_upgrade_rebind})',
        'Root create fresh auth with exact existing AUTH_SCHEMA fields; context_sha256=sha(context excluding authorization_sha256)',
        'Set context.authorization_sha256 to final auth raw SHA, save final context 0600 with independent caller SHA',
        'Run source-upgrade-rebind with exact Queue revision/SHA; then run all six fixed tasks against newly read Queue CAS'],
        'root_final_context_path':str(final/args.final_context_name),
        'queue_unchanged_sha256':digest(qp.read_bytes())}
    for name,data in [('DRAFT-CONTEXT.json',context),('DRAFT-MIGRATION-PROOF.json',proof),('ROOT-FINALIZATION-INSTRUCTIONS.json',instructions)]:
        p=out/name;p.write_bytes(packed(data));p.chmod(0o600)
    need(digest(qp.read_bytes())==args.queue_sha256,'Queue drift while preparing drafts')
    print(json.dumps({'status':'draft-unapproved','draft_directory':str(out),'queue_write':False,'Source_write':False,'Current_write':False,'Live_write':False,'memory_write':False}))
if __name__=='__main__':main()
