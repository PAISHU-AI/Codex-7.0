from pathlib import Path
import importlib.util, json, hashlib, ast, subprocess, sys, os
from unittest.mock import patch

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[5]
spec=importlib.util.spec_from_file_location('fixture_source',BASE/'candidate/tests/test_agent_asset_create_promotion.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
plan=json.loads((BASE/'ROOT-FROZEN-SPEC.json').read_text())

def rebind(f):
    m=s.m
    for row in f.b['artifacts'].values():row['sha256']=m.sha(Path(row['path']).read_bytes())
    f.bundle.write_bytes(m.packed(f.b));f.bsha=m.sha(f.bundle.read_bytes());f.a['bundle_sha256']=f.bsha
    for name in ['root_frozen_spec','independent_evaluation','root_provenance']:f.a[name+'_sha256']=f.b['artifacts'][name]['sha256']
    f.auth.write_bytes(m.packed(f.a));f.asha=m.sha(f.auth.read_bytes())

def change_artifact(f,name,fn):
    p=Path(f.b['artifacts'][name]['path']);v=json.loads(p.read_text());fn(v);p.write_bytes(s.m.packed(v));rebind(f)

def rejected(f,fn=None):
    before={str(p):p.read_bytes() for p in f.agent.rglob('*') if p.is_file() and not p.is_symlink()}
    try:r=(fn or f.run_command)();ok=r.get('ok') is False
    except (ValueError,OSError,KeyError,TypeError):ok=True
    after={str(p):p.read_bytes() for p in f.agent.rglob('*') if p.is_file() and not p.is_symlink()}
    assert ok and before==after and not f.receipt.exists()

def run_case(name,f):
    m=s.m;targets=[Path(r['target_path']) for r in f.b['targets']]
    if name in ['valid_missing_three_files','verify_created_exact_files','forged_review_history_not_required_or_accepted']:
        assert f.run_command()['ok'];assert f.run_command('create-verify')['ok']
        for r in f.b['targets']:assert hashlib.sha256(Path(r['target_path']).read_bytes()).hexdigest()==r['source_sha256']
        if name=='forged_review_history_not_required_or_accepted':
            change_artifact(f,'independent_evaluation',lambda v:v.update(review_round='R4',rejection_record='invented'))
            try:f.run_command('create-verify');raise AssertionError('forged legacy history accepted')
            except ValueError:pass
    elif name=='inspect_zero_writes':
        before={str(p):p.read_bytes() for p in f.root.rglob('*') if p.is_file()};assert f.run_command('create-inspect')['ok'];assert before=={str(p):p.read_bytes() for p in f.root.rglob('*') if p.is_file()}
    elif name.startswith('existing_') and name!='existing_receipt_refused':
        targets[-1 if 'last' in name else 0].write_bytes(b'owner');rejected(f)
    elif name=='leaf_symlink':targets[0].symlink_to('missing');rejected(f)
    elif name=='ancestor_symlink':
        p=targets[0].parent;p.rename(p.with_name('original'));p.symlink_to('original');rejected(f)
    elif name=='source_hardlink':
        p=Path(f.b['targets'][0]['source_path']);(f.tx/'alias').hardlink_to(p);rejected(f)
    elif name=='target_parent_alias':
        f.b['portable_agent_root']=str(f.root/'elsewhere');rebind(f);rejected(f)
    elif name in ['path_escape','memory_or_current_target']:
        f.b['targets'][0]['target_path']=str(f.root/('outside.py' if name=='path_escape' else 'portable-runtime/.codex/memories/MEMORY.md'));rebind(f);rejected(f)
    elif name in ['duplicate_target','case_unicode_alias']:
        f.b['targets'][1]['relative_target']=f.b['targets'][0]['relative_target'] if name=='duplicate_target' else f.b['targets'][1]['relative_target'].upper();rebind(f);rejected(f)
    elif name=='source_hash_drift':Path(f.b['targets'][0]['source_path']).write_bytes(b'changed');rejected(f)
    elif name=='candidate_manifest_drift':Path(f.b['artifacts']['candidate_manifest']['path']).write_bytes(b'{}');rejected(f)
    elif name=='eval_failed':change_artifact(f,'independent_evaluation',lambda v:v.update(passed=False));rejected(f)
    elif name=='evaluation_not_frozen':change_artifact(f,'root_frozen_spec',lambda v:v.update(frozen_at='2999-01-01T00:00:00+00:00'));rejected(f)
    elif name=='missing_external_authorization':rejected(f,lambda:m.run('create-apply',str(f.root),str(f.bundle),f.bsha))
    elif name in ['authorization_wrong_bundle','authorization_expired','authorization_wrong_actor_or_action','extra_authority_flag']:
        key,value={'authorization_wrong_bundle':('bundle_sha256','0'*64),'authorization_expired':('expires_at','2001-01-01T00:00:00+00:00'),'authorization_wrong_actor_or_action':('action_class','A2'),'extra_authority_flag':('live_authorized',True)}[name];f.a[key]=value;f.auth.write_bytes(m.packed(f.a));f.asha=m.sha(f.auth.read_bytes());rejected(f)
    elif name in ['wrong_dispatcher_hash','wrong_executor_hash']:
        role='dispatcher' if 'dispatcher' in name else 'executor';Path(f.b[role]['path']).write_bytes(b'changed');rejected(f)
    elif name=='receipt_overlaps_input':
        f.receipt=f.bundle;f.a['receipt_path']=str(f.receipt);f.auth.write_bytes(m.packed(f.a));f.asha=m.sha(f.auth.read_bytes())
        try:f.run_command();raise AssertionError('accepted overlap')
        except ValueError:pass
    elif name=='existing_receipt_refused':
        f.receipt.write_bytes(b'prior')
        try:f.run_command();raise AssertionError('accepted existing receipt')
        except ValueError:pass
        assert f.receipt.read_bytes()==b'prior' and not any(p.exists() for p in targets)
    elif name in ['race_target_appears_no_overwrite','parent_swapped_refuse','source_changes_before_publish','post_publish_fault_honest_partial','third_party_replacement_never_removed']:
        original=m.os.link;calls=0
        def link(*args,**kwargs):
            nonlocal calls
            calls+=1
            if name=='race_target_appears_no_overwrite' and calls==1:
                fd=os.open(args[1],os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600,dir_fd=kwargs['dst_dir_fd']);os.write(fd,b'third-party');os.close(fd)
            if name=='parent_swapped_refuse' and calls==1:
                parent=targets[0].parent;parent.rename(parent.with_name('moved'));parent.mkdir()
            if name=='source_changes_before_publish' and calls==1:Path(f.b['targets'][0]['source_path']).write_bytes(b'changed-after-preflight')
            if name in ['post_publish_fault_honest_partial','third_party_replacement_never_removed'] and calls==2:
                if name=='third_party_replacement_never_removed':targets[0].unlink();targets[0].write_bytes(b'third-party')
                raise OSError('injected failure')
            return original(*args,**kwargs)
        with patch.object(m.os,'link',link):r=f.run_command()
        assert not r['ok'] and r['targets_removed']==0
        if name in ['race_target_appears_no_overwrite','third_party_replacement_never_removed']:assert targets[0].read_bytes()==b'third-party'
        if name=='post_publish_fault_honest_partial':assert r['state']=='FAILED_MANUAL_CHECK' and len(r['created'])==1
    elif name=='replay_never_overwrites':
        assert f.run_command()['ok'];before=f.receipt.read_bytes()
        try:f.run_command();raise AssertionError('replay allowed')
        except ValueError:pass
        assert before==f.receipt.read_bytes()
    elif name in ['old_v1_behavior_unchanged','old_r4_validation_unchanged']:
        old=ast.parse((BASE/'ROOT-LEGACY-PROMOTER-RECONSTRUCTED.py').read_text());new=ast.parse((BASE/'candidate/scripts/apply_agent_evolution_promotion.py').read_text());lookup={n.name:n for n in new.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        for node in old.body:
            if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name not in {'build_parser','main'}:assert ast.dump(node)==ast.dump(lookup[node.name])
    elif name=='legacy_cli_still_available':
        r=subprocess.run([sys.executable,'-B',str(f.root/'scripts/apply_agent_evolution_promotion.py'),'--help'],capture_output=True);assert r.returncode==0
        for token in [b'prepare',b'inspect',b'apply',b'recover',b'verify',b'finalize']:assert token in r.stdout
    else:raise AssertionError('unimplemented case '+name)

results=[]
for case in plan['cases']:
    f=s.CreateTests('test_positive_verify');f.setUp()
    try:run_case(case['id'],f);results.append({'id':case['id'],'passed':True})
    except BaseException as e:results.append({'id':case['id'],'passed':False,'error':type(e).__name__+': '+str(e)})
    finally:f.doCleanups()
payload={'schema':'root-create-only-independent-results-v1','candidate_sha256':hashlib.sha256((BASE/'candidate/scripts/agent_asset_create_promotion.py').read_bytes()).hexdigest(),'cases':results,'passed':all(x['passed'] for x in results),'total':len(results)}
(BASE/'ROOT-INDEPENDENT-RESULTS.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps(payload,indent=2));raise SystemExit(not payload['passed'])
