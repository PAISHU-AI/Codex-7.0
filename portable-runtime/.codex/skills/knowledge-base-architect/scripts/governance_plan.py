#!/usr/bin/env python3
"""Bounded, read-only evidence planner. Python 3.10+, standard library only."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import sys

SCHEMA = 'paishu/kb-governance-input-v3'
ACTIONS = {'add', 'supplement', 'replace', 'coexist', 'conflict', 'no_retain', 'unknown'}
MAX_BYTES = 2 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_file(root, name):
    p = Path(name)
    require(isinstance(name, str) and p.parts and not p.is_absolute()
            and '..' not in p.parts and '\\' not in name, 'unsafe relative path')
    current = root
    for part in p.parts:
        current /= part
        require(not current.is_symlink(), 'symlink forbidden')
    require(current.is_file(), 'missing evidence file: ' + name)
    require(current.stat().st_size <= MAX_BYTES, 'file size limit')
    data = current.read_bytes()
    require(len(data) <= MAX_BYTES, 'file size limit')
    return data


def unique_rows(rows, label):
    require(isinstance(rows, list) and len(rows) <= 256, label + ' limit/type')
    out = {}
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get('id'), str)
                and row['id'].strip() and len(row['id']) <= 200, label + ' id')
        require(row['id'] not in out, 'duplicate id: ' + row['id'])
        out[row['id']] = row
    return out


def iso(value):
    if value is not None:
        require(isinstance(value, str) and len(value) == 10, 'invalid date')
        date.fromisoformat(value)
    return value


def build(root, packet_name):
    root = Path(root).absolute()
    require(root.is_dir() and not any(p.is_symlink() for p in [root, *root.parents]),
            'root missing or symlinked')
    require(root != Path('/'), 'unbounded root')
    raw = read_file(root, packet_name)
    packet = json.loads(raw)
    require(isinstance(packet, dict), 'packet must be object')
    require(packet.get('schema') == SCHEMA, 'schema mismatch')
    as_of = iso(packet.get('as_of'))
    require(as_of is not None, 'explicit as_of required')
    require(isinstance(packet.get('scope'), str) and packet['scope'].strip(), 'scope required')
    files = unique_rows(packet.get('files'), 'files')
    require(bool(files), 'empty evidence manifest')
    fingerprints = {}
    total = 0
    paths = set()
    for ident, row in files.items():
        name = row.get('path')
        require(isinstance(name, str) and name not in paths, 'duplicate/missing path')
        paths.add(name)
        body = read_file(root, name)
        total += len(body)
        require(total <= 16 * MAX_BYTES, 'total size limit')
        actual = digest(body)
        require(row.get('sha256') == actual, 'evidence drift: ' + ident)
        require(row.get('kind') in {'source', 'knowledge', 'index', 'projection', 'review'}, 'file kind')
        if row['kind'] == 'knowledge':
            require(name.endswith('.md'), 'knowledge must be Markdown')
            body.decode('utf-8')
        fingerprints[ident] = {'path': name, 'sha256': actual}
    existing = unique_rows(packet.get('existing'), 'existing')
    incoming = unique_rows(packet.get('incoming'), 'incoming')
    require(not set(existing) & set(incoming), 'existing/incoming id collision')
    nodes = dict(existing, **incoming)
    for row in nodes.values():
        require(row.get('file_id') in files, 'unbound node file')
        require(isinstance(row.get('source_ids'), list) and row['source_ids']
                and all(i in files and files[i]['kind'] == 'source' for i in row['source_ids']), 'unbound sources')
        for key in ('effective_from', 'effective_until', 'review_due_at'):
            iso(row.get(key))
        require(not (row.get('effective_from') and row.get('effective_until'))
                or row['effective_from'] <= row['effective_until'], 'reversed effective interval')
    search = packet.get('search', {})
    require(isinstance(search, dict), 'search must be object')
    require(isinstance(search.get('index_ids'), list) and search['index_ids']
            and all(i in files and files[i]['kind'] == 'index' for i in search['index_ids']), 'index-first evidence required')
    require(set(search.get('examined_ids', [])) == set(existing), 'existing search coverage mismatch')
    require(search.get('coverage') in {'bounded', 'partial'}, 'coverage required')
    require(isinstance(search.get('queries'), list) and search['queries']
            and all(isinstance(q,str) and q.strip() for q in search['queries']), 'search queries required')
    proposals = unique_rows(packet.get('decisions'), 'decisions')
    require(set(proposals) == set(incoming), 'one decision per incoming required')
    edges = packet.get('dependencies', [])
    require(isinstance(edges, list) and len(edges) <= 2048, 'dependency limit/type')
    graph = {}
    for edge in edges:
        require(isinstance(edge,list) and len(edge)==2 and all(x in files for x in edge), 'unbound dependency')
        graph.setdefault(edge[0],set()).add(edge[1])
    decisions = []
    changed = set()
    for ident, item in proposals.items():
        action = item.get('action')
        require(action in ACTIONS, 'unknown action')
        targets = item.get('targets', [])
        require(isinstance(targets,list) and len(targets)==len(set(targets))
                and all(t in existing for t in targets), 'invalid targets')
        require(action not in {'replace','supplement','coexist','conflict'} or targets, 'target required')
        require(action != 'add' or not targets, 'add cannot target existing')
        refs = item.get('evidence_ids', [])
        require(isinstance(refs,list) and refs and all(i in files for i in refs), 'decision evidence required')
        require(isinstance(item.get('rationale'),str) and item['rationale'].strip(), 'rationale required')
        row = incoming[ident]
        issues = []
        if not row.get('applicability'):
            issues.append('applicability_unknown')
        if search['coverage'] == 'partial':
            issues.append('search_partial')
        if row.get('review_due_at') and row['review_due_at'] < as_of:
            issues.append('review_due_not_expired')
        if row.get('effective_until') and row['effective_until'] < as_of:
            issues.append('explicitly_expired')
        if row.get('effective_from') and row['effective_from'] > as_of:
            issues.append('not_yet_effective')
        checks = item.get('checks', {})
        require(isinstance(checks, dict), 'checks must be object')
        for check in ('source_authority','applicability','claim_comparison'):
            if checks.get(check) is not True:
                issues.append(check + '_unreviewed')
        reviewer = item.get('reviewer')
        review_ref = item.get('review_file_id')
        if not isinstance(reviewer,str) or not reviewer.strip() or review_ref not in files or files[review_ref]['kind'] != 'review':
            issues.append('owner_review_missing')
        if action == 'replace':
            if set(row.get('supersedes', [])) != set(targets):
                issues.append('supersession_unproven')
            if checks.get('explicit_supersession') is not True:
                issues.append('supersession_unreviewed')
        if action == 'coexist' and checks.get('scope_distinction') is not True:
            issues.append('scope_distinction_unreviewed')
        if action == 'supplement' and checks.get('no_conflict') is not True:
            issues.append('compatibility_unreviewed')
        if action in {'conflict','unknown'}:
            issues.append('semantic_resolution_required')
        # Byte equality is a signal, never proof of equivalence across scope or source.
        equal = [t for t in targets if fingerprints[existing[t]['file_id']]['sha256'] == fingerprints[row['file_id']]['sha256']]
        decisions.append({'id':ident, 'action':action, 'targets':targets,
                          'status':'needs_review' if issues else 'reviewed_candidate',
                          'issues':issues, 'byte_equal_targets':equal,
                          'evidence_ids':refs, 'rationale':item['rationale']})
        if action in {'replace','supplement','conflict'}:
            changed.update(existing[t]['file_id'] for t in targets)
        changed.update(row['source_ids'])
    visited = set(changed)
    pending = list(changed)
    while pending:
        for child in graph.get(pending.pop(), ()):
            if child not in visited:
                visited.add(child)
                pending.append(child)
    result = {'schema':'paishu/kb-governance-plan-v3','mutation_authority':False,
              'scope':packet['scope'],'as_of':as_of,'packet_sha256':digest(raw),
              'root':str(root),'files':fingerprints,'search_coverage':search['coverage'],
              'decisions':decisions,'affected_file_ids':sorted(visited),
              'impact_coverage':'declared_edges_only',
              'unmapped_dependencies':'unknown; absence of an edge is not absence of impact',
              'status':'needs_review' if any(d['issues'] for d in decisions) else 'reviewed_candidate',
              'semantic_execution':'external_owner_receipts_not_authenticated',
              'apply_supported':False}
    result['plan_sha256'] = digest(encoded(result))
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode', choices=['plan','verify'])
    ap.add_argument('--root',required=True)
    ap.add_argument('--packet',required=True,help='relative to bounded root')
    ap.add_argument('--plan',help='relative to bounded root; verify only')
    args = ap.parse_args()
    try:
        result = build(args.root,args.packet)
        if args.mode == 'verify':
            require(bool(args.plan), '--plan required')
            expected = json.loads(read_file(Path(args.root).absolute(),args.plan))
            require(expected == result, 'plan drift or tampering')
            print(json.dumps({'ok':True,'status':'unchanged','plan_sha256':result['plan_sha256'],
                              'mutation_authority':False}))
        else:
            print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
        print(json.dumps({'ok':False,'status':'blocked','error':str(exc),'mutation_authority':False},ensure_ascii=False))
        return 2


if __name__ == '__main__':
    sys.exit(main())
