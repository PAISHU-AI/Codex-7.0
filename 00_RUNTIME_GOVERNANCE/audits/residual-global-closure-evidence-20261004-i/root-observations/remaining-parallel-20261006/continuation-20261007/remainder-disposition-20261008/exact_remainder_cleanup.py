"""One frozen remainder20 candidate; freeze is read-only, apply needs exact authority.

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
CACHE_PATH = 'tools/personalize/__pycache__'
HOLDS = ('tests/__pycache__/test_apply_health_arithmetic_review_revision.cpython-312-pytest-7.4.4.pyc',
         'tests/__pycache__', '.pytest_cache')
PYC_TARGETS = (CACHE_PATH+'/create_personal_codex_capabilities.cpython-314.pyc',
               CACHE_PATH+'/personal_memory_templates.cpython-314.pyc')
DS_HEADER=bytes.fromhex('0000000142756431')
MAGIC=bytes.fromhex('2b0e0d0a')
ROOT_REFS={'ROOT-REMAINDER23-PREFLIGHT.json': '080e2dfd9817802551a5c89ce38f308b07060deeb7d34e46509cabe6e2647e46', 'ROOT-REGENERATION2.json': 'f7e89db3ce76e8234f443c919d35f0ca1e1e984477033d7588b32ae4e92ffd66', 'ROOT-PROTECTED-PRE-HASHES.json': '6f5805049e8f877e43b3a841462a96fcb206595297e8788e83be0fa913fc4ae9', 'ROOT-RUNTIME-BASELINE-READBACK.json': 'c84586ac246854342250c08125d9eed55d1dd5f64cc1f6f80234b93bb8d6c893'}
ENGINE = PROJECT/'portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py'
PLAN_SCHEMA = 'paishu/exact-remainder-plan-v1'
AUTH_SCHEMA = 'paishu/exact-remainder-authority-v1'
SCOPE = 'one-time-exact-remainder20'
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
    paths = [Path(__file__).resolve(), ENGINE, OUT.parent/'exact-cache-cleanup-20261008/exact_cache_cleanup.py']
    paths += sorted(ENGINE.with_name('cleanup_engine_parts').glob('part_*.py'))
    return {str(p): digest(read(p)) for p in paths}


def scoped_root(value):
    root = literal(value)
    need(root.resolve() == root and (root == PROJECT or root.is_relative_to(OUT/'synthetic-fixtures')),
         'outside_frozen_project_or_synthetic_fixture')
    return root


def reference_bindings(root, refs):
    need(set(refs)==set(ROOT_REFS),'exact_four_Root_references')
    documents={}
    for name, ref in refs.items():
        need(set(ref)=={'path','sha256'}, 'Root_reference_fields')
        if root==PROJECT:
            need(ref=={'path':str(OUT/name),'sha256':ROOT_REFS[name]},'frozen_Root_reference')
        else:
            need(literal(ref['path']).is_relative_to(root), 'fixture_reference_scope')
        documents[name]=document(ref['path'],ref['sha256'])
    return documents


def relative_path(value):
    need(isinstance(value,str) and value and not Path(value).is_absolute()
         and str(Path(value))==value and '..' not in Path(value).parts
         and not any(c in value for c in ('\x00','*','?','[',']','$','~')),'exact_relative_path')
    return Path(value)


def directory_record(path):
    return record(path,directory=True)


def actual_row(root,row):
    p=root/relative_path(row['relative_path'])
    need(row['absolute_path']==str(p),'preflight_absolute_path')
    directory=row['kind']=='directory'
    observed=record(p,directory=directory)
    need(all(observed[k]==row[k] for k in ('device','inode','mode')),'preflight_inode_type_drift')
    if directory:
        need(sorted(os.listdir(p))==row['immediate_entries'],'preflight_directory_set_drift')
    else:
        need(observed['nlink']==row['nlink']==1 and observed['size']==row['size']
             and observed['content_sha256']==row['sha256'],'preflight_file_content_drift')
    return observed


def freeze(root,refs):
    root=scoped_root(str(root));docs=reference_bindings(root,refs)
    pre=docs['ROOT-REMAINDER23-PREFLIGHT.json'];regen=docs['ROOT-REGENERATION2.json']
    need(pre['mutation_authority'] is False,'preflight_readonly_required')
    rows={row['relative_path']:row for row in pre['rows']}
    need(len(rows)==len(pre['rows']) and set(HOLDS)<=set(rows),'preflight_duplicate_or_missing_hold')
    file_rows,holds,dirs,sources,parents,ds={}, {}, {}, {}, {}, []
    proved={item['path']:item for item in regen}
    need(len(proved)==len(regen) and set(proved)==set(PYC_TARGETS),'exact_two_regeneration')
    for relative,row in rows.items():
        relative_path(relative)
        observed=actual_row(root,row)
        if relative in HOLDS:
            holds[relative]={'kind':row['kind'],'binding':observed}
            if row['kind']=='directory':holds[relative]['entries']=row['immediate_entries']
            continue
        if relative==CACHE_PATH:
            need(row['kind']=='directory','cache_directory_required');dirs[relative]=observed
        elif Path(relative).name=='.DS_Store':
            need(row['kind']=='file' and row.get('ds_store_header_valid') is True
                 and read(root/relative)[:8]==DS_HEADER,'DSStore_Bud1_header_required')
            need(not any(part in {'portable-runtime','.codex','.agents','00_RUNTIME_GOVERNANCE'}
                         for part in Path(relative).parts),'DSStore_protected_runtime_root')
            ds.append(relative);file_rows[relative]={'kind':'ds_store','binding':observed,'header':DS_HEADER.hex()}
        elif relative in PYC_TARGETS:
            need(row['kind']=='file','bytecode_regular_file_required')
            proof=proved[relative]
            need(set(proof)=={'path','source','source_sha256','interpreter','exit_code','status','bytecode_magic'}
                 and proof['status']=='regeneration_proven' and proof['exit_code']==0
                 and proof['bytecode_magic']==MAGIC.hex() and Path(proof['interpreter']).is_absolute(),
                 'Root_two_regeneration_proof')
            source=str(Path(relative).parent.parent/(PYC.fullmatch(Path(relative).name)['stem']+'.py'))
            need(proof['source']==source and read(root/relative)[:4]==MAGIC,'bytecode_magic_or_source_binding')
            sources[source]=record(root/source)
            need(sources[source]['content_sha256']==proof['source_sha256'],'regeneration_source_drift')
            file_rows[relative]={'kind':'pyc','binding':observed,'header':MAGIC.hex(),'source':source}
        else:
            raise GuardError('unknown_remainder_report_only_not_mutation')
    need(set(dirs)=={CACHE_PATH} and set(PYC_TARGETS)<=set(file_rows),'exact_cache_scope')
    need(rows[CACHE_PATH]['immediate_entries']==sorted(Path(p).name for p in PYC_TARGETS),'only_two_cache_entries')
    need(root!=PROJECT or len(ds)==17 and len(rows)==23,'production_exact17_DS_plus23_rows')
    for relative in file_rows:
        parent=str(Path(relative).parent)
        if parent not in parents:
            p=root/parent;parents[parent]={'binding':directory_record(p),'entries':sorted(os.listdir(p))}
    protection=docs['ROOT-PROTECTED-PRE-HASHES.json']['sha256']
    need(not set(protection)&{str(root/p) for p in file_rows},'protected_original_overlap')
    runtime=docs['ROOT-RUNTIME-BASELINE-READBACK.json']
    need(runtime['mutation_authority'] is False and all(not runtime['results'][k]['mismatches']
         for k in ('source_code_hashes','live_code_hashes','current_post_hashes')),'Root_runtime_metadata_drift')
    plan={'schema':PLAN_SCHEMA,'scope':SCOPE,'project_root':str(root),'Root_references':refs,
          'files':dict(sorted(file_rows.items())),'directories':dirs,'target_order':sorted(file_rows)+[CACHE_PATH],
          'holds':holds,'parent_bindings':parents,'source_bindings':sources,'source_pins':source_pins(),
          'protected_hashes':protection,'Finder_discard_paths':sorted(ds),
          'approved':False,'mutation_authority':False,'platform_permission':False,'atomic_isolation':False}
    plan['plan_sha256']=sha(plan)
    return plan


def plan_check(plan):
    need(set(plan)=={'schema','scope','project_root','Root_references','files','directories','target_order','holds',
         'parent_bindings','source_bindings','source_pins','protected_hashes','Finder_discard_paths','approved',
         'mutation_authority','platform_permission','atomic_isolation','plan_sha256'},'plan_fields')
    need(plan['schema']==PLAN_SCHEMA and plan['scope']==SCOPE and
         plan['plan_sha256']==sha({k:v for k,v in plan.items() if k!='plan_sha256'}),'plan_scope_or_digest')
    need(all(plan[k] is False for k in ('approved','mutation_authority','platform_permission','atomic_isolation')),
         'plan_cannot_grant_authority')
    root=scoped_root(plan['project_root']);docs=reference_bindings(root,plan['Root_references'])
    need(plan['source_pins']==source_pins(),'tool_or_canonical_Source_drift')
    rows={row['relative_path']:row for row in docs['ROOT-REMAINDER23-PREFLIGHT.json']['rows']}
    need(set(rows)==set(plan['files'])|set(plan['directories'])|set(plan['holds']) and set(plan['holds'])==set(HOLDS)
         and set(plan['directories'])=={CACHE_PATH} and plan['target_order']==sorted(plan['files'])+[CACHE_PATH],
         'exact_full_frozen_target_set')
    ds=sorted(p for p in plan['files'] if Path(p).name=='.DS_Store')
    need(plan['Finder_discard_paths']==ds and set(plan['files'])==set(ds)|set(PYC_TARGETS)
         and (root!=PROJECT or len(ds)==17 and len(rows)==23),'exact_finder_and_bytecode_scope')
    required_parents={str(Path(p).parent) for p in plan['files']}
    need(set(plan['parent_bindings'])==required_parents,'exact_parent_set')
    proof={row['path']:row for row in docs['ROOT-REGENERATION2.json']}
    required_sources=set()
    for path,frozen in plan['files'].items():
        relative_path(path);row=rows[path];binding=frozen['binding']
        need(row['kind']=='file' and all(binding[k]==row[k] for k in ('device','inode','mode','size','nlink'))
             and binding['nlink']==1 and binding['content_sha256']==row['sha256'],'Root_target_original_binding')
        if path in ds:
            need(set(frozen)=={'kind','binding','header'} and frozen['kind']=='ds_store'
                 and frozen['header']==DS_HEADER.hex() and row.get('ds_store_header_valid') is True
                 and not any(part in {'portable-runtime','.codex','.agents','00_RUNTIME_GOVERNANCE'} for part in Path(path).parts),
                 'DSStore_exact_header_scope')
        else:
            need(set(frozen)=={'kind','binding','header','source'} and frozen['kind']=='pyc'
                 and frozen['header']==MAGIC.hex(),'bytecode_header_scope')
            item=proof[path];source=frozen['source'];required_sources.add(source)
            need(set(item)=={'path','source','source_sha256','interpreter','exit_code','status','bytecode_magic'}
                 and item['source']==source and item['exit_code']==0 and item['status']=='regeneration_proven'
                 and item['bytecode_magic']==MAGIC.hex() and Path(item['interpreter']).is_absolute()
                 and source==str(Path(path).parent.parent/(PYC.fullmatch(Path(path).name)['stem']+'.py')),
                 'regeneration_source_binding')
            need(record(root/source)==plan['source_bindings'][source] and
                 plan['source_bindings'][source]['content_sha256']==item['source_sha256'],'source_inode_or_content_drift')
    need(set(plan['source_bindings'])==required_sources and set(proof)==set(PYC_TARGETS),'source_binding_set')
    need(plan['protected_hashes']==docs['ROOT-PROTECTED-PRE-HASHES.json']['sha256'] and
         not set(plan['protected_hashes']) & {str(root/p) for p in plan['target_order']},'protected_metadata_binding')
    return root


def now():
    return dt.datetime.now(dt.timezone.utc)


def authority(plan, path, expected, role):
    value = document(path, expected, private=True)
    expected_fields = {'schema', 'role', 'decision', 'scope', 'project_root', 'plan_sha256', 'target_order',
        'source_bindings_sha256', 'source_pins_sha256', 'Root_references_sha256', 'receipt_id',
        'issued_at', 'expires_at', 'risk_acceptance', 'atomic_guarantee_required',
        'host_memory_write_authorized', 'runtime_write_authorized','finder_view_discard'}
    need(set(value) == expected_fields and value['schema'] == AUTH_SCHEMA and value['role'] == role and
         value['decision'] == 'approved' and value['scope'] == SCOPE and value['project_root'] == plan['project_root'] and
         value['plan_sha256'] == plan['plan_sha256'] and value['target_order'] == plan['target_order'] and
         value['source_bindings_sha256'] == sha(plan['source_bindings']) and
         value['source_pins_sha256'] == sha(plan['source_pins']) and
         value['Root_references_sha256'] == sha(plan['Root_references']) and
         value['host_memory_write_authorized'] is False and value['runtime_write_authorized'] is False,
         'exact_independent_authority_required')
    discard={'accepted':True,'exact_paths':plan['Finder_discard_paths'],'Finder_layout_discarded':True,
             'old_view_restorable':False,'knowledge_or_backup_content_authorized':False}
    need(value['finder_view_discard']==(discard if role=='Root-user' else None),'independent_exact_Finder_discard_required')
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
        if any(re.fullmatch(r'p[0-9]+',line) for line in lines) and all(
            line.startswith('n') or re.fullmatch(r'p[0-9]+', line)
            or re.fullmatch(r'f(?:[0-9]+|cwd|txt|mem)', line) for line in lines
        ):
            status='open'
    # These are the bounded p/n metadata from the exact requested target, not a
    # global process listing. Retain failure evidence before the fixture vanishes.
    limit = 32768
    return {'status':status,'method':'live-lsof','exit_code':result.returncode,
            'stdout_sha256':digest(result.stdout),'stderr_sha256':digest(result.stderr),
            'stdout_metadata':result.stdout[:limit].decode('utf-8', errors='backslashreplace'),
            'stderr_metadata':result.stderr[:limit].decode('utf-8', errors='backslashreplace'),
            'stdout_bytes':len(result.stdout),'stderr_bytes':len(result.stderr),
            'stdio_metadata_truncated':len(result.stdout)>limit or len(result.stderr)>limit,
            'checker_process_pid':os.getpid(),'checker_parent_pid':os.getppid()}


def whole_check(root,plan,completed,checker,*,check_open=True,observations=None):
    observations=[] if observations is None else observations
    for relative, frozen in plan['parent_bindings'].items():
        if relative in completed:
            need(not os.path.lexists(root/relative),'completed_cache_recreated');continue
        p=root/relative
        need(directory_record(p)==frozen['binding'],'parent_directory_inode_or_mode_drift')
        expected=set(frozen['entries'])-{Path(x).name for x in completed if str(Path(x).parent)==relative}
        need(set(os.listdir(p))==expected,'complete_parent_remaining_set_drift')
    for relative, frozen in plan['directories'].items():
        if relative in completed:
            need(not os.path.lexists(root/relative),'completed_directory_recreated');continue
        need(directory_record(root/relative)==frozen,'cache_directory_binding_drift')
    for relative,frozen in plan['holds'].items():
        directory=frozen['kind']=='directory'
        need(record(root/relative,directory=directory)==frozen['binding'],'held_binding_drift')
        if directory:need(sorted(os.listdir(root/relative))==frozen['entries'],'held_immediate_set_drift')
    for relative,frozen in plan['files'].items():
        p=root/relative
        if relative in completed:
            need(not os.path.lexists(p),'completed_file_recreated');continue
        need(record(p)==frozen['binding'],'file_inode_type_or_content_drift')
        raw=read(p);need(raw[:8 if frozen['kind']=='ds_store' else 4].hex()==frozen['header'],'actual_header_drift')
    if check_open:
        targets=[root/p for p in plan['target_order'] if p not in completed]
        targets += [root/p for p in plan['holds']]
        for p in targets:
            try:observed=checker(str(p))
            except Exception as exc:observed={'status':'unknown','method':'checker_exception','error_class':type(exc).__name__}
            if not isinstance(observed,dict) or observed.get('status') not in ('open','closed','unknown'):
                observed={'status':'unknown','method':'invalid_checker_result'}
            observations.append({'path':str(p),'observed_at':now().isoformat(),**observed})
            need(observed.get('status')=='closed','open_or_unknown_failclosed')
    return observations


def apply(plan_path, plan_sha, user_path, user_sha, permission_path, permission_sha,
          *, checker=None, before_boundary=None):
    """No retry/resume, rename, recursive deletion, implicit approval or rollback."""
    completed, deleted, removed = [], [], []
    plan = document(plan_path, plan_sha, private=True)
    receipt = {'schema': 'paishu/exact-remainder-receipt-v1', 'plan_sha256': plan.get('plan_sha256'),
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
        receipt['finder_view_discard']=user['finder_view_discard'];receipt['hold_disposition']='retained_accepted_report_only_not_fault'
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
                        frozen = plan['directories'][relative]
                        need({'device': named.st_dev, 'inode': named.st_ino, 'mode': named.st_mode}
                             == frozen, 'final_directory_name_drift')
                        os.rmdir(path.name, dir_fd=parent.descriptor)
                    finally:
                        e._close_open_directory(parent)
                    removed.append({'path': str(path), **frozen})
                else:
                    frozen = plan['files'][relative]['binding']
                    e._verify_pycache_file_opened(opened, frozen)
                    os.lseek(opened.descriptor,0,os.SEEK_SET)
                    head=os.read(opened.descriptor,8 if plan['files'][relative]['kind']=='ds_store' else 4)
                    need(head.hex()==plan['files'][relative]['header'],'final_header_drift')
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
    frozen.add_argument('--Root-references',required=True)
    frozen.add_argument('--Root-references-sha256',required=True)
    mutation = commands.add_parser('apply')
    for name in ('plan', 'plan-sha256', 'user-authority', 'user-sha256', 'platform-authority', 'platform-sha256'):
        mutation.add_argument('--'+name, required=True)
    args = parser.parse_args(argv)
    try:
        if args.operation == 'freeze':
            value = freeze(args.project_root,document(args.Root_references,args.Root_references_sha256,private=True))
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
