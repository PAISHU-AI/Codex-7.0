#!/usr/bin/env python3
"""Read-only trace discovery and bounded UTF-8 cleanup; no model or network calls.

Mechanical checks do not authenticate authorization or establish semantic equivalence.
Only .md/.txt/.rst/.adoc receive byte-range edits. Other files are preserved verbatim.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import unicodedata
from typing import Any

VERSION = '1.0.0'
SCHEMA = '1.0'
TEXT_EXTENSIONS = {'.md', '.txt', '.rst', '.adoc'}
MAX_FILES = 10000
MAX_BYTES = 256 * 1024 * 1024
INVARIANTS = {'intent', 'facts', 'modality', 'scope', 'exceptions', 'structure'}
PATTERNS = [
    ('T01', r'本轮(?:实测|修改|新增|修订|迭代)|本次(?:新增|修复|补充|迭代)|此次(?:新增|修复)'),
    ('T02', r'上一版|旧版(?:保留|保持|相比)|原\s*\d+\s*项.{0,24}(?:另含|新增)|相比.{0,8}版本'),
    ('T03', r'本项目编写时|编写(?:本文件|时)可见|已完成.{0,30}(?:需求|规则).{0,20}(?:编译|结构化)'),
    ('T04', r'根据你刚|按你上次|你刚才(?:提出|要求)|不为记录改动|沿用现有.{0,10}(?:接口|预算)'),
    ('T05', r'\b(?:in this revision|as requested above|previous version|newly added in this update)\b'),
]

class GuardError(Exception):
    """A failed precondition, unsafe path, unsupported operation, or failed gate."""


def digest_json(value: Any) -> str:
    try:
        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(',', ':'), allow_nan=False).encode('utf-8')
    except (ValueError, TypeError, UnicodeError) as exc:
        raise GuardError('invalid JSON value') from exc
    return hashlib.sha256(encoded).hexdigest()


def _keys(value: Any, required: set[str], optional: set[str] | None = None) -> None:
    if not isinstance(value, dict) or set(value) - (required | (optional or set())) or required - set(value):
        raise GuardError('schema: missing or unknown fields')


def _integer(value: Any, lower: int = 0) -> bool:
    return type(value) is int and value >= lower


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _rel(value: Any) -> str:
    if not _text(value) or '\\' in value or '\x00' in value or ':' in value:
        raise GuardError('unsafe relative path')
    p = PurePosixPath(value)
    if p.is_absolute() or any(x in {'', '.', '..'} for x in value.split('/')) or str(p) != value:
        raise GuardError('unsafe relative path')
    return value


def _abs_clean(path: Path | str) -> Path:
    path = Path(os.path.abspath(os.fspath(path)))
    for component in [*reversed(path.parents), path]:
        if component.is_symlink():
            raise GuardError('symlink path is unsupported')
    return path


def _read(path: Path) -> bytes:
    try:
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise GuardError('only regular, non-hardlinked files are supported')
        if stat.S_IMODE(before.st_mode) & 0o7000:
            raise GuardError('special permission bits are unsupported')
        flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, 'rb') as file:
            opened = os.fstat(file.fileno())
            if (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
                raise GuardError('file changed while opening')
            data = file.read(MAX_BYTES + 1)
            after = os.fstat(file.fileno())
        if len(data) > MAX_BYTES:
            raise GuardError('snapshot size limit exceeded')
        if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise GuardError('file changed while reading')
        return data
    except OSError as exc:
        raise GuardError(f'cannot read input file: {path.name}') from exc


def snapshot(root: Path | str) -> dict[str, Any]:
    root = _abs_clean(root)
    if not root.is_dir():
        raise GuardError('root must be an existing directory')
    files: dict[str, Any] = {}
    directories: list[str] = []
    directory_modes: dict[str, int] = {}
    collision: set[str] = set()
    total = 0
    def fail_walk(error: OSError) -> None:
        raise GuardError('cannot enumerate full source tree') from error
    for current, dirs, names in os.walk(root, topdown=True, followlinks=False, onerror=fail_walk):
        dirs.sort(); names.sort()
        for name in dirs + names:
            path = Path(current) / name
            rel = _rel(path.relative_to(root).as_posix())
            canonical = unicodedata.normalize('NFC', rel).casefold()
            if canonical in collision:
                raise GuardError('casefold/Unicode path collision')
            collision.add(canonical)
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                raise GuardError('symlink member is unsupported')
            if stat.S_ISDIR(info.st_mode):
                if stat.S_IMODE(info.st_mode) & 0o7000:
                    raise GuardError('special directory permission bits are unsupported')
                directories.append(rel)
                if len(directories) > MAX_FILES:
                    raise GuardError('snapshot directory limit exceeded')
                directory_modes[rel] = stat.S_IMODE(info.st_mode)
            elif stat.S_ISREG(info.st_mode):
                data = _read(path)
                total += len(data)
                if len(files) + 1 > MAX_FILES or total > MAX_BYTES:
                    raise GuardError('snapshot size/file limit exceeded')
                files[rel] = {'sha256':hashlib.sha256(data).hexdigest(), 'size':len(data),
                              'mode':stat.S_IMODE(info.st_mode)}
            else:
                raise GuardError('special filesystem member is unsupported')
    value: dict[str, Any] = {'schema_version':SCHEMA, 'files':dict(sorted(files.items())),
                             'directories':sorted(directories), 'directory_modes':dict(sorted(directory_modes.items()))}
    value['snapshot_id'] = digest_json(value)
    return value


def _manifest(value: Any) -> None:
    _keys(value, {'schema_version','files','directories','directory_modes','snapshot_id'})
    if value['schema_version'] != SCHEMA or not isinstance(value['files'],dict) or not isinstance(value['directories'],list):
        raise GuardError('invalid snapshot schema')
    base = {k:v for k,v in value.items() if k != 'snapshot_id'}
    if value['snapshot_id'] != digest_json(base):
        raise GuardError('snapshot digest mismatch')
    for path, entry in value['files'].items():
        _rel(path); _keys(entry, {'sha256','size','mode'})
        if not isinstance(entry['sha256'],str) or not re.fullmatch('[a-f0-9]{64}',entry['sha256']):
            raise GuardError('snapshot file digest invalid')
        if not _integer(entry['size']) or not _integer(entry['mode']):
            raise GuardError('snapshot file metadata invalid')
    if len(set(value['directories'])) != len(value['directories']) or not isinstance(value['directory_modes'],dict):
        raise GuardError('snapshot directory metadata invalid')
    for path in value['directories']:
        _rel(path)
    if set(value['directory_modes']) != set(value['directories']):
        raise GuardError('snapshot directory mode coverage invalid')
    if not all(_integer(v) for v in value['directory_modes'].values()):
        raise GuardError('snapshot directory mode invalid')


def compare(baseline: dict, candidate: dict) -> dict[str, Any]:
    _manifest(baseline); _manifest(candidate)
    old, new = baseline['files'], candidate['files']
    added = sorted(set(new)-set(old)); removed = sorted(set(old)-set(new))
    changed = sorted(p for p in set(old)&set(new) if old[p] != new[p])
    dir_changes = sorted(set(baseline['directories']) ^ set(candidate['directories']))
    dir_modes = sorted(p for p in set(baseline['directories']) & set(candidate['directories'])
                       if baseline['directory_modes'][p] != candidate['directory_modes'][p])
    return {'status':'changed_review_required' if added or removed or changed or dir_changes or dir_modes else 'identical',
            'added':added,'removed':removed,'changed':changed,'directory_changes':dir_changes,'directory_mode_changes':dir_modes,
            'unchanged_files':len(set(old)&set(new))-len(changed),
            'baseline_id':baseline['snapshot_id'],'candidate_id':candidate['snapshot_id'],
            'semantic_status':'not_evaluated'}


def scan(root: Path | str) -> dict[str, Any]:
    root = _abs_clean(root)
    baseline = snapshot(root)
    findings: list[dict[str, Any]] = []
    skipped: list[str] = []
    for rel in baseline['files']:
        if Path(rel).suffix.lower() not in TEXT_EXTENSIONS:
            skipped.append(rel); continue
        try:
            text = _read(root/rel).decode('utf-8-sig')
        except UnicodeDecodeError:
            skipped.append(rel); continue
        history = bool(re.search(r'(?:changelog|history|audit|reports?)(?:[./_-]|$)',rel,re.I))
        fence: str | None = None
        frontmatter = False
        for number, line in enumerate(text.splitlines(),1):
            stripped = line.lstrip()
            if number == 1 and stripped == '---':
                frontmatter = True; continue
            if frontmatter and stripped == '---':
                frontmatter = False; continue
            mark = re.match(r'^(`{3,}|~{3,})',stripped)
            if mark:
                symbol = mark.group(1)[0]
                fence = None if fence == symbol else (fence or symbol)
            zone = 'history' if history else ('metadata' if frontmatter else ('example_or_quote' if fence or stripped.startswith('>') else 'production_candidate'))
            for rule_id, pattern in PATTERNS:
                if re.search(pattern,line,re.I):
                    findings.append({'path':rel,'line':number,'rule_id':rule_id,'zone':zone,
                                     'disposition':'review' if zone == 'production_candidate' else 'preserve_context',
                                     'excerpt':line[:200]})
    if snapshot(root) != baseline:
        raise GuardError('source changed during scan')
    return {'status':'candidates_only','snapshot_id':baseline['snapshot_id'],'findings':findings,
            'unscanned_files':skipped,'semantic_status':'not_evaluated',
            'notice':'Pattern hits are not deletion instructions; zero hits do not prove absence.'}


def _interval(value: Any, files: dict) -> tuple[str,int,int]:
    _keys(value, {'path','start','end'})
    rel = _rel(value['path']); start, end = value['start'], value['end']
    if rel not in files or not _integer(start) or not _integer(end,1) or start >= end or end > files[rel]['size']:
        raise GuardError('invalid byte interval')
    return rel,start,end


def _compile(root: Path | str, baseline: dict, scope: dict, plan: dict, require_review: bool) -> tuple[dict[str,bytes],dict]:
    root = _abs_clean(root)
    _manifest(baseline)
    if snapshot(root) != baseline:
        raise GuardError('baseline drift: source does not match snapshot')
    _keys(scope, {'schema_version','baseline_id','purpose','authorization_ref','windows','protected','preserve_tokens','limits'})
    _keys(plan, {'schema_version','baseline_id','scope_sha256','edits'})
    if scope['schema_version'] != SCHEMA or plan['schema_version'] != SCHEMA:
        raise GuardError('unsupported schema')
    if scope['baseline_id'] != baseline['snapshot_id'] or plan['baseline_id'] != baseline['snapshot_id']:
        raise GuardError('baseline binding mismatch')
    if plan['scope_sha256'] != digest_json(scope):
        raise GuardError('scope digest mismatch')
    if scope['purpose'] != 'trace_cleanup' or not _text(scope['authorization_ref']):
        raise GuardError('scope purpose/authorization reference missing')
    if not all(isinstance(scope[k],list) for k in ['windows','protected','preserve_tokens']) or not isinstance(plan['edits'],list):
        raise GuardError('invalid list fields')
    limits = scope['limits']
    _keys(limits, {'max_files','max_edits','max_replaced_bytes','max_output_growth_bytes'})
    if not all(_integer(v) for v in limits.values()):
        raise GuardError('invalid budget type')
    windows = [_interval(x,baseline['files']) for x in scope['windows']]
    protected = [_interval(x,baseline['files']) for x in scope['protected']]
    source = {p:_read(root/p) for p in baseline['files']}
    expected = dict(source)
    by_file: dict[str,list[dict]] = {}
    ids: set[str] = set()
    pending = False
    total_bytes = growth = 0
    for edit in plan['edits']:
        _keys(edit, {'id','path','start','end','before','after','disposition','reason','review'})
        if not _text(edit['id']) or edit['id'] in ids:
            raise GuardError('duplicate or empty edit id')
        ids.add(edit['id'])
        rel = _rel(edit['path']); start,end = edit['start'],edit['end']
        if not _integer(start) or not _integer(end,1) or start >= end:
            raise GuardError('invalid edit byte interval')
        if not any(p == rel and a <= start and end <= b for p,a,b in windows):
            raise GuardError('edit outside approved window')
        if any(p == rel and start < b and a < end for p,a,b in protected):
            raise GuardError('edit intersects protected range')
        if Path(rel).suffix.lower() not in TEXT_EXTENSIONS:
            raise GuardError('native adapter required for this file format')
        if not isinstance(edit['before'],str) or not isinstance(edit['after'],str) or not _text(edit['reason']):
            raise GuardError('before/after/reason must be text')
        try:
            old = edit['before'].encode('utf-8'); new = edit['after'].encode('utf-8')
            source[rel].decode('utf-8')
            if b'\x00' in source[rel]:
                raise GuardError('native adapter required for NUL-containing text')
            source[rel][:start].decode('utf-8'); source[rel][:end].decode('utf-8')
        except UnicodeError as exc:
            raise GuardError('invalid UTF-8 file or byte boundary') from exc
        if source[rel][start:end] != old:
            raise GuardError('before text mismatch')
        if not old or old == new:
            raise GuardError('empty or no-op edit; use an empty plan instead')
        if edit['disposition'] not in {'formalize','remove_process_only'} or (not new and edit['disposition'] != 'remove_process_only'):
            raise GuardError('invalid removal disposition')
        review = edit['review']
        _keys(review, {'status','basis','preserved'})
        if review['status'] not in {'passed','not_run'} or not _text(review['basis']) or not isinstance(review['preserved'],list):
            raise GuardError('incomplete semantic review attestation')
        if any(not isinstance(x,str) for x in review['preserved']) or set(review['preserved']) != INVARIANTS or len(review['preserved']) != len(INVARIANTS):
            raise GuardError('semantic review invariant coverage incomplete')
        if review['status'] != 'passed':
            pending = True
        by_file.setdefault(rel,[]).append(edit)
        total_bytes += end-start
        growth += max(0,len(new)-len(old))
    for rel, edits in by_file.items():
        edits.sort(key=lambda e:e['start'])
        for a,b in zip(edits,edits[1:]):
            if a['end'] > b['start']:
                raise GuardError('overlapping edit intervals')
        result = source[rel]
        for edit in reversed(edits):
            result = result[:edit['start']] + edit['after'].encode('utf-8') + result[edit['end']:]
        expected[rel] = result
    if len(by_file) > limits['max_files'] or len(plan['edits']) > limits['max_edits'] or total_bytes > limits['max_replaced_bytes'] or growth > limits['max_output_growth_bytes']:
        raise GuardError('change budget exceeded; do not silently enlarge scope')
    for item in scope['preserve_tokens']:
        _keys(item, {'path','text','count'})
        rel = _rel(item['path'])
        if rel not in source or not _text(item['text']) or not _integer(item['count'],1):
            raise GuardError('invalid protected token')
        token = item['text'].encode('utf-8')
        if source[rel].count(token) != item['count'] or expected[rel].count(token) != item['count']:
            raise GuardError('protected token count mismatch')
    if require_review and pending:
        raise GuardError('semantic review pending: candidate cannot be written or verified')
    if snapshot(root) != baseline:
        raise GuardError('baseline drift during preflight')
    diff = ''.join(''.join(difflib.unified_diff(source[p].decode('utf-8').splitlines(True),expected[p].decode('utf-8').splitlines(True),fromfile='B1/'+p,tofile='B2/'+p)) for p in sorted(by_file))
    return expected, {'status':'no_change' if not plan['edits'] else 'preview',
                       'mechanical_status':'passed','review_status':'pending' if pending else 'attested',
                       'semantic_status':'not_independently_verified','baseline_id':baseline['snapshot_id'],
                       'scope_sha256':digest_json(scope),'plan_sha256':digest_json(plan),
                       'changed_files':sorted(by_file),'edit_count':len(plan['edits']),
                       'replaced_bytes':total_bytes,'positive_growth_bytes':growth,'diff':diff}


def preview(root: Path | str, baseline: dict, scope: dict, plan: dict) -> dict[str,Any]:
    return _compile(root,baseline,scope,plan,False)[1]


def _expected_snapshot(baseline: dict, expected: dict[str,bytes]) -> dict:
    value = {'schema_version':SCHEMA,
             'files':{p:{'sha256':hashlib.sha256(b).hexdigest(),'size':len(b),'mode':baseline['files'][p]['mode']} for p,b in expected.items()},
             'directories':baseline['directories'], 'directory_modes':baseline['directory_modes']}
    value['snapshot_id']=digest_json(value)
    return value


def verify(root: Path | str, baseline: dict, scope: dict, plan: dict, candidate: Path | str) -> dict[str,Any]:
    expected, info = _compile(root,baseline,scope,plan,True)
    observed = snapshot(candidate)
    if observed != _expected_snapshot(baseline,expected):
        raise GuardError('candidate differs from exact approved edits or preserved members')
    info['status'] = 'candidate_verified'
    info['candidate_id'] = observed['snapshot_id']
    return info


def _external(path: Path | str, root: Path | str) -> Path:
    path, root = _abs_clean(path), _abs_clean(root)
    if path == root or root in path.parents or path in root.parents:
        raise GuardError('output must be separate from source tree')
    return path


def apply(root: Path | str, baseline: dict, scope: dict, plan: dict, destination: Path | str) -> dict[str,Any]:
    root = _abs_clean(root)
    destination = _external(destination,root)
    if destination.exists():
        raise GuardError('destination exists; overwrite is forbidden')
    if not destination.parent.is_dir():
        raise GuardError('destination parent must already exist')
    expected, info = _compile(root,baseline,scope,plan,True)
    if not plan['edits']:
        return info
    # Exclusive new directory; source remains read-only. No publication occurs here.
    created = False
    try:
        destination.mkdir(exist_ok=False); created = True
        for rel in sorted(baseline['directories'],key=lambda p:(p.count('/'),p)):
            (destination/rel).mkdir(exist_ok=False)
        for rel,data in expected.items():
            target = destination/rel
            with target.open('xb') as file:
                file.write(data)
            os.chmod(target,baseline['files'][rel]['mode'])
        for rel in sorted(baseline['directories'],key=lambda p:(-p.count('/'),p)):
            os.chmod(destination/rel,baseline['directory_modes'][rel])
        if snapshot(root) != baseline:
            raise GuardError('baseline drift before delivery')
        candidate = snapshot(destination)
        if candidate != _expected_snapshot(baseline,expected):
            raise GuardError('candidate verification failed after writing')
        info['status'] = 'candidate_written'; info['candidate_id'] = candidate['snapshot_id']
        return info
    except Exception:
        if created:
            # Only the newly created candidate owned by this invocation is removed.
            shutil.rmtree(destination,ignore_errors=True)
        raise


def _read_json(path: str) -> Any:
    def unique(pairs: list) -> dict:
        result = {}
        for key,value in pairs:
            if key in result:
                raise GuardError('duplicate JSON key')
            result[key]=value
        return result
    def bad_constant(value: str) -> None:
        raise GuardError('non-finite JSON value')
    try:
        return json.loads(_read(_abs_clean(path)).decode('utf-8-sig'),object_pairs_hook=unique,parse_constant=bad_constant)
    except (ValueError,UnicodeError) as exc:
        raise GuardError('invalid UTF-8 JSON document') from exc


def _emit(value: Any, out: str | None, roots: list[str]) -> None:
    encoded=json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
    if out is None:
        print(encoded,end=''); return
    path=_abs_clean(out)
    for root in roots:
        path=_external(path,root)
    if not path.parent.is_dir():
        raise GuardError('report parent directory must exist')
    try:
        with path.open('xb') as file:
            file.write(encoded.encode('utf-8'))
    except FileExistsError as exc:
        raise GuardError('report exists; overwrite is forbidden') from exc


def main(argv: list[str] | None = None) -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version',action='version',version=VERSION)
    sub=parser.add_subparsers(dest='command',required=True)
    for command in ['snapshot','scan']:
        p=sub.add_parser(command); p.add_argument('--root',required=True); p.add_argument('--out')
    p=sub.add_parser('compare'); p.add_argument('--baseline',required=True); p.add_argument('--candidate',required=True); p.add_argument('--out')
    for command in ['preview','apply','verify']:
        p=sub.add_parser(command)
        for key in ['root','baseline','scope','plan']: p.add_argument('--'+key,required=True)
        if command=='apply': p.add_argument('--dest',required=True)
        if command=='verify': p.add_argument('--candidate',required=True)
        p.add_argument('--out')
    args=parser.parse_args(argv)
    try:
        roots=[getattr(args,key) for key in ['root','candidate','dest'] if getattr(args,key,None)]
        # Report preflight avoids modifying a candidate before discovering an invalid report path.
        if args.out:
            output=_abs_clean(args.out)
            for root in roots: _external(output,root)
            if output.exists(): raise GuardError('report exists; overwrite is forbidden')
            if not output.parent.is_dir(): raise GuardError('report parent directory must exist')
        if args.command=='snapshot': value=snapshot(args.root)
        elif args.command=='scan': value=scan(args.root)
        elif args.command=='compare': value=compare(_read_json(args.baseline),snapshot(args.candidate))
        else:
            inputs=(args.root,_read_json(args.baseline),_read_json(args.scope),_read_json(args.plan))
            if args.command=='preview': value=preview(*inputs)
            elif args.command=='verify': value=verify(*inputs,args.candidate)
            else: value=apply(*inputs,args.dest)
        _emit(value,args.out,roots)
        return 0
    except GuardError as exc:
        print(json.dumps({'status':'blocked','error':str(exc)},ensure_ascii=False),file=sys.stderr)
        return 2
    except (OSError,ValueError,TypeError,KeyError,UnicodeError) as exc:
        print(json.dumps({'status':'failed','error':type(exc).__name__},ensure_ascii=False),file=sys.stderr)
        return 3

if __name__=='__main__':
    raise SystemExit(main())
