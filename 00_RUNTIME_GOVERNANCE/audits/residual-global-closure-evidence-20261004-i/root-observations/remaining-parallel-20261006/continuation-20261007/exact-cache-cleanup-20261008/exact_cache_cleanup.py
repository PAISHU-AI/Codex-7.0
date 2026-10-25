"""One bounded cache candidate; freeze is read-only, apply needs exact authority.

Direct unlink has a final name/inode TOCTOU window. This tool cannot supply
atomic isolation or certify another process quiescent. Unknown open state blocks.
"""
import argparse
import contextlib
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys
import subprocess
import shutil

OUT = Path(__file__).resolve().parent
PROJECT = OUT.parents[6]
CACHE_PATHS = ('tests/__pycache__',
               'services/paishu-vector-knowledge-service/app/paishu_kb/__pycache__')
ENGINE = PROJECT/'portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py'
PLAN_SCHEMA = 'paishu/exact-cache-plan-v1'
AUTH_SCHEMA = 'paishu/exact-cache-authority-v1'
SCOPE = 'one-time-exact-project-pycache'
RISK = {'accepted': True, 'threat_model': 'non-malicious-same-user',
        'stat_to_unlink_race_accepted': True, 'not_an_atomic_lock': True}
PYC = re.compile(r'^(?P<stem>[A-Za-z_][A-Za-z_0-9]*)\.(?P<tag>cpython-(?:312|314))(?:\.opt-[12])?\.pyc$')


class GuardError(RuntimeError):
    pass


def need(ok, reason):
    if not ok:
        raise GuardError(reason)


