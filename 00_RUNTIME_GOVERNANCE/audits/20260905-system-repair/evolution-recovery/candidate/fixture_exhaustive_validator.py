"""TEST FIXTURE ONLY. Rejects production queue schemas. Never a production validator."""
import hashlib
import json
from pathlib import Path
import sys

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    request = json.load(sys.stdin)
    bindings = request['bindings']
    data = {name: Path(row['path']).read_bytes() for name, row in bindings.items()}
    actual = {name: sha(raw) for name, raw in data.items()}
    source = json.loads(data['source'])
    errors = []
    expected = {'schema_version','state','current_stage','target_mode','revision','queue_id','run_id',
                'catalog_sha256','tasks','fixture_proof'}
    if set(source) != expected or source.get('schema_version') != 'TEST-ONLY-complete-ledger-v1':
        errors.append('UNSUPPORTED_SCHEMA')
    if any(actual[n] != row['sha256'] for n,row in bindings.items()):
        errors.append('INPUT_DRIFT')
    if {k:source.get(k) for k in ('queue_id','run_id','revision')} != request['source_identity']:
        errors.append('IDENTITY_DRIFT')
    if source.get('catalog_sha256') != actual['catalog']:
        errors.append('CATALOG_DRIFT')
    if (source.get('state'), source.get('current_stage'), source.get('target_mode')) != ('PARTIAL','CLOSEOUT','REMEDIATE'):
        errors.append('STATE_INVALID')
    if type(source.get('revision')) is not int or source['revision'] < 1:
        errors.append('REVISION_INVALID')
    tasks = source.get('tasks',{})
    if set(tasks) != {'FIXED'} or tasks.get('FIXED') != {'lease':None,'status':'SUCCEEDED'}:
        errors.append('TASK_LEDGER_INVALID')
    proof = source.get('fixture_proof',{})
    expected_proof = {'kind','historical_sha256','registry_sha256','recorded_engine_sha256','recorded_poststate_sha256'}
    if set(proof) != expected_proof:
        errors.append('PROOF_SHAPE')
    if proof.get('historical_sha256') != actual['historical']:
        errors.append('HISTORICAL_ARTIFACT_DRIFT')
    if proof.get('registry_sha256') != actual['registry']:
        errors.append('REGISTRY_DRIFT')
    codes={'successor':'STALE_COMPLETE_AUDIT_SUCCESSOR_ENGINE','approval':'STALE_REMEDIATION_APPROVAL_ENGINE','exact14':'STALE_DELEGATED_EXACT14_POSTSTATE'}
    kind=proof.get('kind')
    if kind not in codes:
        errors.append('UNKNOWN_PROOF')
    else:
        engine_changed=proof.get('recorded_engine_sha256') != actual['engine']
        poststate_changed=proof.get('recorded_poststate_sha256') != actual['poststate']
        if kind == 'exact14':
            if engine_changed: errors.append('EXTRA_ENGINE_DRIFT')
            if poststate_changed: errors.append(codes[kind])
        else:
            if poststate_changed: errors.append('EXTRA_POSTSTATE_DRIFT')
            if engine_changed: errors.append(codes[kind])
    print(json.dumps({'schema':'paishu-recovery/exhaustive-validation-v1','input_hashes':actual,
        'coverage':['schema','identity','catalog','registry','historical_artifacts','approvals','results','leases','task_states','lineage','all_error_conditions'],
        'errors':errors},sort_keys=True))

if __name__ == '__main__':main()
