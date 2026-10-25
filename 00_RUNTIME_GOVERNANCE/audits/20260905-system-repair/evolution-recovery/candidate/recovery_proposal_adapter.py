"""Read-only proposal boundary. No queue publication or pointer mutation API."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

TRUSTED_FIXTURE_VALIDATOR_SHA256 = "a7bf6d1f223cdebbdbdd0eea3246c8d3bb202fe5651928fdea336aedfb25afe7"

ALLOWED = frozenset({
    'STALE_COMPLETE_AUDIT_SUCCESSOR_ENGINE',
    'STALE_DELEGATED_EXACT14_POSTSTATE',
    'STALE_REMEDIATION_APPROVAL_ENGINE',
})
COVERAGE = frozenset({'schema', 'identity', 'catalog', 'registry', 'historical_artifacts',
                      'approvals', 'results', 'leases', 'task_states', 'lineage', 'all_error_conditions'})

class Rejected(ValueError):
    pass

def require(condition, code):
    if not condition:
        raise Rejected(code)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(path):
    path = Path(path)
    require(path.is_absolute() and '..' not in path.parts, 'NON_CANONICAL_PATH')
    require(path == path.resolve(), 'SYMLINK_OR_PATH_ALIAS')
    for part in [path, *path.parents]:
        require(not part.is_symlink(), 'SYMLINK_PATH')
    return path

def snapshot(path, expected, private=False):
    path = canonical(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode), 'NON_REGULAR')
        if private:
            require(stat.S_IMODE(before.st_mode) == 0o600, 'SOURCE_MODE')
        with os.fdopen(os.dup(fd), 'rb') as stream:
            raw = stream.read()
        after = os.fstat(fd)
        identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        require(identity(before) == identity(after), 'READ_RACE')
        require(identity(after) == identity(path.stat()), 'PATH_RACE')
        require(digest(raw) == expected, 'HASH_DRIFT')
        return raw, identity(after)
    finally:
        os.close(fd)

def review(policy_path, expected_policy_sha256, *, dry_run=True):
    """Return a non-executable proposal; dry_run=False is deliberately unsupported.

    The policy hash is an external reviewer trust anchor, not user approval.
    This version supports only its byte-pinned fixture validator. Production is blocked.
    """
    require(dry_run is True, 'PUBLICATION_UNSUPPORTED')
    raw, policy_identity = snapshot(policy_path, expected_policy_sha256)
    policy = json.loads(raw)
    require(policy.get('schema') == 'paishu-recovery/reviewer-policy-v1', 'POLICY_SCHEMA')
    require(policy.get('validator_profile') == 'exhaustive-readonly-v1', 'VALIDATOR_PROFILE')
    require(policy.get('evaluation_scope') == 'fixture-only', 'PRODUCTION_VERIFIER_UNAVAILABLE')
    bindings = policy['bindings']
    require(set(bindings) == {'source', 'pointer', 'catalog', 'registry', 'engine', 'validator', 'historical', 'poststate'}, 'BINDINGS')
    captured = {name: snapshot(row['path'], row['sha256'], name == 'source') for name, row in bindings.items()}
    require(digest(captured['validator'][0]) == TRUSTED_FIXTURE_VALIDATOR_SHA256, 'UNREGISTERED_VALIDATOR')
    source = json.loads(captured['source'][0])
    require(source.get('schema_version') == 'TEST-ONLY-complete-ledger-v1', 'PRODUCTION_SOURCE_FORBIDDEN')
    require(source.get('state') == 'PARTIAL' and source.get('current_stage') == 'CLOSEOUT'
            and source.get('target_mode') == 'REMEDIATE', 'SOURCE_STATE')
    require(type(source.get('revision')) is int and source['revision'] > 0, 'SOURCE_REVISION')
    tasks = source.get('tasks')
    require(isinstance(tasks, dict) and tasks, 'TASK_SHAPE')
    require(all(isinstance(t, dict) and t.get('lease') is None and t.get('status') not in
                {'RUNNING', 'WAITING_APPROVAL'} for t in tasks.values()), 'LEASE_OR_ACTIVE_TASK')
    require(source.get('catalog_sha256') == bindings['catalog']['sha256'], 'CATALOG_DRIFT')
    identity = {key: source[key] for key in ('queue_id', 'run_id', 'revision')}
    require(identity == policy['source_identity'], 'SOURCE_IDENTITY')
    pointer = json.loads(captured['pointer'][0])
    require(pointer == {'queue_id': identity['queue_id'], 'source_path': bindings['source']['path']}, 'POINTER_CAS')
    new = policy['proposal_identity']
    require(set(new) == {'run_id', 'audit_id', 'queue_path', 'audit_directory'}, 'NEW_IDENTITY')
    require(new['run_id'] not in policy['known_run_ids'] and new['run_id'] != identity['run_id'], 'RUN_ID_REUSE')
    require(new['audit_id'] not in policy['known_audit_ids'], 'AUDIT_ID_REUSE')
    for key in ('queue_path', 'audit_directory'):
        require(not canonical(new[key]).exists(), 'OCCUPIED_TARGET')
    # The reviewer pins this executable after checking its exhaustive, read-only contract.
    # No engine is called, and caller-supplied receipts/error codes are never accepted.
    request = {'bindings': bindings, 'source_identity': identity}
    completed = subprocess.run([sys.executable, '-I', '-B', '-c', captured['validator'][0].decode('utf-8')],
        input=json.dumps(request), text=True, capture_output=True, timeout=20, check=False)
    require(completed.returncode == 0 and not completed.stderr, 'VALIDATOR_EXECUTION')
    receipt = json.loads(completed.stdout)
    require(receipt.get('schema') == 'paishu-recovery/exhaustive-validation-v1', 'RECEIPT_SCHEMA')
    require(set(receipt.get('coverage', [])) == COVERAGE, 'INCOMPLETE_VALIDATOR')
    require(receipt.get('input_hashes') == {n: r['sha256'] for n, r in bindings.items()}, 'RECEIPT_BINDING')
    errors = receipt.get('errors')
    require(isinstance(errors, list) and len(errors) == 1 and errors[0] in ALLOWED, 'UNPROVEN_OR_MULTIPLE_ERRORS')
    for name, row in bindings.items():
        require(snapshot(row['path'], row['sha256'], name == 'source') == captured[name], 'POST_VALIDATION_RACE')
    require(snapshot(policy_path, expected_policy_sha256) == (raw, policy_identity), 'POLICY_RACE')
    for key in ('queue_path', 'audit_directory'):
        require(not canonical(new[key]).exists(), 'OCCUPIED_TARGET')
    return {'schema': 'paishu-recovery/fresh-audit-proposal-v1', 'evaluation_scope': 'fixture-only', 'executable_queue': False,
            'mutation_authority': False, 'approval_authority': False, 'publication_supported': False,
            'stages': ['STATUS', 'AUDIT'], 'source_reference': identity,
            'source_sha256': bindings['source']['sha256'], 'pointer_pre_sha256': bindings['pointer']['sha256'],
            'validator_receipt_sha256': digest(completed.stdout.encode()), 'observed_error': errors[0],
            'proposed_identity': new, 'policy_sha256': expected_policy_sha256,
            'requires': ['independent proposal review', 'separate queue creation capability', 'new audit evidence'],
            'denied_actions': ['Live', 'Current', 'delete', 'Portable', 'memory', 'provider']}
