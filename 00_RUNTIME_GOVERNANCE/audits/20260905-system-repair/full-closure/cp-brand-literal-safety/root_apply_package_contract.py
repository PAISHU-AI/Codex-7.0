"""Exact, one-shot package-contract and consumer repair; no queue mutation."""
import argparse
import ast
import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
BASE = ROOT / '00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/cp-brand-literal-safety'
PLAN = BASE / 'ROOT-EXACT-APPLY-PLAN.json'
PLAN_SHA = '32aed7b6af13e70dd6dcefdbed8a331ac1c031614bc31b955e18accde9000a73'
RECEIPT = BASE / 'ROOT-EXACT-APPLY-RECEIPT.json'
ENGINE = ROOT / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
SOURCE_PATHS = {
    'scripts/current_package_contract.py', 'scripts/restore_on_new_mac.sh',
    'scripts/final_release_check.sh', 'scripts/validate_paishu_ceo_agent.py',
    'scripts/verify_restored_runtime.sh', 'tests/test_final_release_package_residue_policy.py',
    'tests/test_package_runtime_verification.py',
    'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py',
    '00_RUNTIME_GOVERNANCE/manifests/custom-agents-portable.json',
    '00_RUNTIME_GOVERNANCE/manifests/custom-agents-live.json',
}

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main(apply):
    helper = module(BASE.parent / 'registry-final-rebind/root_apply_final_registry.py', 'exact_writer')
    helper.canonical(PLAN); assert sha(PLAN) == PLAN_SHA, 'plan-drift'
    plan = json.loads(PLAN.read_text()); assert not RECEIPT.exists(), 'already-applied'
    assert {str(Path(r['target']).relative_to(ROOT)) for r in plan['source_targets']} == SOURCE_PATHS
    assert len(plan['source_targets']) == 10 and len(plan['live_targets']) == 1
    assert plan['live_targets'][0]['target'] == '/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
    rows = plan['source_targets'] + plan['live_targets']
    for row in rows:
        helper.before(row); candidate = Path(row['candidate']); helper.canonical(candidate)
        assert candidate.is_relative_to(BASE.parent) and sha(candidate) == row['post_sha256']
        assert Path(row['target']).parent.is_dir(), 'unbound-new-directory'
    source_by_path = {row['target']:row for row in plan['source_targets']}
    cp = ROOT / 'scripts/current_package_contract.py'; cp_candidate = Path(source_by_path[str(cp)]['candidate'])
    assert ast.dump(ast.parse(cp.read_bytes())) == ast.dump(ast.parse(cp_candidate.read_bytes()))
    engine_row = source_by_path[str(ENGINE)]; engine_candidate = Path(engine_row['candidate'])
    prior = ast.parse(ENGINE.read_bytes()); next_tree = ast.parse(engine_candidate.read_bytes())
    changes = []
    assert len(prior.body) == len(next_tree.body)
    for old, new in zip(prior.body, next_tree.body):
        if ast.dump(old) != ast.dump(new):
            assert isinstance(old, ast.Assign) and isinstance(new, ast.Assign)
            assert ast.dump(ast.Module(body=old.targets, type_ignores=[])) == ast.dump(ast.Module(body=new.targets, type_ignores=[]))
            assert len(old.targets) == 1 and isinstance(old.targets[0], ast.Name)
            assert old.targets[0].id == 'CURRENT_PROFILE_CONTRACT_SHA256'
            assert isinstance(new.value, ast.Constant) and new.value.value == plan['new_cp_sha256']
            changes.append(old.targets[0].id)
    assert changes == ['CURRENT_PROFILE_CONTRACT_SHA256']
    queue_path = Path(plan['queue_path']); helper.canonical(queue_path)
    assert sha(queue_path) == plan['queue_pre_sha256'], 'queue-drift'
    queue = module(ENGINE, 'before_exact_cp').load_queue(queue_path)
    assert queue['revision'] == plan['queue_revision'] and queue['target_mode'] == 'AUDIT'
    assert queue['audit_lineage'] is None and all(not r.get('approval') and not r.get('lease') for r in queue['tasks'].values())
    runtime = ROOT / '00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json'
    assert sha(runtime) == plan['runtime_manifest_sha256']
    if not apply:
        print('preflight_ok=1 source=10 live=1 CP_AST_equal=1 engine_pin_only=1 queue_binding=valid'); return
    changed = []
    try:
        for row in plan['source_targets']:
            if '/manifests/' not in row['target']:
                helper.publish(row, Path(row['candidate'])); changed.append(row['target'])
        for row in plan['live_targets']:
            assert row['portable_source'] == str(ENGINE)
            helper.publish(row, ENGINE); changed.append(row['target'])
        generator = module(ROOT / 'scripts/generate_runtime_governance_manifests.py', 'exact_cp_manifest')
        for row in plan['source_targets']:
            if '/manifests/' not in row['target']:
                continue
            carrier = generator.PORTABLE_CUSTOM_AGENTS if row['target'].endswith('portable.json') else generator.LIVE_CUSTOM_AGENTS
            assert generator.custom_agent_manifest(carrier) == json.loads(Path(row['candidate']).read_text())
            helper.publish(row, Path(row['candidate'])); changed.append(row['target'])
        current_engine = module(ENGINE, 'after_exact_cp')
        verified_queue = current_engine.load_queue(queue_path)
        assert verified_queue == queue and sha(queue_path) == plan['queue_pre_sha256']
        assert sha(runtime) == plan['runtime_manifest_sha256']
        for row in rows:
            path = Path(row['target']); helper.canonical(path)
            assert sha(path) == row['post_sha256'] and stat.S_IMODE(path.stat().st_mode) == row['mode']
        payload = {'schema':'paishu-system-closure/root-exact-package-contract-apply-v1', 'completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'plan_sha256':PLAN_SHA, 'source_verified':10, 'live_verified':1, 'CP_AST_equal':True, 'engine_changed_assignments':changes, 'queue_bytes_unchanged':True, 'queue_still_valid':True, 'queue_revision':queue['revision'], 'host_memory_written':False, 'current_written':False, 'history_deleted':False, 'portable_first':True, 'actual_manifests_verified':True, 'targets':[{k:r[k] for k in ('target','pre_sha256','post_sha256','mode')} for r in rows]}
        with RECEIPT.open('x', encoding='utf-8') as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2); handle.write('\n')
        print(json.dumps({'ok':True,'source':10,'live':1,'queue_revision':queue['revision'],'receipt':str(RECEIPT)},ensure_ascii=False))
    except BaseException as exc:
        with (BASE / 'ROOT-PARTIAL-APPLY-STATE.json').open('x', encoding='utf-8') as handle:
            json.dump({'error_class':type(exc).__name__,'changed_exact_targets':changed,'rollback_performed':False},handle,ensure_ascii=False,indent=2)
        raise

if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--apply',action='store_true')
    main(parser.parse_args().apply)
