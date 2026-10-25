"""Test-only exact pre-timeout catalog; never a production catalog fallback."""
from pathlib import Path
import hashlib
import json
from unittest import mock

HISTORICAL_SHA256 = 'fc769a2166a2aef675688eb067279c4e1bd1698cf241483ef4c45b9bb394f283'

def materialize_historical_catalog(root, agent):
    source = Path(__file__).parent / 'fixtures/catalog-fc769a2166a2.json'
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HISTORICAL_SHA256:
        raise AssertionError('historical catalog fixture hash drift')
    value = json.loads(raw)
    binding = value['capability_registry']
    registry = (agent / binding['path']).read_bytes()
    if 'sha256:' + hashlib.sha256(registry).hexdigest() != binding['sha256']:
        raise AssertionError('historical catalog registry hash drift')
    catalog = root / 'historical-agent/contracts/executable-task-catalog.json'
    catalog.parent.mkdir(parents=True)
    catalog.write_bytes(raw)
    (catalog.parent / 'internal-capability-registry.json').write_bytes(registry)
    return catalog

def historical_catalog_io(test, runtime, agent, catalog):
    """Only historical ledger catalog reads redirect; validators stay intact."""
    canonical = (agent / 'contracts/executable-task-catalog.json').resolve()
    for name in ('read_json', 'sha256_file'):
        original = getattr(runtime, name)
        def read(path, *args, _original=original, **kwargs):
            target = catalog if Path(path).resolve() == canonical else path
            return _original(target, *args, **kwargs)
        patcher = mock.patch.object(runtime, name, side_effect=read)
        patcher.start()
        test.addCleanup(patcher.stop)
