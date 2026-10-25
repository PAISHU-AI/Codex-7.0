"""Manual selected-file backup; no scheduling or live-memory restore."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import zipfile

LIMIT = 64 * 1024 * 1024
TOTAL = 256 * 1024 * 1024
RETAINED_ADDENDA = {
    'automations/no-automation-id-provided/memory.md',
    'extensions/ad_hoc/instructions.md',
    'extensions/union_addenda/20260824-memory-registry-live-variant-addendum.md',
    'extensions/union_addenda/20260824-memory-summary-live-variant-addendum.md',
    'extensions/raw_variant_preservation/20260824-live-raw-memories.md',
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def allowed(name):
    p = PurePosixPath(name)
    if not isinstance(name, str) or str(p) != name or p.is_absolute():
        return False
    if any(x in ('', '.', '..') for x in p.parts) or '\\' in name:
        return False
    return (name in ('MEMORY.md', 'memory_summary.md', 'raw_memories.md') or name in RETAINED_ADDENDA
            or (len(p.parts) == 2 and p.parts[0] == 'rollout_summaries' and p.suffix == '.md')
            or (len(p.parts) == 3 and p.parts[0] == 'skills' and p.name == 'SKILL.md')
            or (len(p.parts) == 4 and p.parts[:3] == ('extensions', 'ad_hoc', 'notes') and p.suffix == '.md'))


def target(path):
    p = Path(path).absolute()
    if p.is_symlink() or p.exists():
        raise ValueError('destination must not exist')
    parent = p.parent.resolve(strict=True)
    if '.codex' in (parent / p.name).parts or 'portable-runtime' in (parent / p.name).parts:
        raise ValueError('runtime destination forbidden')
    return parent / p.name


def read_selected(root, names):
    result = {}
    total = 0
    for name in names:
        if not allowed(name):
            raise ValueError('non-allowlisted path')
        p = root
        for part in PurePosixPath(name).parts:
            p = p / part
            if p.is_symlink():
                raise ValueError('symlink source forbidden')
        fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > LIMIT:
                raise ValueError('invalid or oversized source')
            data = stream.read(LIMIT + 1)
        total += len(data)
        if len(data) > LIMIT or total > TOTAL:
            raise ValueError('size limit exceeded')
        result[name] = data
    return result


def create(root, selection, output):
    root = Path(root).resolve(strict=True)
    names = json.loads(Path(selection).read_text())
    if not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names):
        raise ValueError('selection must be a nonempty JSON string list')
    if len(names) != len(set(names)) or len(names) > 2000:
        raise ValueError('duplicate or excessive selection')
    dest = target(output)
    if dest.is_relative_to(root):
        raise ValueError('backup destination must be outside source')
    data = read_selected(root, names)
    manifest = {'schema': 'selected-memory-backup/v1', 'atomic_host_snapshot': False,
                'files': {n: {'sha256': digest(b), 'size': len(b)} for n, b in data.items()}}
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('manifest.json', json.dumps(manifest, ensure_ascii=False))
        for name, body in data.items():
            archive.writestr('files/' + name, body)
    if read_selected(root, names) != data:
        raise ValueError('source drift; backup not published')
    blob = buffer.getvalue()
    fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(blob)
        stream.flush()
        os.fsync(stream.fileno())
    return {'archive': str(dest), 'sha256': digest(blob), 'files': len(data),
            'atomic_host_snapshot': False, 'encrypted': False}


def verified(path, expected):
    p = Path(path)
    if p.is_symlink() or p.stat().st_size > TOTAL + 1024 * 1024:
        raise ValueError('invalid archive')
    blob = p.read_bytes()
    if digest(blob) != expected:
        raise ValueError('archive SHA mismatch')
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        members = archive.infolist()
        if len(members) > 2001 or len({m.filename for m in members}) != len(members):
            raise ValueError('duplicate or excessive members')
        if sum(m.file_size for m in members) > TOTAL + 1024 * 1024:
            raise ValueError('expanded size exceeded')
        for m in members:
            if m.file_size > LIMIT or stat.S_ISLNK(m.external_attr >> 16):
                raise ValueError('invalid archive member')
        manifest = json.loads(archive.read('manifest.json'))
        if manifest.get('schema') != 'selected-memory-backup/v1':
            raise ValueError('unsupported manifest')
        files = manifest['files']
        if not files or any(not allowed(n) for n in files):
            raise ValueError('unsafe member path')
        if {m.filename for m in members} != {'manifest.json'} | {'files/' + n for n in files}:
            raise ValueError('unexpected members')
        data = {}
        for name, record in files.items():
            body = archive.read('files/' + name)
            if len(body) != record['size'] or digest(body) != record['sha256']:
                raise ValueError('member content mismatch')
            data[name] = body
        return data


def restore(path, expected, output):
    dest = target(output)
    data = verified(path, expected)
    dest.mkdir(mode=0o700)
    for name, body in data.items():
        p = dest / name
        p.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(body)
    if read_selected(dest, data) != data:
        raise ValueError('restored byte verification failed')
    return {'restored_directory': str(dest), 'files': len(data), 'byte_verified': True,
            'live_restore': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    b = sub.add_parser('backup')
    b.add_argument('--source', required=True)
    b.add_argument('--selection', required=True)
    b.add_argument('--output', required=True)
    for name in ('verify', 'restore-test'):
        s = sub.add_parser(name)
        s.add_argument('--archive', required=True)
        s.add_argument('--sha256', required=True)
        if name == 'restore-test':
            s.add_argument('--output', required=True)
    a = p.parse_args()
    if a.command == 'backup':
        result = create(a.source, a.selection, a.output)
    elif a.command == 'verify':
        result = {'verified_files': len(verified(a.archive, a.sha256))}
    else:
        result = restore(a.archive, a.sha256, a.output)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
