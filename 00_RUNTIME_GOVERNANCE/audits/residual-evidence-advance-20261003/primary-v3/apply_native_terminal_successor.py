"""Two native Queue operations only, after separate exact Root authorization."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

PROJECT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
PRIMARY = PROJECT / '00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3'
FREEZE = PRIMARY / 'terminal-primary-repair/FOCUSED-FREEZE.json'
PROPOSAL = PRIMARY / 'NATIVE-TERMINAL-BINDINGS.json'
SUCCESSOR = PROJECT / '00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-evidence-successor-v3.json'
RUN_ID = 'run-20261003-residual-evidence-successor-v3'
AUDIT = PROJECT / '00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261003-140000'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

parser = argparse.ArgumentParser()
parser.add_argument('--authorization', type=Path, required=True)
parser.add_argument('--authorization-sha256', required=True)
args = parser.parse_args()
assert sha(FREEZE) == '98999206c9d5f67a80ecc013473e30f526313a5f315a5e3aabc96c6899ca1d60'
assert sha(PROPOSAL) == 'fba9f9a5754bcbe24467a654104e69657db0cc5e1cf277d5d30575d0e4072bc7'
frozen = json.loads(FREEZE.read_text())
proposal = json.loads(PROPOSAL.read_text())
for row in frozen['bound_files']:
    assert sha(row['path']) == row['sha256']
for row in frozen['changes']:
    assert sha(row['target']) == row['pre_sha256']
assert args.authorization.is_absolute() and not args.authorization.is_symlink()
assert sha(args.authorization) == args.authorization_sha256
for path in (SUCCESSOR, AUDIT):
    assert not path.exists() and not path.is_symlink()
assert SUCCESSOR.parent.resolve() == SUCCESSOR.parent
assert AUDIT.parent.resolve() == AUDIT.parent
queue_path = Path(frozen['queue_path'])
assert sha(queue_path) == frozen['queue_sha256']
queue = json.loads(queue_path.read_text())
assert queue['revision'] == 199
entry = Path(frozen['entrypoint'])
sys.path[:0] = [str(entry.parent), str(PROJECT / 'scripts')]
spec = importlib.util.spec_from_file_location('native_terminal_apply', entry)
engine = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = engine
spec.loader.exec_module(engine)
assert engine.engine_sha256() == frozen['entrypoint_sha256']
engine.V8_ROOT_PROFILE_CONTEXT = dict(frozen['root_context'])
assert engine.supersede_authorization_bindings(queue, queue_path) == proposal['bindings']
before_results = engine.successful_result_hashes(queue)
terminal = engine.supersede(queue_path, args.authorization, 199, frozen['queue_sha256'])
assert terminal['state'] == 'CANCELLED' and terminal['revision'] == 200
assert engine.successful_result_hashes(terminal) == before_results
engine.validate_queue_termination_source(terminal, queue_path)
successor = engine.successor_from_terminated(
    queue_path, Path(queue['catalog_path']), PROJECT, SUCCESSOR, RUN_ID, AUDIT,
)
assert successor['queue_id'] == queue['queue_id']
assert successor['run_id'] == RUN_ID and successor['revision'] == 0
assert successor['current_stage'] == 'STATUS' and successor['target_mode'] == 'AUDIT'
for field in ('plan_digest', 'audit_lineage', 'finding_snapshot_sha256', 'target_bindings_digest', 'continuation'):
    assert successor.get(field) is None
assert successor['phase_slice_bindings'] == []
assert successor['phase_slice_bindings_digest'] == engine.sha256_bytes(engine.canonical_json([]))
for task_id, record in successor['tasks'].items():
    assert record.get('approval') is None and record.get('lease') is None and record.get('result') is None
    assert record['attempts'] == 0
    assert record['status'] in {'PENDING', 'READY'} or (task_id == 'QUEUE-INIT' and record['status'] == 'SUCCEEDED')
engine.load_queue(SUCCESSOR)
assert all(sha(row['path']) == row['sha256'] for row in frozen['bound_files'])
print(json.dumps({
    'schema_version': 'paishu/native-terminal-successor-actual-v1',
    'terminal': {'path': str(queue_path), 'sha256': sha(queue_path), 'revision': 200, 'state': terminal['state']},
    'successor': {'path': str(SUCCESSOR), 'sha256': sha(SUCCESSOR), 'queue_id': successor['queue_id'],
                  'run_id': RUN_ID, 'revision': 0, 'stage': 'STATUS', 'target_mode': 'AUDIT', 'audit_directory': str(AUDIT)},
    'preserved_successful_result_hashes': before_results,
    'source_live_current_memory_writes': 0,
    'source_promotion_performed': False,
    'engine_sha256': engine.engine_sha256(),
}, indent=2))
