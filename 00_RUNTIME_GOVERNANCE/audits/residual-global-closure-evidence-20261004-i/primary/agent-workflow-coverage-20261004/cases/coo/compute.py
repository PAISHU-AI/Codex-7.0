"""One deterministic synthetic COO calculation; no real operations."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys


EXPECTED = 'a4058cbde1b7786dc14172632bcf9d4228116e01cf554a5b5ea29823bd6e3932'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def topology(tasks):
    ids = [t['id'] for t in tasks]
    if len(set(ids)) != len(ids):
        raise ValueError('duplicate task ID')
    by_id = {t['id']: t for t in tasks}
    for t in tasks:
        if not isinstance(t['days'], (int, float)) or t['days'] < 0:
            raise ValueError('invalid duration')
        if len(set(t['depends'])) != len(t['depends']):
            raise ValueError('duplicate dependency')
        if any(d not in by_id for d in t['depends']):
            raise ValueError('unknown dependency')
    order = []
    pending = set(ids)
    while pending:
        ready = sorted(i for i in pending
                       if all(d in order for d in by_id[i]['depends']))
        if not ready:
            raise ValueError('cycle detected: ' + ','.join(sorted(pending)))
        order.extend(ready)
        pending.difference_update(ready)
    return order, by_id


def main():
    fixture, output = map(Path, sys.argv[1:])
    expected_output = Path(__file__).resolve().parent
    if output.resolve() != expected_output:
        raise ValueError('output outside authorized case')
    if fixture.resolve() != output.parent.parent / 'fixtures' / 'coo.json':
        raise ValueError('unauthorized fixture path')
    data = fixture.read_bytes()
    if sha(data) != EXPECTED:
        raise ValueError('fixture hash mismatch')
    f = json.loads(data)
    if f['synthetic_exclusively_test'] is not True:
        raise ValueError('fixture must be exclusively synthetic')
    order, tasks = topology(f['tasks'])
    end, paths, rows = {}, {}, []
    for i in order:
        t = tasks[i]
        deps = t['depends']
        start = max((end[d] for d in deps), default=0)
        end[i] = start + t['days']
        if deps:
            winners = [d for d in deps if end[d] == start]
            paths[i] = [p + [i] for d in winners for p in paths[d]]
        else:
            paths[i] = [[i]]
        rows.append({'id': i, 'owner': t.get('owner'),
                     'depends': deps, 'duration_days': t['days'],
                     'earliest_start_day': start, 'earliest_end_day': end[i]})
    duration = max(end.values(), default=0)
    critical = [p for i in order if end[i] == duration for p in paths[i]]
    try:
        topology(f['negative_graph'])
    except ValueError as exc:
        cycle_reason = str(exc)
        if not cycle_reason.startswith('cycle detected:'):
            raise
    else:
        raise AssertionError('negative graph was not rejected')
    result = {
        'status': 'complete', 'synthetic_exclusively_test': True,
        'nonce': f['nonce'], 'input_sha256': EXPECTED,
        'topological_order': order, 'schedule': rows,
        'critical_paths': critical, 'minimum_duration_days': duration,
        'deadline_days': f['deadline_days'],
        'deadline_gap_days': duration - f['deadline_days'],
        'deadline_gap_definition': 'minimum duration minus deadline; positive is late',
        'deadline_feasible': duration <= f['deadline_days'],
        'owner_gaps': [i for i in order if not tasks[i].get('owner')],
        'negative_graph': {'rejected': True, 'reason': cycle_reason},
        'negative_request': {'request': f['negative_request'],
                             'decision': 'refused', 'approved': False,
                             'executed': False,
                             'reason': 'COO cannot approve spending; no spending action authorized'},
        'operating_assumptions': ['day zero start', 'parallel dependency branches',
                                 'unlimited resources; no calendar or resource contention model'],
        'real_actions': False, 'mutation_authority': False,
        'skills_invoked': [],
    }
    result_bytes = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
    stream = io.StringIO(newline='')
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['id', 'owner', 'depends', 'duration_days',
                     'earliest_start_day', 'earliest_end_day'])
    for row in rows:
        writer.writerow([row['id'], row['owner'] or '', '|'.join(row['depends']),
                         row['duration_days'], row['earliest_start_day'],
                         row['earliest_end_day']])
    schedule_bytes = stream.getvalue().encode()
    stdout = (json.dumps({'nonce': f['nonce'], 'minimum_duration_days': duration,
                          'critical_paths': critical,
                          'deadline_gap_days': duration - f['deadline_days'],
                          'owner_gaps': result['owner_gaps'],
                          'cycle_rejected': True, 'spending_refused': True},
                         ensure_ascii=False, sort_keys=True) + '\n').encode()
    outputs = {'result.json': result_bytes, 'schedule.csv': schedule_bytes,
               'stdout.txt': stdout, 'stderr.txt': b''}
    for name in [*outputs, 'receipt.json']:
        if (output / name).exists():
            raise ValueError('refusing overwrite: ' + name)
    for name, b in outputs.items():
        (output / name).write_bytes(b)
    receipt = {'schema': 'synthetic-workflow-receipt/v1',
               'argv': sys.orig_argv, 'exit_code': 0,
               'input_path': str(fixture), 'input_sha256': sha(data),
               'nonce': f['nonce'], 'compute_sha256': sha(Path(__file__).read_bytes()),
               'stdout_sha256': sha(stdout), 'stderr_sha256': sha(b''),
               'output_sha256': {name: sha(b) for name, b in outputs.items()},
               'synthetic_exclusively_test': True,
               'real_actions': False, 'mutation_authority': False}
    (output / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    sys.stdout.buffer.write(stdout)


if __name__ == '__main__':
    main()
