"""Read-only native bindings; does not create approval or mutate a Queue."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

PROJECT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
PRIMARY = PROJECT / '00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3'
FREEZE = PRIMARY / 'terminal-primary-repair/FOCUSED-FREEZE.json'
FREEZE_SHA = '98999206c9d5f67a80ecc013473e30f526313a5f315a5e3aabc96c6899ca1d60'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

assert sha(FREEZE) == FREEZE_SHA
frozen = json.loads(FREEZE.read_text())
for row in frozen['bound_files']:
    assert sha(row['path']) == row['sha256']
for row in frozen['changes']:
    assert sha(row['target']) == row['pre_sha256']
queue_path = Path(frozen['queue_path'])
assert sha(queue_path) == frozen['queue_sha256']
queue = json.loads(queue_path.read_text())
assert queue['revision'] == 199
entry = Path(frozen['entrypoint'])
sys.path[:0] = [str(entry.parent), str(PROJECT / 'scripts')]
spec = importlib.util.spec_from_file_location('native_terminal_prepare', entry)
engine = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = engine
spec.loader.exec_module(engine)
assert engine.engine_sha256() == frozen['entrypoint_sha256']
engine.V8_ROOT_PROFILE_CONTEXT = dict(frozen['root_context'])
bindings = engine.supersede_authorization_bindings(queue, queue_path)
assert sha(queue_path) == frozen['queue_sha256']
assert all(sha(row['path']) == row['sha256'] for row in frozen['bound_files'])
print(json.dumps({
    'schema_version': 'paishu/native-terminal-bindings-proposal-v1',
    'mutation_authority': False,
    'approval_created': False,
    'queue_written': False,
    'bindings': bindings,
    'engine_sha256': engine.engine_sha256(),
    'source_promotion_targets': frozen['changes'],
    'trusted_root_context': frozen['root_context'],
}, indent=2))
