"""One-shot exact source/Live transaction reviewed by Root for this foreground repair."""
import argparse
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import tempfile

ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
BASE = ROOT / '00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/registry-final-rebind'
PLAN = BASE / 'FINAL-PLAN.json'
PLAN_SHA = '28a93af20c0d9208571878bc99b617f5f582e2eb5e4a1a0ae98c9f8f0c0990b7'
AGENT = 'portable-runtime/.codex/agents/paishu-ceo-agent/'
SOURCES = {
    'AGENTS.md', AGENT + 'tests/test_progressive_routing.py',
    AGENT + 'evals/FROZEN-SHADOW-TASKSET.jsonl',
    AGENT + 'references/progressive-routing-registry.md',
    AGENT + 'contracts/progressive-routing-registry.json',
    'portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md',
    '00_RUNTIME_GOVERNANCE/manifests/custom-agents-portable.json',
    '00_RUNTIME_GOVERNANCE/manifests/custom-agents-live.json',
}
LIVE = {
    '/Users/hinchamtsang/.codex/' + rel.removeprefix('portable-runtime/.codex/')
    for rel in SOURCES if rel.startswith('portable-runtime/.codex/')
}
PARENTS = {
    ROOT / AGENT / 'references',
    Path('/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/references'),
}
RECEIPT = BASE / 'ROOT-APPLY-LIVE-RECEIPT.json'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(path, missing=False):
    assert path.is_absolute() and path.resolve(strict=False) == path, 'path-alias'
    for parent in [path, *path.parents]:
        assert not parent.is_symlink(), 'symlink'
    if path.exists():
        info = path.lstat()
        assert stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'not-single-regular'
    else:
        assert missing, 'missing-required-file'

def before(row):
    path = Path(row['target'])
    canonical(path, row['pre_sha256'] == 'missing')
    if row['pre_sha256'] == 'missing':
        assert not path.exists(), 'new-target-already-exists'
    else:
        assert digest(path.read_bytes()) == row['pre_sha256'], 'prehash-drift'
        assert stat.S_IMODE(path.stat().st_mode) == row['mode'], 'mode-drift'

def publish(row, source):
    target = Path(row['target'])
    before(row)
    canonical(source)
    data = source.read_bytes()
    assert digest(data) == row['post_sha256'], 'candidate-drift'
    if not target.parent.exists():
        assert target.parent in PARENTS, 'unbound-parent'
        target.parent.mkdir(mode=0o755)
        assert stat.S_IMODE(target.parent.stat().st_mode) == 0o755
    fd, name = tempfile.mkstemp(prefix='.paishu-final-rebind-', dir=target.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, 'wb') as handle:
            os.fchmod(handle.fileno(), row['mode'])
            handle.write(data); handle.flush(); os.fsync(handle.fileno())
        before(row)
        os.replace(temporary, target)
        assert digest(target.read_bytes()) == row['post_sha256'], 'posthash-drift'
    finally:
        if temporary.exists():
            temporary.unlink()

def main(apply):
    canonical(PLAN)
    assert digest(PLAN.read_bytes()) == PLAN_SHA, 'plan-drift'
    plan = json.loads(PLAN.read_text())
    assert {str(Path(r['target']).relative_to(ROOT)) for r in plan['source_targets']} == SOURCES
    assert {r['target'] for r in plan['live_targets']} == LIVE
    assert len(plan['source_targets']) == 8 and len(plan['live_targets']) == 5
    assert not RECEIPT.exists(), 'one-shot-already-applied'
    for parent in PARENTS:
        assert not parent.exists() and not parent.is_symlink(), 'new-parent-drift'
        assert parent.parent.is_dir() and parent.parent.resolve() == parent.parent
    invariants = {
        ROOT / AGENT / 'scripts/task_queue.py': plan['engine_sha256'],
        Path('/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'): plan['engine_sha256'],
        ROOT / '00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json': plan['runtime_manifest_sha256'],
    }
    rows = plan['source_targets'] + plan['live_targets']
    for row in rows:
        before(row)
        candidate = Path(row['candidate']); canonical(candidate)
        assert candidate.is_relative_to(BASE.parent)
        assert digest(candidate.read_bytes()) == row['post_sha256']
    for path, expected in invariants.items():
        canonical(path); assert digest(path.read_bytes()) == expected, 'invariant-drift'
    if not apply:
        print('preflight_ok=1 exact_source=8 exact_live=5 new_parent_directories=2'); return
    changed = []
    try:
        for row in plan['source_targets']:
            if '/manifests/' not in row['target']:
                publish(row, Path(row['candidate'])); changed.append(row['target'])
        for row in plan['live_targets']:
            source = Path(row['portable_source']); canonical(source)
            assert source.is_relative_to(ROOT / 'portable-runtime/.codex')
            publish(row, source); changed.append(row['target'])
        spec = importlib.util.spec_from_file_location('observed_manifest_generator', ROOT / 'scripts/generate_runtime_governance_manifests.py')
        generator = importlib.util.module_from_spec(spec); spec.loader.exec_module(generator)
        for row in plan['source_targets']:
            if '/manifests/' not in row['target']:
                continue
            carrier = generator.PORTABLE_CUSTOM_AGENTS if row['target'].endswith('portable.json') else generator.LIVE_CUSTOM_AGENTS
            actual = generator.custom_agent_manifest(carrier)
            assert actual == json.loads(Path(row['candidate']).read_text()), 'actual-manifest-disagrees'
            publish(row, Path(row['candidate'])); changed.append(row['target'])
        for row in rows:
            path = Path(row['target']); canonical(path)
            assert digest(path.read_bytes()) == row['post_sha256']
            assert stat.S_IMODE(path.stat().st_mode) == row['mode']
        for path, expected in invariants.items():
            assert digest(path.read_bytes()) == expected, 'invariant-after-drift'
        result = {'schema':'paishu-system-closure/root-exact-registry-apply-v1', 'completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'plan_sha256':PLAN_SHA, 'source_targets_verified':8, 'live_targets_verified':5, 'portable_first':True, 'manifest_from_actual_roots':True, 'host_memory_written':False, 'engine_changed':False, 'current_changed':False, 'history_deleted':False, 'new_directories':[str(p) for p in sorted(PARENTS)], 'targets':[{k:r[k] for k in ('target','pre_sha256','post_sha256','mode')} for r in rows]}
        with RECEIPT.open('x', encoding='utf-8') as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2); handle.write('\n')
        print(json.dumps({'ok':True,'receipt':str(RECEIPT),'source':8,'live':5},ensure_ascii=False))
    except BaseException as exc:
        failure = BASE / 'ROOT-PARTIAL-APPLY-STATE.json'
        with failure.open('x', encoding='utf-8') as handle:
            json.dump({'error_class':type(exc).__name__,'changed_exact_targets':changed,'rollback_performed':False},handle,ensure_ascii=False,indent=2)
        raise

if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--apply', action='store_true')
    main(parser.parse_args().apply)
