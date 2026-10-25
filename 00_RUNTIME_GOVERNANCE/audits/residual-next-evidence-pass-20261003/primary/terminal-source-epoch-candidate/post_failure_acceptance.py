#!/usr/bin/env python3
"""Read-only evidence inspection and exclusive independent acceptance receipts.
The externally supplied binding digest is the trust anchor, not this program.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import stat

ROLES = {'queue','engine','promoter','release','harness','execution','stdout','stderr','g09','g09_helper','g09_raw','spec'}
RESIDUALS = ['native_release_failed','raw_memory_divergence','actor_attribution_unknown','g09_original_audit_failed','report_only_residue','implicit_routing_manual_check','provider_execution_unverified','whole_memory_acceptance_unverified']
SEMANTICS = dict(native_queue_state='PARTIAL', native_release_status='FAILED', independent_acceptance='accepted_with_residuals', whole_system_all_green=False, queue_mutation=False, runtime_mutation=False, host_memory_mutation=False, provider_calls=False)
BINDING_KEYS = {'schema','project_root','request_id','issued_at','expires_at','output_path','dependencies','current_targets','source_snapshot','approved_harness_changes','attestation'}
ATTEST_KEYS = {'schema','request_id','project_root','reviewed_bindings','current_targets_sha256','source_snapshot_sha256','harness_changes_sha256','observed_and_reviewed','approved','cryptographic_identity_authenticated','trust_basis','actor','residuals'}

def require(ok, code):
    if not ok:
        raise ValueError(code)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()

def pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, 'duplicate_json_key')
        result[key] = value
    return result

def decode(data):
    return json.loads(data, object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite_json')))

def strict_keys(value, keys):
    require(isinstance(value, dict) and set(value) == keys, 'unexpected_fields')

def safe_path(value, root, exists=True):
    require(isinstance(value, str) and '\x00' not in value, 'invalid_path')
    p = Path(value)
    require(p.is_absolute() and str(p) == value and '..' not in p.parts, 'noncanonical_path')
    require(p == root or root in p.parents, 'path_outside_project')
    for part in [p, *p.parents]:
        if part.exists() or part.is_symlink():
            require(not part.is_symlink(), 'symlink_rejected')
    if exists:
        st = p.stat()
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, 'nonregular_or_hardlink')
    else:
        require(p.parent.is_dir(), 'missing_output_parent')
    return p

def read_file(p):
    fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'file_alias')
        with os.fdopen(fd, 'rb', closefd=False) as f:
            data = f.read()
        after = os.fstat(fd)
        require((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns) == (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns), 'concurrent_change')
        require((p.stat().st_dev,p.stat().st_ino) == (after.st_dev,after.st_ino), 'path_replaced')
        return data
    finally:
        os.close(fd)

def entry(row, root):
    strict_keys(row, {'path','sha256'})
    require(isinstance(row['sha256'], str) and re.fullmatch('[0-9a-f]{64}', row['sha256']), 'invalid_digest')
    p = safe_path(row['path'], root)
    data = read_file(p)
    require(digest(data) == row['sha256'], 'dependency_changed')
    return data

def entries(rows, root):
    require(isinstance(rows, list) and rows, 'empty_inventory')
    require(len({r['path'] for r in rows}) == len(rows), 'duplicate_inventory_path')
    return {r['path']:entry(r, root) for r in rows}

def timestamp(value):
    t = dt.datetime.fromisoformat(value)
    require(t.tzinfo is not None, 'naive_time')
    return t

def verify_current(rows, root):
    files = entries(rows, root)
    surface = root / '输出/资产包工作区/Current'
    require(len(rows) == 6 and all(Path(p).parent == surface for p in files), 'exact_six_required')
    names = {Path(p).name for p in files}
    require(names=={'PAISHU-Codex-Current.zip','PAISHU-Codex-Current.system-prompt-runtime.txt','PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt','PAISHU-Codex-Current.install.sh.SHA256.txt','PAISHU-Codex-Current.install.sh','PAISHU-Codex-Current.SHA256.txt'},'exact_target_names')
    checksums = [p for p in files if p.endswith('.SHA256.txt')]
    require(len(checksums) == 3, 'three_sidecars_required')
    covered = set()
    for p in checksums:
        line = files[p].decode().strip()
        match = re.fullmatch(r'([0-9a-f]{64})\s+\*?([^/\\\n]+)', line)
        require(match is not None, 'invalid_sidecar')
        target = str(surface / match[2])
        require(target in files and digest(files[target]) == match[1], 'sidecar_mismatch')
        covered.add(target)
    require(len(covered) == 3, 'duplicate_sidecar_target')
    return files

def inspect(root, binding_path, expected_sha):
    root = Path(root)
    require(root.is_absolute() and not root.is_symlink() and str(root.resolve()) == str(root), 'project_root_invalid')
    bp = safe_path(binding_path, root)
    raw = read_file(bp)
    require(digest(raw) == expected_sha, 'untrusted_binding')
    b = decode(raw); strict_keys(b, BINDING_KEYS)
    require(b['schema'] == 'post-failure-acceptance-binding-v1' and b['project_root'] == str(root), 'binding_scope')
    require(isinstance(b['request_id'], str) and re.fullmatch('[a-zA-Z0-9_-]{8,100}', b['request_id']), 'request_id')
    require(timestamp(b['issued_at']) <= dt.datetime.now(dt.timezone.utc) < timestamp(b['expires_at']), 'request_expired_or_future')
    strict_keys(b['dependencies'], ROLES)
    deps = {k:entry(v,root) for k,v in b['dependencies'].items()}
    require(len({v['path'] for v in b['dependencies'].values()})==len(ROLES),'dependency_alias')
    spec=decode(deps['spec'])
    require(spec['schema']=='root-post-failure-interface-evaluation-freeze-v1','spec_schema')
    for role,row in spec['bindings'].items():
        if role!='zip': require(b['dependencies'][role]==row,'frozen_dependency_changed')
    current = verify_current(b['current_targets'], root)
    sources = entries(b['source_snapshot'],root)
    require(all(b['dependencies'][k]['path'] in sources for k in ['engine','promoter','release','g09_helper']),'source_snapshot_incomplete')
    require(any(r==spec['bindings']['zip'] for r in b['current_targets']),'frozen_zip_changed')
    att = decode(entry(b['attestation'],root)); strict_keys(att,ATTEST_KEYS)
    require(att['schema']=='root-post-failure-provenance-v1' and att['request_id']==b['request_id'] and att['project_root']==str(root), 'attestation_scope')
    require(att['approved'] is True and att['observed_and_reviewed'] is True and att['cryptographic_identity_authenticated'] is False and att['trust_basis']=='parent-reviewed-local-artifacts' and att['actor']=='root-rule-governor','root_attestation_required')
    require(att['reviewed_bindings']=={k:v['sha256'] for k,v in b['dependencies'].items()}, 'attested_dependencies_mismatch')
    for field, source in [('current_targets_sha256','current_targets'),('source_snapshot_sha256','source_snapshot'),('harness_changes_sha256','approved_harness_changes')]:
        require(att[field]==digest(canonical(b[source])), 'attested_inventory_mismatch')
    require(att['residuals']==RESIDUALS, 'residuals_missing')
    q = decode(deps['queue']); release=q['tasks']['VERIFY-RELEASE']
    require(q['project_root']==str(root) and q['revision']==178 and q['state']=='PARTIAL' and q['current_stage']=='CLOSEOUT' and q['target_mode']=='REMEDIATE','queue_scope')
    require(release['status']=='FAILED' and release['result']['outcome']=='FAILED' and release['attempts']==1 and release['command_evidence']['exit_code']==1,'failed_result_required')
    require(all(t.get('lease') is None and t['status']!='RUNNING' for t in q['tasks'].values()),'active_lease')
    for name in ['VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RUNTIME-PARITY','VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-POST-FRESH-MEMORY-SETTLEMENT']:
        require(q['tasks'][name]['status']=='SUCCEEDED','prerequisite_failed')
    changes=b['approved_harness_changes']; require(isinstance(changes,list) and len(changes)==6,'six_transforms_required')
    transformed=deps['release'].decode()
    for change in changes:
        strict_keys(change,{'old','new'})
        require(change['old'] and change['new'] and transformed.count(change['old'])==1,'ambiguous_transform')
        transformed=transformed.replace(change['old'],change['new'],1)
    require(transformed.encode()==deps['harness'],'harness_unapproved_changes')
    execution=decode(deps['execution'])
    require(type(execution['exit_code']) is int and execution['exit_code']==0 and execution['queue_mutation'] is False and execution['runtime_mutation'] is False,'execution_failed')
    require(timestamp(execution['started_at'])<=timestamp(execution['completed_at'])<=timestamp(b['issued_at']),'execution_time')
    for name in ['harness','stdout','stderr']:
        require(execution[name+'_sha256']==digest(deps[name]),'execution_hash_mismatch')
    stdout=deps['stdout'].decode(); parsed=[decode(l) for l in stdout.splitlines() if l.startswith('{')]
    profile=[p['current_profile_release'] for p in parsed if 'current_profile_release' in p]
    require(len(profile)==1,'profile_missing'); p=profile[0]
    require(p['actor_attribution']=='unknown' and p['raw_memory_parity'] is False and next(x for x in parsed if 'current_profile_release' in x)['raw_audit_ok'] is False and p['memory_mutation_authority'] is False,'raw_evidence_relabelled')
    zip_sha=digest(current[str(root/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip')])
    require(p['package']['zip_sha256']==zip_sha and p['queue_id']==q['queue_id'],'profile_binding')
    require(stdout.rstrip().endswith('independent post-failure Current-profile acceptance checks passed; native Queue release remains FAILED and raw memory divergence is reported separately.'),'completion_missing')
    require('package_excluded_ds_store_gate=blocked error_code=RESIDUE_NOT_DS_STORE' in stdout,'residue_hidden')
    g=decode(deps['g09']); audit=decode(deps['g09_raw'])
    require(g['original_audit_ok'] is False and g['original_audit_exit']==1 and g['runtime_mutation'] is False,'g09_relabelled')
    require(audit['ok'] is False and audit['error_count']==1 and audit['warning_count']==0 and audit['findings']==[dict(severity='error',id=g['evidence_id'],source=g['source'],error='source hash mismatch')],'g09_findings_changed')
    for path,sha in g['bindings'].items(): entry(dict(path=path,sha256=sha),root)
    require(digest(read_file(safe_path(str(root/g['source']),root)))==g['new_source_sha256'],'g09_posthash')
    gs=[x for x in parsed if 'g09_supplement_accepted' in x]
    require(len(gs)==1 and gs[0]==dict(g09_supplement_accepted=True,original_audit_ok=False,original_audit_exit=1,raw_sha256=digest(deps['g09_raw']),supplement_sha256=digest(deps['g09'])),'g09_stdout_mismatch')
    output=safe_path(b['output_path'],root,False)
    receipt_root=root/'00_RUNTIME_GOVERNANCE/audits'
    require(receipt_root in output.parents and output.suffix=='.json','receipt_root_required')
    inputs={str(bp),b['attestation']['path'],*sources,*current,*[v['path'] for v in b['dependencies'].values()],*g['bindings']}
    require(str(output) not in inputs,'output_overlaps_input')
    result=dict(schema='post-failure-acceptance-receipt-v1',request_id=b['request_id'],binding_sha256=expected_sha,project_root=str(root),output_path=str(output),residuals=RESIDUALS,**SEMANTICS)
    return b,result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=['inspect','accept','validate'])
    for flag in ['project-root','binding','binding-sha256']: parser.add_argument('--'+flag,required=True)
    parser.add_argument('--output');parser.add_argument('--receipt')
    args=parser.parse_args()
    try:
        b,result=inspect(args.project_root,args.binding,args.binding_sha256)
        if args.command=='accept':
            require(args.output==b['output_path'] and args.receipt is None,'output_scope')
            # Recheck all inputs immediately before exclusive receipt creation.
            require(inspect(args.project_root,args.binding,args.binding_sha256)[1]==result,'prewrite_drift')
            directory=os.open(str(Path(args.output).parent),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            created=False
            try:
                accepted_now=dt.datetime.now(dt.timezone.utc)
                require(timestamp(b['issued_at'])<=accepted_now<timestamp(b['expires_at']),'request_expired_before_write')
                fd=os.open(Path(args.output).name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=directory)
                created=True
                own=os.fstat(fd)
                result['accepted_at']=accepted_now.isoformat()
                with os.fdopen(fd,'wb') as stream:
                    stream.write(canonical(result)+b'\n');stream.flush();os.fsync(stream.fileno())
                os.fsync(directory)
            except BaseException:
                if created:
                    try:
                        actual=os.stat(Path(args.output).name,dir_fd=directory,follow_symlinks=False)
                        if (actual.st_dev,actual.st_ino)==(own.st_dev,own.st_ino):
                            os.unlink(Path(args.output).name,dir_fd=directory)
                    except FileNotFoundError:
                        pass
                raise
            finally:
                os.close(directory)
        elif args.command=='validate':
            require(args.receipt==b['output_path'] and args.output is None,'receipt_scope')
            p=safe_path(args.receipt,Path(args.project_root))
            receipt=decode(read_file(p))
            strict_keys(receipt,set(result)|{'accepted_at'})
            accepted=timestamp(receipt['accepted_at'])
            require(timestamp(b['issued_at'])<=accepted<timestamp(b['expires_at']) and accepted<=dt.datetime.now(dt.timezone.utc),'receipt_time_invalid')
            result['accepted_at']=receipt['accepted_at']
            require(stat.S_IMODE(p.stat().st_mode)==0o600 and canonical(receipt)==canonical(result),'receipt_invalid')
        else:
            require(args.output is None and args.receipt is None,'unexpected_output')
            result['independent_acceptance']='eligible_with_residuals'
            result['schema']='post-failure-acceptance-inspection-v1'
        print(json.dumps(result,sort_keys=True))
        return 0
    except (ValueError,OSError,KeyError,TypeError,UnicodeError) as exc:
        print(json.dumps({'ok':False,'error_class':type(exc).__name__,'error_code':'ACCEPTANCE_REJECTED'}))
        return 1

if __name__=='__main__':
    raise SystemExit(main())
