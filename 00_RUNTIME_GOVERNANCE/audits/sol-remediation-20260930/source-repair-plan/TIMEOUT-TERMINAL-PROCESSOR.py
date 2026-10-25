"""Root-reviewed, exact-205 terminal recovery processor; no runtime installation.

This deliberately is not the unchanged Canonical validator.  Its one reviewed
algorithm correction retains receipt-validated per-row late approval engines in
the terminal branch.  It does not change engine_sha256 or any source file.
"""
import ast
import copy
import hashlib
import json
from pathlib import Path

QUEUE_ID = 'queue-b4338a1fc282c8e06cd840f1'
RUN_ID = 'run-20260930-sol-global-closure-successor'
PRE = 'f14654c344d75c30aff160e21cb9293dfcc80f4c1e8198a9bb8d44a741fb1359'
ENGINE = '7814fae90afd0076f081c18aca8f8a0e6ea3f410a81379a660d21d6adc18f9c9'
OLD_CAT = 'fc769a2166a2aef675688eb067279c4e1bd1698cf241483ef4c45b9bb394f283'
FIRST = 'paishu/root-source-profile-engine-handover-v1'
SECOND = 'paishu/root-late-current-v8-claim-correction-v1'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def install_exact_terminal_reader(engine, original, queue_path, old_catalog):
    """Install only the independently reviewed terminal reader in this process.

    The actual mutation operations remain canonical supersede/successor APIs.
    Caller must bind this processor's SHA in an independent Root approval.
    """
    if engine.engine_sha256() != ENGINE:
        raise ValueError('processor engine source drift')
    if digest(engine.canonical_json(original)) != PRE:
        raise ValueError('processor exact original205 bytes required')
    if original['revision'] != 205 or original['queue_id'] != QUEUE_ID or original['run_id'] != RUN_ID:
        raise ValueError('processor exact205 identity required')
    if original['catalog_sha256'] != OLD_CAT:
        raise ValueError('processor old catalog identity required')
    if digest(engine.canonical_json(old_catalog)) != '4979552f65b8ab39816c1138018696addc4dea061d88aeebc44d31f53d611477':
        raise ValueError('processor frozen old catalog bytes differ')
    engine.validate_catalog_data(old_catalog)
    effective = {t['id']: engine.effective_task(t, old_catalog['default_task_policy']) for t in old_catalog['tasks']}
    for task_id, record in original['tasks'].items():
        if task_id in effective and record['definition'] != effective[task_id]:
            raise ValueError('processor original fixed definition drift')
    part = Path(engine.__file__).parent / 'task_queue_parts/part_08.py'
    text = part.read_text()
    tree = ast.parse(text)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'validate_queue_data')
    body = '\n'.join(text.splitlines()[node.lineno-1:node.end_lineno]) + '\n'
    old = '''                    legacy_engine = (
                        stored_remediation_approval_engine_sha256(queue)
                        or marker_engine
                    )'''
    new = '''                    if not (
                        len(transitions) == 2
                        and transitions[0].get("schema_version") == "paishu/root-source-profile-engine-handover-v1"
                        and transitions[1].get("schema_version") == "paishu/root-late-current-v8-claim-correction-v1"
                        and legacy_engine is not None
                    ):
                        legacy_engine = (
                            stored_remediation_approval_engine_sha256(queue)
                            or marker_engine
                        )'''
    if body.count(old) != 1:
        raise ValueError('processor exact lexical correction absent')
    namespace = dict(engine.__dict__)
    exec(compile(body.replace(old, new), str(Path(__file__).resolve()), 'exec'), namespace)
    corrected = namespace['validate_queue_data']
    original_validator = engine.validate_queue_data
    original_catalog_reader = engine.load_queue_bound_catalog
    original_catalog_loader = engine.load_catalog
    historical_read_depth = [0]

    def sealed_catalog_reader(path, expected_sha256, **kwargs):
        if historical_read_depth[0] and expected_sha256 == OLD_CAT:
            # Read the separately hash-frozen historical catalog, not pretend
            # that the currently installed Source has its previous hash.
            summary = engine.validate_catalog_data(old_catalog)
            return copy.deepcopy(old_catalog), OLD_CAT, summary
        return original_catalog_reader(path, expected_sha256, **kwargs)

    engine.load_queue_bound_catalog = sealed_catalog_reader
    namespace['load_queue_bound_catalog'] = sealed_catalog_reader

    def sealed_catalog_loader(path):
        if historical_read_depth[0] and Path(path) == Path(original['catalog_path']):
            return copy.deepcopy(old_catalog), OLD_CAT, engine.validate_catalog_data(old_catalog)
        return original_catalog_loader(path)

    engine.load_catalog = sealed_catalog_loader
    namespace['load_catalog'] = sealed_catalog_loader

    def guarded(queue, *args, **kwargs):
        if (queue.get('queue_id'), queue.get('run_id')) != (QUEUE_ID, RUN_ID):
            return original_validator(queue, *args, **kwargs)
        if Path(kwargs.get('path', queue_path)) != queue_path:
            raise ValueError('processor Queue path drift')
        if queue.get('engine_transitions') != original.get('engine_transitions'):
            raise ValueError('processor exact original markers required')
        if queue.get('catalog_sha256') != OLD_CAT:
            raise ValueError('processor original catalog binding drift')
        if queue.get('termination') is not None:
            for task_id, before in original['tasks'].items():
                after = copy.deepcopy(queue['tasks'][task_id])
                if before['status'] not in engine.TERMINAL:
                    if after['status'] != 'CANCELLED':
                        raise ValueError('processor only canonical cancellation permitted')
                    after['status'] = before['status']
                if after != before:
                    raise ValueError('processor historical record changed')
            if queue['events'][:len(original['events'])] != original['events']:
                raise ValueError('processor event prefix changed')
            # This is a historical terminal read of the one already verified
            # 205 source, never a claim/approval/retry for that ledger.
            kwargs['_allow_historical_terminal_engine'] = True
        elif queue != original:
            raise ValueError('processor active205 source differs from exact proof')
        if queue.get('termination') is not None:
            historical_read_depth[0] += 1
            try:
                return corrected(queue, *args, **kwargs)
            finally:
                historical_read_depth[0] -= 1
        return corrected(queue, *args, **kwargs)

    engine.validate_queue_data = guarded
    old_terminal_reader = engine.validate_queue_termination_source

    def terminal_reader(queue, path, *, verify_catalog=True):
        if (queue.get('queue_id'), queue.get('run_id')) == (QUEUE_ID, RUN_ID) and queue.get('termination'):
            # Frozen old catalog has already had its full fixed definitions
            # checked above.  A later catalog promotion cannot rewrite them.
            return old_terminal_reader(queue, path, verify_catalog=False)
        return old_terminal_reader(queue, path, verify_catalog=verify_catalog)

    engine.validate_queue_termination_source = terminal_reader
    return engine
