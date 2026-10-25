import json
import hashlib
from pathlib import Path

BASE = Path(__file__).parent.parent
NEW = BASE / 'primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p/supported-remainder-20261006'
HANDOFF = NEW / 'fde-handoff-cto/CTO-FDE-BOUNDED-REVIEW-HANDOFF.json'
SUPPORTED = {'$id', '$schema', 'title', 'default', 'type', 'required', 'properties', 'additionalProperties', 'const', 'enum', 'items', 'minItems', 'uniqueItems', 'minLength', 'minimum', 'maximum', 'allOf', 'if', 'then'}


def schema_coverage(schema):
    assert set(schema) <= SUPPORTED, set(schema) - SUPPORTED
    for child in schema.get('properties', {}).values():
        schema_coverage(child)
    if isinstance(schema.get('items'), dict):
        schema_coverage(schema['items'])
    for child in schema.get('allOf', []):
        schema_coverage(child)
    for key in ['if', 'then']:
        if key in schema:
            schema_coverage(schema[key])


def check(value, schema, at='$'):
    errors = []
    types = {'object': dict, 'array': list, 'string': str, 'integer': int, 'number': (int, float), 'boolean': bool, 'null': type(None)}
    expected = schema.get('type')
    if expected and (not isinstance(value, types[expected]) or (expected in ('integer', 'number') and isinstance(value, bool))):
        return [at + ': type']
    if 'const' in schema and not (value == schema['const'] and type(value) == type(schema['const'])):
        errors.append(at + ': const')
    if 'enum' in schema and not any(value == candidate and type(value) == type(candidate) for candidate in schema['enum']):
        errors.append(at + ': enum')
    if isinstance(value, dict):
        for key in schema.get('required', []):
            if key not in value:
                errors.append(at + '.' + key + ': required')
        props = schema.get('properties', {})
        if schema.get('additionalProperties') is False and set(value) - set(props):
            errors.append(at + ': additionalProperties')
        for key, child in props.items():
            if key in value:
                errors.extend(check(value[key], child, at + '.' + key))
    if isinstance(value, list):
        if len(value) < schema.get('minItems', 0):
            errors.append(at + ': minItems')
        if schema.get('uniqueItems') and len({json.dumps(x, sort_keys=True, ensure_ascii=False) for x in value}) != len(value):
            errors.append(at + ': uniqueItems')
        for index, item in enumerate(value):
            if 'items' in schema:
                errors.extend(check(item, schema['items'], at + '[' + str(index) + ']'))
    if isinstance(value, str) and len(value) < schema.get('minLength', 0):
        errors.append(at + ': minLength')
    if type(value) in (int, float):
        if 'minimum' in schema and value < schema['minimum']:
            errors.append(at + ': minimum')
        if 'maximum' in schema and value > schema['maximum']:
            errors.append(at + ': maximum')
    for child in schema.get('allOf', []):
        errors.extend(check(value, child, at))
    if 'if' in schema and not check(value, schema['if'], at) and 'then' in schema:
        errors.extend(check(value, schema['then'], at))
    return errors


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


handoff = json.loads(HANDOFF.read_text())
rows = []
instances = {}
for contract in handoff['receipt_schema_contracts']:
    schema_path = Path(contract['path'])
    assert digest(schema_path) == contract['sha256']
    schema = json.loads(schema_path.read_text())
    assert schema == contract['schema_definition']
    schema_coverage(schema)
    kind = contract['schema_version'].split('/')[1].removesuffix('-v1')
    receipt_path = NEW / ('fde-returned/FDE-RETURNED-' + kind + '.json')
    instance = json.loads(receipt_path.read_text())
    errors = check(instance, schema)
    assert not errors, (kind, errors)
    assert instance['run_id'] == handoff['run_id'] and instance['engagement_id'] == handoff['engagement_id']
    rows.append({'kind': kind, 'path': str(receipt_path), 'sha256': digest(receipt_path), 'schema_sha256': digest(schema_path), 'errors': errors, 'passed': True})
    instances[kind] = instance
closeout = instances['delivery-closeout']
ledger = instances['delivery-ledger']
candidate = instances['productization-candidate']
assert closeout['status'] == 'partial' and closeout['mode'] == 'REVIEW' and closeout['release_state'] == 'not_released'
assert closeout['changed_artifacts'] == [] and not any(closeout['authorities'].values())
assert ledger['side_effects'] == [] and ledger['mutation_authority'] is False
states = {row['state']: row['status'] for row in ledger['state_history']}
assert states['BASELINE_LOCK'] == states['VERIFY'] == 'failed'
assert all(states[k] == 'skipped' for k in ['IMPLEMENT', 'INTEGRATE', 'OPERATE'])
assert candidate['maturity_stage'] == 'E0' and candidate['independent_context_count'] == 1 and candidate['portability_tests'] == []
assert not candidate['owner_accepted'] and not candidate['promotion_authority'] and not candidate['contains_customer_secrets']
print(json.dumps({'schema': 'paishu/root-bounded-fde-instance-validation-v1', 'executor': 'Root', 'method': 'stdlib checker for every keyword present in these four frozen schemas; not a general Draft202012 implementation', 'handoff_sha256': digest(HANDOFF), 'rows': rows, 'instances_passed': 4, 'partial_failure_and_executor_attribution_preserved': True, 'new_FDE_field_relation_checks_credited': 0, 'full_FDE_workflow_accepted': False, 'global_accepted': False}, ensure_ascii=False, indent=2))
