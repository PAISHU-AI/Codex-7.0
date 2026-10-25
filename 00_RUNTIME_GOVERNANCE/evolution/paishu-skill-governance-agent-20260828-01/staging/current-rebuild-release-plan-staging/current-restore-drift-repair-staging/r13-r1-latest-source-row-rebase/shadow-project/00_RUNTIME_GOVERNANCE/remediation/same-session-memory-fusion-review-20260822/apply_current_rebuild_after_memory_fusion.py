#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, os, subprocess, sys, tomllib
from pathlib import Path

PROJECT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
BUILDER = PROJECT / 'scripts/build_current_package.py'
CONFIG = Path('/Users/hinchamtsang/.codex/config.toml')
EXPECTED = {
    BUILDER: 'a1d078392663db06d104e93b5294404b358c5ef724c3fbb259ea034611c3c7fa',
    CONFIG: '4bad9455c029c77e830a6eb0dd1fae42a96ef8bdeb444d10bd99a081cd5d10da',
    PROJECT / 'portable-runtime/.codex/memories/MEMORY.md': '728b82d3ccc014942ea68c4836d09edb3f5da4092a60b1b5268c3d33e0593cbd',
    PROJECT / 'docs/memory/evidence/index.jsonl': '0c7c2504ad2fa2237381cede2695504dcedcac13e94293fde55e9f06b9b70b29',
    PROJECT / 'docs/memory/invalidations.jsonl': '0cfdb9ab4c5721d75f74cc30c6b5f7e2c4e0be2c7ea124ca141a558c8f717523',
}
TARGET_PREHASHES = {
    '输出/资产包工作区/Current/PAISHU-Codex-Current.zip': 'b3ca240e88f2cf4f33fae1df6da17b9bd0f90e76daa5ceb90c928e8ac03c0ac0',
    '输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt': '79e5972021c5675495abedf810cc9146318a34958ca9d45f3cc620b4d0168728',
    '输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh': '7d565e8c682e1c2b3f2f33c0c64024dc32f04e29ba1e2f62fa7272e8c33668f6',
    '输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh.SHA256.txt': '413c994ab3580ab47852644ed19fa1a06f18adfc52fe680c1b9e2cf83673e767',
    '输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt': '7feda192de2ca4e2e81792e08c8036983c33d97be7cc5ae1ddeb0f5fca86524e',
    '输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt': '5143153e438b57b3cba30fd22da72c66ef01cd350c8f94f8f461a90d1b5a5870',
}

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

for path, expected in EXPECTED.items():
    if not path.is_file() or path.is_symlink() or sha(path) != expected:
        raise SystemExit(f'source binding drift: {path}')
if tomllib.loads(CONFIG.read_text()).get('memories') != {'generate_memories': False, 'use_memories': True}:
    raise SystemExit('memory settings drift')
for relative, expected in TARGET_PREHASHES.items():
    target = PROJECT / relative
    if not target.is_file() or target.is_symlink() or sha(target) != expected:
        raise SystemExit(f'Current target prehash drift: {relative}')

env = dict(os.environ); env['PYTHONDONTWRITEBYTECODE'] = '1'
for validator in ('scripts/audit_portable_runtime.py', 'scripts/audit_project_memory_evidence.py'):
    run = subprocess.run([sys.executable, '-B', str(PROJECT / validator)], cwd=PROJECT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if run.returncode != 0:
        raise SystemExit(f'preflight failed: {validator}')
run = subprocess.run([sys.executable, '-B', str(BUILDER), '.'], cwd=PROJECT, env=env)
if run.returncode != 0:
    raise SystemExit('Current builder failed')
post = {relative: sha(PROJECT / relative) for relative in sorted(TARGET_PREHASHES)}
zip_rel = '输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
sidecar = (PROJECT / '输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt').read_text()
if post[zip_rel] not in sidecar:
    raise SystemExit('checksum sidecar mismatch')
print(json.dumps({'ok': True, 'operation': 'current-rebuild-after-memory-fusion', 'target_count': 6, 'post_hashes': post}, ensure_ascii=False, sort_keys=True))
