from pathlib import Path
import hashlib
import importlib.util
import io
import json
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
TARGET = ROOT / 'tests/test_active_consumer_docs_contract.py'
METHOD = 'test_portable_authority_memory_direction_is_one_way'

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = ROOT
    return module

def run(module, method=None):
    suite = (unittest.TestSuite([module.ActiveConsumerDocsContractTests(method)]) if method
             else unittest.defaultTestLoader.loadTestsFromModule(module))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    return result, stream.getvalue()

original = load(TARGET, 'original_contract')
candidate = load(HERE / TARGET.name, 'candidate_contract')
base_result, base_log = run(original, METHOD)
result, log = run(candidate)
migration = candidate.read('docs/migration/portable-runtime-migration.md')
real_read = candidate.read
mutants = {
    'remove_observe_only': migration.replace('Host memories are observe-only', 'Host memories are restored'),
    'allow_create_copy': migration.replace('restore never creates, copies, renames or overwrites', 'restore creates, copies, renames or overwrites'),
    'allow_absent_creation': migration.replace('including when that directory is absent', 'except when that directory is absent'),
    'claim_memory_restored': migration.replace('memory_restored=false', 'memory_restored=true'),
    'accept_changed_host': migration.replace('host_memory_unchanged=true', 'host_memory_unchanged=false'),
    'expand_scope': migration.replace('restore_scope=code-skills-agents-runtime-prompt', 'restore_scope=all'),
    'accept_changed_observation': migration.replace('A changed observation fails\nverification', 'A changed observation passes\nverification'),
    'move_package_note': migration.replace('Keep\n`CURRENT_PACKAGE_RUNTIME.md` inside the package', 'Copy\n`CURRENT_PACKAGE_RUNTIME.md` into Host memory'),
    'redirect_note': migration.replace('never redirect it into Host\nmemory or rename it into `extensions/ad_hoc/notes`', 'redirect it into Host\nmemory or rename it into `extensions/ad_hoc/notes`'),
    'copy_for_parity': migration.replace('not a precondition that triggers memory copying', 'a precondition that triggers memory copying'),
    'reverse_copy': migration.replace('Do not refresh Canonical Portable by copying Live back into it', 'Refresh Canonical Portable by copying Live back into it'),
}
for name, command in {
    'legacy_review': 'executor review-live-only',
    'legacy_mirror': 'executor mirror-portable-to-live',
    'rsync_write': 'rsync -a portable-runtime/.codex/memories/ "$HOME/.codex/memories/"',
    'cp_write': 'cp -R portable-runtime/.codex/memories "$HOME/.codex/memories"',
    'mkdir_write': 'mkdir -p "$HOME/.codex/memories"',
    'rename_note': 'mv CURRENT_PACKAGE_RUNTIME.md "$HOME/.codex/memories/extensions/ad_hoc/notes/note.md"',
}.items():
    mutants[name] = migration + '\n```bash\n' + command + '\n```\n'
mutation_results = {}
for name, text in mutants.items():
    assert text != migration, name
    with patch.object(candidate, 'read', side_effect=lambda rel, text=text: text if rel == 'docs/migration/portable-runtime-migration.md' else real_read(rel)):
        mutant_result, _ = run(candidate, METHOD)
    mutation_results[name] = not mutant_result.wasSuccessful() and not mutant_result.errors
manifest = json.loads((HERE / 'CANDIDATE-MANIFEST.json').read_text())
unchanged = hashlib.sha256(TARGET.read_bytes()).hexdigest() == manifest['pre_sha256']
receipt = {'baseline_target_fails': not base_result.wasSuccessful(), 'candidate_tests_run':result.testsRun,'candidate_failures':len(result.failures),'candidate_errors':len(result.errors),'mutation_cases':len(mutants),'mutation_rejections':mutation_results,'production_test_unchanged':unchanged,'scope':'Only candidate test code loaded; ROOT reads real project documents; negative cases mock migration document text only; no production mutation.'}
(HERE / 'VALIDATION.json').write_text(json.dumps(receipt, indent=2)+'\n')
(HERE / 'VALIDATION.txt').write_text('BASELINE\n'+base_log+'\nCANDIDATE\n'+log)
print(json.dumps(receipt,indent=2))
assert result.wasSuccessful() and all(mutation_results.values()) and unchanged
