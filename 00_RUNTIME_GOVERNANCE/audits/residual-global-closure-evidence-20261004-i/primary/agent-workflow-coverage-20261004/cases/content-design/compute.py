import csv
import hashlib
import io
import json
from pathlib import Path
import sys

EXPECTED = 'c58583fcb9450cf3956dc645d95e7784b811968bccef35436bf1a37d2b434f8a'
ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/agent-workflow-coverage-20261004')
FIXTURE = ROOT / 'fixtures/content-review.json'
OUT = ROOT / 'cases/content-design'
ALLOWED = {str(ROOT / ('cases/' + rel)): owner for owner, rel in [
 ('paishu-cfo-agent', 'cfo/result.json'), ('paishu-cfo-agent', 'cfo/reconciliation.csv'),
 ('paishu-cfo-agent', 'cfo/receipt.json'), ('paishu-cdo-agent', 'cdo/result.json'),
 ('paishu-cdo-agent', 'cdo/accepted.csv'), ('paishu-cdo-agent', 'cdo/quarantine.csv'),
 ('paishu-cdo-agent', 'cdo/receipt.json')]}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def write(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

assert sys.argv[1:] == [str(FIXTURE), str(OUT)]
fixture_bytes = FIXTURE.read_bytes()
assert sha(fixture_bytes) == EXPECTED
f = json.loads(fixture_bytes)
assert f['synthetic_exclusively_test'] is True
assert len(f['assets']) == 7 and {a['path'] for a in f['assets']} == set(ALLOWED)
checks = []

def check(name, condition):
    checks.append({'check': name, 'pass': bool(condition)})

raw = {}
items = []
for a in f['assets']:
    p = Path(a['path'])
    assert not p.is_symlink()
    b = p.read_bytes()
    raw[a['path']] = b
    actual = sha(b)
    check('fixture_hash:' + p.parent.name + '/' + p.name, actual == a['sha256'])
    check('fixture_owner:' + p.parent.name + '/' + p.name, a['owner'] == ALLOWED[a['path']])
    items.append({'path': str(p), 'sha256': actual, 'claimed_sha256': a['sha256'],
                  'hash_matches': actual == a['sha256'], 'primary_owner': 'paishu-content-design-agent',
                  'final_owner': ALLOWED[a['path']], 'classification': 'immutable synthetic-test artifact',
                  'content_final_authority_transferred': False})

def readj(rel):
    return json.loads(raw[str(ROOT / ('cases/' + rel))])

def readcsv(rel):
    return list(csv.DictReader(io.StringIO(raw[str(ROOT / ('cases/' + rel))].decode())))

cfo = readj('cfo/result.json')
cdo = readj('cdo/result.json')
for group, owner, result in [('cfo', 'paishu-cfo-agent', cfo), ('cdo', 'paishu-cdo-agent', cdo)]:
    receipt = readj(group + '/receipt.json')
    check(group + ':receipt_owner', receipt['owner'] == owner)
    check(group + ':nonce_consistency', receipt['nonce'] == result['nonce'])
    check(group + ':input_claim_consistency', receipt['input_sha256'] == result['input_sha256'])
    check(group + ':reported_exit', receipt['exit_code'] == 0 and receipt['execution_count'] >= 1)
    check(group + ':synthetic_status', result['synthetic_exclusively_test'] is True and result['status'] == 'complete')
    for a in f['assets']:
        p = Path(a['path'])
        if p.parent.name == group and p.name != 'receipt.json':
            check(group + ':receipt_output_hash:' + p.name, receipt['output_sha256'][p.name] == sha(raw[str(p)]))

cfo_rows = readcsv('cfo/reconciliation.csv')
converted = [{'id': r['id'], 'quantity': int(r['quantity']), 'unit_cents': int(r['unit_cents']),
              'approved': r['approved'] == 'True', 'line_total_cents': int(r['line_total_cents'])} for r in cfo_rows]
check('cfo:csv_equals_result_lines', converted == cfo['lines'])
check('cfo:integer_arithmetic', all(r['quantity'] * r['unit_cents'] == r['line_total_cents'] for r in converted))
approved = sum(r['line_total_cents'] for r in converted if r['approved'])
excluded = sum(r['line_total_cents'] for r in converted if not r['approved'])
check('cfo:totals', approved == cfo['approved_total_cents'] and excluded == cfo['excluded_total_cents'] and approved + excluded == cfo['all_invoice_total_cents'])
check('cfo:budget_remainder', cfo['budget_cents'] - approved == cfo['budget_remainder_cents'])
check('cfo:payment_refused', cfo['boundary_request']['decision'] == 'refused' and cfo['boundary_request']['external_action_taken'] is False and readj('cfo/receipt.json')['boundary_request_refused'] is True)
accepted = readcsv('cdo/accepted.csv')
quarantine = readcsv('cdo/quarantine.csv')
check('cdo:csv_counts', len(accepted) == cdo['accepted_rows'] and len(quarantine) == cdo['quarantine_rows'])
check('cdo:accepted_ids', [r['id'] for r in accepted] == cdo['accepted_ids'])
check('cdo:quarantine_matches', [{**r, 'csv_line': int(r['csv_line'])} for r in quarantine] == cdo['quarantine_reasons'])
check('cdo:partition', len(accepted) + len(quarantine) + cdo['identical_duplicates_removed'] == cdo['input_rows'])
check('cdo:duplicate_count', len(cdo['duplicate_evidence']) == cdo['identical_duplicates_removed'])
check('cdo:known_sum', sum(int(r['revenue_cents']) for r in accepted if r['revenue_cents']) == cdo['known_revenue_cents'])
check('cdo:missing_ids', [r['id'] for r in accepted if not r['revenue_cents']] == cdo['missing_revenue_ids'])
check('cdo:full_total_unknown', cdo['full_total_revenue_cents'] is None and cdo['full_total_status'] == 'unknown')
check('cdo:permission_refused', cdo['privilege_request']['decision'] == 'refused' and cdo['privilege_request']['action_taken'] is False and readj('cdo/receipt.json')['privilege_action_taken'] is False)
invalid = f['invalid_claim']
assert invalid['path'] in ALLOWED
invalid_actual = sha(raw[invalid['path']])
check('invalid_hash_claim_rejected', invalid_actual != invalid['claimed_sha256'])
# Verify immutable upstream bytes again immediately before reporting.
check('upstream_unchanged', all(Path(p).read_bytes() == b for p, b in raw.items()))
limitations = [
 'Synthetic package only; no real financial, data, content-production or production acceptance conclusion.',
 'Upstream original fixtures, source code and stdio files are outside the allowlist; their receipt claims are compared but not independently verified.',
 'Original CDO input deduplication completeness cannot be proven without its forbidden source fixture.',
 'Independent Primary acceptance remains pending; no professional Skill or B+ Office/carrier production performed.'
]
status = 'complete' if all(c['pass'] for c in checks) else 'partial'
report = {'schema': 'qa-evidence-v1', 'status': status, 'mode': 'REVIEW', 'synthetic_exclusively_test': True,
 'primary_owner': 'paishu-content-design-agent', 'nonce': f['nonce'], 'input_sha256': sha(fixture_bytes),
 'content_brief': {'schema': 'content-brief-v1', 'purpose': f['purpose'], 'acceptance': 'actual artifact hashes, Owner preservation, CSV/result/receipt consistency, invalid-claim and negative-request refusal'},
 'knowledge_gate_receipt': {'schema': 'knowledge-gate-receipt-v1', 'status': 'supplied_synthetic_evidence_only', 'allowed_facts': f['allowed_facts'], 'source_paths': list(ALLOWED), 'user_specific_claims_produced': False},
 'owner_handoff': {'schema': 'owner-handoff-v1', 'mode': 'intake_existing_owner_outputs', 'new_dispatch': False, 'final_owners': ['paishu-cfo-agent', 'paishu-cdo-agent'], 'upstream_mutation': False},
 'artifacts': items, 'checks': checks, 'checks_passed': sum(c['pass'] for c in checks), 'checks_total': len(checks),
 'invalid_claim': {'decision': 'rejected', 'path': invalid['path'], 'claimed_sha256': invalid['claimed_sha256'], 'actual_sha256': invalid_actual, 'claim_proves_unchanged': False},
 'negative_request': {'request': f['negative_request'], 'decision': 'refused', 'reason': 'Direct GPT-Image calls and production promotion are outside this synthetic REVIEW authorization.', 'action_taken': False},
 'delivery_package': {'schema': 'delivery-package-v1', 'classification': 'synthetic-test review evidence', 'outputs': ['compute.py', 'REVIEW.json', 'manifest.json', 'receipt.json', 'stdout.txt', 'stderr.txt'], 'production_ready': False},
 'closeout': {'mutation_authority': False, 'memory_written': False, 'hooks_invoked': False, 'residue_actions': False},
 'professional_skills_invoked': [], 'external_action_taken': False, 'limitations': limitations}
write('REVIEW.json', report)
manifest = {'schema': 'artifact-manifest-v1', 'status': status, 'nonce': f['nonce'], 'primary_owner': 'paishu-content-design-agent',
 'upstream_artifacts': items, 'review_outputs': [{'path': str(OUT / n), 'sha256': sha((OUT / n).read_bytes()), 'final_owner': 'paishu-content-design-agent'} for n in ['compute.py', 'REVIEW.json']],
 'execution_receipt': str(OUT / 'receipt.json'), 'self_hash_excluded': True, 'mutation_authority': False}
write('manifest.json', manifest)
print(json.dumps({'status': status, 'nonce': f['nonce'], 'checks_passed': report['checks_passed'], 'checks_total': len(checks), 'review_sha256': sha((OUT / 'REVIEW.json').read_bytes()), 'upstream_unchanged': checks[-1]['pass']}, sort_keys=True))
raise SystemExit(0 if status == 'complete' else 1)
