"""Task-owned fresh internal Current policy, only after native derived14 settles.

No authority envelope, promotion, memory mutation or Current build is performed.
"""
from pathlib import Path
import datetime as dt
import hashlib
import importlib.util
import json
import sys

PROJECT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
BASE = PROJECT / '00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3'
QUEUE = PROJECT / '00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-evidence-successor-v3.json'
OUT = BASE / 'fresh-current-source-selection-final'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    queue = json.loads(QUEUE.read_text())
    task = queue['tasks']['REMEDIATE-REFRESH-MANIFESTS']
    assert task['status'] == 'SUCCEEDED' and task['lease'] is None
    assert task['command_evidence']['exit_code'] == 0
    assert not OUT.exists(), 'frozen policy output already exists'
    script = PROJECT / 'scripts/rights_source_selection.py'
    spec = importlib.util.spec_from_file_location('fresh_source_inventory_only', script)
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    inventory = base.selected_inventory(PROJECT)
    names = {r['path'].split('/')[0] for r in inventory if r['path'].endswith('/SKILL.md') and r['path'].count('/') == 1}
    stamp = dt.datetime.now(dt.timezone.utc)
    policy = {
        'schema_version': 'paishu/rights-source-selection-v1',
        'project_root': str(PROJECT),
        'canonical_skill_root': str(PROJECT / 'portable-runtime/.codex/skills'),
        'scope': 'current-internal-only',
        'decision': 'include_reviewed_cleanroom',
        'excluded': [],
        'raw_portable_count': len(names),
        'selected_skill_count': len(names),
        'selected_source_inventory_sha256': base.sha(base.packed(inventory)),
        'source_review_manifest_sha256': sha(PROJECT / base.REVIEW),
        'root_decision_sha256': sha(PROJECT / base.FREEZE_PATH),
        'issued_at': stamp.isoformat(),
        'expires_at': (stamp + dt.timedelta(days=7)).isoformat(),
        'mutation_authority': False,
    }
    assert set(policy) == base.FIELDS and policy['root_decision_sha256'] == base.FREEZE
    OUT.mkdir(mode=0o700)
    pf = OUT / 'FRESH-SOURCE-SELECTION-POLICY.json'
    pf.write_text(json.dumps(policy, ensure_ascii=False, indent=2) + '\n')
    inv = OUT / 'SELECTED-INVENTORY.json'
    inv.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + '\n')
    # Use the genuine v3 constructor, not a substituted root or fake parity.
    sys.path.insert(0, str(PROJECT / 'scripts'))
    import rights_source_selection_v3
    selected = rights_source_selection_v3.Selection(PROJECT, pf, sha(pf))
    parity = selected.source_parity()
    implementations = [
        'scripts/current_package_contract.py', 'scripts/rights_source_selection.py',
        'scripts/rights_source_selection_v2.py', 'scripts/rights_source_selection_v3.py',
    ]
    packet = {
        'schema': 'paishu/fresh-current-source-policy-root-review-v1',
        'candidate_only': True, 'queue_id': queue['queue_id'], 'run_id': queue['run_id'],
        'queue_revision_observed': queue['revision'], 'queue_sha256_observed': sha(QUEUE),
        'derived14_native_stdout_sha256': task['command_evidence']['stdout_sha256'],
        'policy_relative_path': str(pf.relative_to(PROJECT)), 'policy_sha256': sha(pf),
        'selected_inventory_sha256': policy['selected_source_inventory_sha256'],
        'selected_inventory_file_sha256': sha(inv), 'selected_skill_count': len(names),
        'implementation_hashes': {r: sha(PROJECT / r) for r in implementations},
        'source_code_parity': parity,
        'Source_snapshot_sha256': sha(PROJECT / 'portable-runtime/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json'),
        'Source_root_meta': 'new actual inventory after Root Source10, Snapshot1, Live15 and native derived14; old D profile not reused',
        'current_review_categories': {'manual-review-required': 206, 'license-recorded-review-before-sharing': 85, 'reviewed-license-and-attribution': 47},
        'historical_rights': 'prior213 not retroactively licensed; current newseven record remains review-before-sharing',
        'public_distribution_authorized': False, 'host_memory_write_authorized': False,
        'Root_envelope': 'must be independently issued by Root for this exact policy and implementation set',
    }
    (OUT / 'ROOT-REVIEW-PACKET.json').write_text(json.dumps(packet, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(packet, ensure_ascii=False, sort_keys=True))

if __name__ == '__main__':
    main()
