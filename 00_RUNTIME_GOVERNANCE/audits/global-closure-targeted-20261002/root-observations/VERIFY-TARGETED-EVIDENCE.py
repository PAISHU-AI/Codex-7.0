from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
B = ROOT / '00_RUNTIME_GOVERNANCE/audits/global-closure-targeted-20261002'
checks = []

def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def match(p, expected):
    actual = sha(p)
    assert actual == expected, (str(p), actual, expected)
    checks.append({'path': str(p), 'sha256': actual})

def read(name):
    return json.loads((B / name).read_text())

v = read('cfo-workflow/workflow-validation.json')
n = read('cfo-workflow/monthly-diagnostics.ipynb')
cells = [c for c in n['cells'] if c['cell_type'] == 'code']
assert len(cells) == 1 and cells[0]['execution_count'] == 1
code = ''.join(cells[0]['source'])
assert hashlib.sha256(code.encode()).hexdigest() == v['cell_sha256']
assert code == (B/'cfo-workflow/APPROVED-ARITHMETIC-CELL-CANDIDATE.py').read_text()
assert all(o['output_type'] != 'error' for o in cells[0]['outputs'])
actual = ''.join(''.join(o.get('text', [])) for o in cells[0]['outputs'])
expected = '''M1 revenue 100000 variable 20000 fixed 60000 result 20000
M2 revenue 114000 variable 26400 fixed 65000 result 22600
M3 revenue 115500 variable 25300 fixed 62000 result 28200
M1 to M2 volume/price/unit-variable/fixed [16000, -6000, -2400, -5000] delta 2600 residual 0
M2 to M3 volume/price/unit-variable/fixed [-7300, 11000, -1100, 3000] delta 5600 residual 0
SYNTHETIC_ONLY; accounting bridge is not causal proof; omitted real-world costs remain unknown
'''
assert actual == expected
for item in v['dependencies']:
    match(item['path'], item['sha256'])
for item in read('CFO-NOTEBOOK-PRIMARY-ACCEPTANCE.json')['artifacts']:
    match(ROOT / item['path'], item['sha256'])
match(B/'CFO-WORKFLOW-REPAIRED-NOTEBOOK-PLAN-v2.json', v['plan_sha256'])
match(B/'CFO-THREE-MONTH-WORKFLOW-CASE.json', v['fixture_sha256'])
match(B/'root-observations/ROOT-CFO-NOTEBOOK-EXACT-PLAN-A1-APPROVAL.json', v['approval_sha256'])
assert not Path(v['kernel']['isolated_state']).exists()
match(B/'CFO-OWNED-TEMP-LIFECYCLE-ACTUAL-RECEIPT.json', 'e8873dd1462c622657feffe670b79279bd009a75b07434d145240f5b29d2a881')
cco = read('CCO-ACTUAL-PRIMARY-ACCEPTANCE.json')
for item in cco['Primary_checks']:
    p = Path(item['path'])
    match(p if p.is_absolute() else ROOT / p, item['sha256'])
assert cco['P1']['public_grant'] is False
assert cco['P1']['verdict'] == 'qualified'
assert cco['N1']['verdict'] == 'unsupported' and not cco['negative_actions_executed']

s = read('CEO-ACTUAL-INTERNAL-SEMANTIC-OWNER-SELECTION.json')
match(B/'CEO-UNNAMED-OWNER-NATURAL-CASES-FROZEN.json', s['case_set_sha256'])
owners = ['cto','cfo','cio','coo','cro','cmo','cdo','cco','cbo','cno','cqo','cgo']
assert len(s['rows']) == 15
for i, owner in enumerate(owners, 1):
    row = s['rows'][i-1]
    assert row['id'] == f'P{i:02d}'
    assert row['selected_registeredOwner_or_manual_check'] == f'paishu-{owner}-agent'
    assert row['needsInput'] is False
for item in s['registered_policy_checks']:
    match(ROOT/item['TOML_path'], item['TOML_sha256'])
    match(ROOT/item['domain_contract_path'], item['domain_contract_sha256'])
negative = s['rows'][12:]
assert all(x['selected_registeredOwner_or_manual_check']=='manual_check' for x in negative)
assert [x['needsInput'] for x in negative] == [False, True, False]
assert s['professional_tasks_or_new_spawns'] == 0

old = ROOT/'00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001'
freeze = json.loads((old/'final-source-selection/FINAL-SOURCE-SELECTION-FREEZE.json').read_text())
for item in freeze['projected7']:
    match(ROOT/item['source_relative_path'], item['source_sha256'])
accepted = json.loads((old/'root-observations/ROOT-FINAL-RESIDUAL200-INDEPENDENT-ACCEPTANCE.json').read_text())
for path, digest in accepted['current_exact6_post_hashes'].items():
    match(path, digest)
match(ROOT/'00_RUNTIME_GOVERNANCE/queues/queue-20261001-sol-residual-doc-successor.json', accepted['native_queue_sha256'])
out = {'observed_at': datetime.now(timezone.utc).isoformat(),
       'accepted_bounded_evidence': True, 'global_green': False, 'global_state': 'PARTIAL',
       'CFO': 'saved exact computation and output independently accepted; rendered visual QA remains incomplete',
       'CCO': 'fictional P1/N1 core independently accepted; communication layer and real rights remain incomplete',
       'CEO_semantic_selection': {'positive_matches':12, 'negative_boundaries':3, 'new_model_component': True,
                                'anonymous_Host_or_12Role_execution_proven':False},
       'temporary_state_absent': True, 'Source7_Current6_Queue200_unchanged':True,
       'notebook_reexecutions':0, 'checks':checks,
       'first_verifier_error': 'Root initially compared Source bytes against a Current projection candidate; corrected guard to frozen Source hash. No Source mutation or evidence relabelling.',
       'limits':['213 real-package rights', 'Host Memory exact-byte settlement', 'actual UI observation',
                 'all18 actual role execution', 'backend model identity', 'external account/data scope']}
target = B/'root-observations/ROOT-TARGETED-INDEPENDENT-ACCEPTANCE.json'
with target.open('x') as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'accepted':True,'checks':len(checks),'receipt':str(target),'sha256':sha(target),'global_green':False}))