def packed(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def sha(value):
    return hashlib.sha256(packed(value)).hexdigest()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def literal(value):
    p = Path(value)
    need(p.is_absolute() and str(p) == value and '..' not in p.parts and
         not any(x in value for x in ('\x00', '*', '?', '[', ']', '$', '~')), 'literal_absolute_path_required')
    return p


def load_engine():
    spec = importlib.util.spec_from_file_location('exact_cache_canonical_helpers', ENGINE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


e = load_engine()


def read(path, *, expected=None, private=False):
    path = literal(str(path))
    opened = e._open_regular_path_nofollow(str(path))
    try:
        before = e._verify_open_regular_binding(opened)
        need(before.st_nlink == 1, 'bound_file_hardlink')
        if private:
            need(stat.S_IMODE(before.st_mode) == 0o600, 'authority_private_0600_required')
        data = bytearray()
        while True:
            part = os.read(opened.descriptor, 1024 * 1024)
            if not part:
                break
            data.extend(part)
            need(len(data) <= 16 * 1024 * 1024, 'bound_file_size_limit')
        after = e._verify_open_regular_binding(opened)
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
             (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns), 'read_binding_drift')
        need(expected is None or digest(data) == expected, 'bound_bytes_sha_drift')
        return bytes(data)
    finally:
        e._close_open_regular(opened)


def document(path, expected, private=False):
    def unique(rows):
        d = {}
        for k, v in rows:
            need(k not in d, 'duplicate_JSON_key')
            d[k] = v
        return d
    return json.loads(read(path, expected=expected, private=private), object_pairs_hook=unique)


def record(path, directory=False):
    opened = (e._open_directory_path_nofollow if directory else e._open_regular_path_nofollow)(str(path))
    try:
        info = (e._verify_open_directory_binding if directory else e._verify_open_regular_binding)(opened)
        need(directory or info.st_nlink == 1, 'cache_or_source_hardlink')
        # Directory link counts may change when this exact plan removes children.
        # Its inode/mode and the full remaining entry set are checked separately.
        row = {'device': info.st_dev, 'inode': info.st_ino, 'mode': info.st_mode}
        if not directory:
            row['nlink'] = info.st_nlink
            raw = read(path)
            final = e._verify_open_regular_binding(opened)
            need((info.st_size, info.st_mtime_ns, info.st_ctime_ns) ==
                 (final.st_size, final.st_mtime_ns, final.st_ctime_ns), 'record_content_drift')
            row.update(size=info.st_size, content_sha256=digest(raw))
        return row
    finally:
        (e._close_open_directory if directory else e._close_open_regular)(opened)


def source_pins():
    paths = [Path(__file__).resolve(), ENGINE]
    paths += sorted(ENGINE.with_name('cleanup_engine_parts').glob('part_*.py'))
    return {str(p): digest(read(p)) for p in paths}


def scoped_root(value):
    root = literal(value)
    need(root.resolve() == root and (root == PROJECT or root.is_relative_to(OUT/'synthetic-fixtures')),
         'outside_frozen_project_or_synthetic_fixture')
    return root


def snapshot(root):
    result = {}
    for relative in CACHE_PATHS:
        cache = root/relative
        with contextlib.ExitStack() as stack:
            opened = e._open_directory_path_nofollow(str(cache))
            stack.callback(e._close_open_directory, opened)
            info = e._verify_open_directory_binding(opened)
            names = sorted(os.listdir(opened.descriptor))
            rows = {name: record(cache/name) for name in names}
            e._verify_open_directory_binding(opened)
            need(names == sorted(os.listdir(opened.descriptor)), 'cache_set_changed_during_snapshot')
            result[relative] = {'directory': {'device': info.st_dev, 'inode': info.st_ino,
                'mode': info.st_mode}, 'entries': rows}
    return result


def freeze(root, proof_path, proof_sha, preflight_path, preflight_sha):
    root = scoped_root(str(root))
    proof = document(proof_path, proof_sha)
    need(isinstance(proof, list), 'regeneration_proof_list_required')
    rows = {row['path']: row for row in proof}
    need(len(rows) == len(proof), 'duplicate_regeneration_target')
    tree = snapshot(root)
    allpaths = sorted(str(Path(cache)/name) for cache, info in tree.items() for name in info['entries'])
    need(set(rows) == set(allpaths), 'regeneration_complete_frozen_set_required')
    files, retained, sources = [], [], {}
    for relative in allpaths:
        row = rows[relative]
        match = PYC.fullmatch(Path(relative).name)
        if row.get('status') == 'hold_unknown_tag':
            need(set(row) == {'path', 'status'} and Path(relative).suffix == '.pyc', 'hold_proof_fields')
            retained.append(relative)
            continue
        need(match is not None, 'unsupported_or_non_pyc_entry')
        need(set(row) == {'path', 'source', 'source_sha256', 'interpreter', 'status', 'exit_code'} and
             row['status'] == 'regeneration_proven' and row['exit_code'] == 0, 'regeneration_not_proven')
        source = Path(relative).parent.parent/(match['stem']+'.py')
        need(row['source'] == str(source) and Path(row['interpreter']).is_absolute(), 'direct_source_binding')
        src = record(root/source)
        need(src['content_sha256'] == row['source_sha256'], 'regeneration_source_drift')
        sources[str(source)] = src
        files.append(relative)
    preflight = document(preflight_path, preflight_sha)
    expected = {str(root/p): (tree[str(Path(p).parent)]['entries'][Path(p).name],
                             rows[p]['source'], rows[p]['source_sha256']) for p in files}
    need(preflight.get('mutation_authority') is False and preflight['held'] == retained and
         len(preflight['targets']) == len(files), 'Root_preflight_full_set')
    for target in preflight['targets']:
        need(target['path'] in expected, 'Root_preflight_target_drift')
        frozen, source, source_sha = expected.pop(target['path'])
        need(all(target[k] == frozen[k] for k in ('device','inode','size','nlink')) and
             target['sha256'] == frozen['content_sha256'] and target['source'] == str(root/source) and
             target['source_sha256'] == source_sha, 'Root_preflight_target_binding')
    need(not expected and preflight['logical_bytes'] == sum(row['size'] for row,_,_ in
         [(tree[str(Path(p).parent)]['entries'][Path(p).name],None,None) for p in files]), 'Root_preflight_bytes')
    directories = [cache for cache in CACHE_PATHS if not any(str(Path(p).parent) == cache for p in retained)]
    plan = {'schema': PLAN_SCHEMA, 'scope': SCOPE, 'project_root': str(root), 'cache_paths': list(CACHE_PATHS),
            'snapshot': tree, 'files': files, 'retained': retained, 'directories': directories,
            'target_order': files+directories, 'source_bindings': sources,
            'regeneration_proof': {'path': str(literal(str(proof_path))), 'sha256': proof_sha},
            'root_preflight': {'path': str(literal(str(preflight_path))), 'sha256': preflight_sha},
            'protected_hashes': preflight['protected_hashes'], 'source_pins': source_pins(), 'approved': False, 'mutation_authority': False,
            'platform_permission': False, 'atomic_isolation': False}
    plan['plan_sha256'] = sha(plan)
    return plan


def plan_check(plan):
    need(set(plan) == {'schema', 'scope', 'project_root', 'cache_paths', 'snapshot', 'files', 'retained',
         'directories', 'target_order', 'source_bindings', 'regeneration_proof', 'source_pins', 'root_preflight', 'protected_hashes',
         'approved', 'mutation_authority', 'platform_permission', 'atomic_isolation', 'plan_sha256'}, 'plan_fields')
    need(plan['schema'] == PLAN_SCHEMA and plan['scope'] == SCOPE and plan['cache_paths'] == list(CACHE_PATHS), 'plan_scope')
    need(plan['plan_sha256'] == sha({k: v for k, v in plan.items() if k != 'plan_sha256'}), 'plan_digest')
    need(all(plan[k] is False for k in ('approved', 'mutation_authority', 'platform_permission', 'atomic_isolation')),
         'plan_cannot_grant_authority')
    root = scoped_root(plan['project_root'])
    need(plan['source_pins'] == source_pins(), 'tool_or_canonical_Source_drift')
    need(plan['files'] == sorted(set(plan['files'])) and plan['retained'] == sorted(set(plan['retained'])) and
         not set(plan['files']) & set(plan['retained']) and plan['target_order'] == plan['files']+plan['directories'], 'target_order')
    allpaths = sorted(str(Path(cache)/name) for cache, info in plan['snapshot'].items() for name in info['entries'])
    need(set(plan['snapshot']) == set(CACHE_PATHS) and allpaths == sorted(plan['files']+plan['retained']), 'frozen_full_set')
    need(plan['directories'] == [cache for cache in CACHE_PATHS if not any(str(Path(p).parent) == cache for p in plan['retained'])],
         'only_frozen_empty_cache_directories')
    preflight=document(plan['root_preflight']['path'],plan['root_preflight']['sha256'])
    need(preflight['mutation_authority'] is False and preflight['protected_hashes']==plan['protected_hashes']
         and preflight['held']==plan['retained'] and sorted(x['path'] for x in preflight['targets'])==
         sorted(str(root/p) for p in plan['files']), 'Root_preflight_binding')
    need(not set(plan['protected_hashes']) & {str(root/p) for p in plan['target_order']}, 'protected_target_overlap')
    required_sources=set()
    proof = document(**{'path': plan['regeneration_proof']['path'], 'expected': plan['regeneration_proof']['sha256']})
    need(len(proof) == len(allpaths) and {x['path'] for x in proof} == set(allpaths), 'proof_target_set')
    for row in proof:
        relative = row['path']
        if relative in plan['retained']:
            need(row == {'path': relative, 'status': 'hold_unknown_tag'}, 'retained_binding')
            continue
        match = PYC.fullmatch(Path(relative).name)
        need(match is not None and str(Path(relative).parent) in CACHE_PATHS, 'plain_supported_pyc_only')
        source = str(Path(relative).parent.parent/(match['stem']+'.py'))
        required_sources.add(source)
        need(row['source'] == source and row['status'] == 'regeneration_proven' and row['exit_code'] == 0 and
             plan['source_bindings'][source]['content_sha256'] == row['source_sha256'], 'source_proof_binding')
        need(record(root/source) == plan['source_bindings'][source], 'source_inode_or_content_drift')
    need(set(plan['source_bindings'])==required_sources, 'source_binding_set')
    return root


def now():
    return dt.datetime.now(dt.timezone.utc)


def authority(plan, path, expected, role):
    value = document(path, expected, private=True)
    expected_fields = {'schema', 'role', 'decision', 'scope', 'project_root', 'plan_sha256', 'target_order',
        'source_bindings_sha256', 'source_pins_sha256', 'regeneration_proof_sha256', 'receipt_id',
        'issued_at', 'expires_at', 'risk_acceptance', 'atomic_guarantee_required',
        'host_memory_write_authorized', 'runtime_write_authorized'}
    need(set(value) == expected_fields and value['schema'] == AUTH_SCHEMA and value['role'] == role and
         value['decision'] == 'approved' and value['scope'] == SCOPE and value['project_root'] == plan['project_root'] and
         value['plan_sha256'] == plan['plan_sha256'] and value['target_order'] == plan['target_order'] and
         value['source_bindings_sha256'] == sha(plan['source_bindings']) and
         value['source_pins_sha256'] == sha(plan['source_pins']) and
         value['regeneration_proof_sha256'] == plan['regeneration_proof']['sha256'] and
         value['host_memory_write_authorized'] is False and value['runtime_write_authorized'] is False,
         'exact_independent_authority_required')
    start = dt.datetime.fromisoformat(value['issued_at'])
    end = dt.datetime.fromisoformat(value['expires_at'])
    need(start.tzinfo is not None and end.tzinfo is not None and start <= now() < end,
         'authority_expired_or_not_current')
    need(value['receipt_id'] and value['risk_acceptance'] == (RISK if role=='Root-user' else None) and value['atomic_guarantee_required'] is False,
         'manual_check_missing_Root_risk_acceptance_or_atomic_required')
    return value


def real_open_checker(path):
    executable=shutil.which('lsof')
    if executable is None:return {'status':'unknown','method':'lsof_unavailable'}
    argv=[executable,'-Fpn','+D',path] if Path(path).is_dir() else [executable,'-Fpn','--',path]
    try:result=subprocess.run(argv,capture_output=True,timeout=5)
    except (OSError,subprocess.TimeoutExpired):return {'status':'unknown','method':'lsof_error_or_timeout'}
    status='closed' if result.returncode==1 and not result.stdout and not result.stderr else 'unknown'
    if result.returncode==0 and not result.stderr and result.stdout:
        lines=result.stdout.decode('utf-8',errors='strict').splitlines()
        if any(re.fullmatch(r'p[0-9]+',line) for line in lines) and all(line.startswith(('p','n')) for line in lines):status='open'
    return {'status':status,'method':'live-lsof','exit_code':result.returncode,
            'stdout_sha256':digest(result.stdout),'stderr_sha256':digest(result.stderr)}


def whole_check(root, plan, completed, checker, *, check_open=True, observations=None):
    if observations is None:
        observations = []
    for cache, frozen in plan['snapshot'].items():
        path = root/cache
        if cache in completed:
            need(not os.path.lexists(path), 'completed_cache_recreated')
            continue
        expected = {name: row for name, row in frozen['entries'].items()
                    if str(Path(cache)/name) not in completed}
        need(record(path, directory=True) == frozen['directory'], 'cache_directory_binding_drift')
        need(set(os.listdir(path)) == set(expected), 'complete_remaining_or_retained_set_drift')
        for name, row in expected.items():
            need(record(path/name) == row, 'cache_inode_type_or_content_drift')
        if check_open:
            for entry in [path, *(path/name for name in sorted(expected))]:
                try:
                    result = checker(str(entry))
                except Exception as exc:
                    result = {'status': 'unknown', 'method': 'checker_exception',
                              'error_type': type(exc).__name__}
                if not isinstance(result, dict):
                    result = {'status': 'unknown', 'method': 'invalid_checker_result'}
                observations.append({'path':str(entry),'observed_at':now().isoformat(),**result})
                need(result.get('status') == 'closed', 'open_or_unknown_failclosed')
    return observations


def apply(plan_path, plan_sha, user_path, user_sha, permission_path, permission_sha,
          *, checker=None, before_boundary=None):
    """No retry/resume, rename, recursive deletion, implicit approval or rollback."""
    completed, deleted, removed = [], [], []
    plan = document(plan_path, plan_sha, private=True)
    receipt = {'schema': 'paishu/exact-cache-receipt-v1', 'plan_sha256': plan.get('plan_sha256'),
        'status': 'blocked', 'writes_performed': False, 'completed_targets': completed,
        'deleted_files': deleted, 'removed_directories': removed, 'remaining_targets': plan.get('target_order', []),
         'environment_observation': [], 'risk_acceptance': None,
         'protected_hash_check': 'metadata_binding_only_Root_physical_pre_post_required',
        'atomic_isolation': False, 'rollback': 'unavailable-direct-unlink', 'production_authority_created': False}
    checker = checker or real_open_checker
    try:
        root = plan_check(plan)
        user = authority(plan, user_path, user_sha, 'Root-user')
        permission = authority(plan, permission_path, permission_sha, 'platform')
        need(user['receipt_id'] == permission['receipt_id'], 'independent_receipt_binding')
        receipt['receipt_id'] = user['receipt_id'];receipt['risk_acceptance']=user['risk_acceptance']
        # Every boundary starts with no target or ancestor descriptor retained.
        for index, relative in enumerate(plan['target_order']):
            if before_boundary is not None:
                before_boundary(index, relative)
            need(document(plan_path, plan_sha, private=True) == plan, 'plan_changed')
            plan_check(plan)
            authority(plan, user_path, user_sha, 'Root-user')
            authority(plan, permission_path, permission_sha, 'platform')
            boundary = {'boundary': index, 'observations': []}
            receipt['environment_observation'].append(boundary)
            whole_check(root, plan, completed, checker, observations=boundary['observations'])
            path = root/relative
            directory = relative in plan['directories']
            opened = (e._open_directory_path_nofollow if directory else e._open_regular_path_nofollow)(str(path))
            try:
                # Phase B: all names, retained entries and sources rechecked after open checks.
                whole_check(root, plan, completed, checker, check_open=False)
                plan_check(plan)
                authority(plan, user_path, user_sha, 'Root-user')
                authority(plan, permission_path, permission_sha, 'platform')
                if directory:
                    e._verify_open_directory_binding(opened)
                    need(not os.listdir(opened.descriptor), 'cache_not_empty')
                    parent = e._open_directory_path_nofollow(str(path.parent))
                    try:
                        e._verify_open_directory_binding(parent)
                        named = os.stat(path.name, dir_fd=parent.descriptor, follow_symlinks=False)
                        frozen = plan['snapshot'][relative]['directory']
                        need({'device': named.st_dev, 'inode': named.st_ino, 'mode': named.st_mode}
                             == frozen, 'final_directory_name_drift')
                        os.rmdir(path.name, dir_fd=parent.descriptor)
                    finally:
                        e._close_open_directory(parent)
                    removed.append({'path': str(path), **frozen})
                else:
                    frozen = plan['snapshot'][str(Path(relative).parent)]['entries'][path.name]
                    e._verify_pycache_file_opened(opened, frozen)
                    os.unlink(opened.basename, dir_fd=opened.parent_descriptor)
                    deleted.append({'path': str(path), **frozen})
                completed.append(relative)
                receipt['writes_performed'] = True
            finally:
                (e._close_open_directory if directory else e._close_open_regular)(opened)
        final_boundary = {'boundary': 'postflight', 'observations': []}
        receipt['environment_observation'].append(final_boundary)
        whole_check(root, plan, completed, checker, observations=final_boundary['observations'])
        receipt.update(status='complete', remaining_targets=[])
    except Exception as exc:
        receipt.update(status='partial_failure' if completed else 'blocked',
                       reason=f'{type(exc).__name__}:{exc}', remaining_targets=plan.get('target_order', [])[len(completed):])
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='operation', required=True)
    frozen = commands.add_parser('freeze')
    frozen.add_argument('--project-root', required=True)
    frozen.add_argument('--regeneration-proof', required=True)
    frozen.add_argument('--proof-sha256', required=True)
    frozen.add_argument('--root-preflight', required=True)
    frozen.add_argument('--root-preflight-sha256', required=True)
    mutation = commands.add_parser('apply')
    for name in ('plan', 'plan-sha256', 'user-authority', 'user-sha256', 'platform-authority', 'platform-sha256'):
        mutation.add_argument('--'+name, required=True)
    args = parser.parse_args(argv)
    try:
        if args.operation == 'freeze':
            value = freeze(args.project_root, args.regeneration_proof, args.proof_sha256, args.root_preflight, args.root_preflight_sha256)
        else:
            value = apply(args.plan, args.plan_sha256, args.user_authority, args.user_sha256,
                          args.platform_authority, args.platform_sha256)
        print(json.dumps(value, sort_keys=True, ensure_ascii=False))
        return 0 if args.operation == 'freeze' or value['status'] == 'complete' else 2
    except Exception as exc:
        print(json.dumps({'status': 'blocked', 'writes_performed': False,
                          'reason': f'{type(exc).__name__}:{exc}'}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
