"""Foreground Root executor for one reviewed terminal205 recovery packet."""
import argparse
import hashlib
import importlib.util
import json
import os
import runpy
import sys
from pathlib import Path

ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
REPORT = ROOT / '00_RUNTIME_GOVERNANCE/audits/sol-remediation-20260930'
SCOPE = REPORT / 'source-repair-plan'
QUEUE = ROOT / '00_RUNTIME_GOVERNANCE/queues/queue-20260930-sol-global-closure-successor.json'
SUCCESSOR = ROOT / '00_RUNTIME_GOVERNANCE/queues/queue-20260930-sol-restore-budget-successor.json'
AUDIT = ROOT / '00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260930-132702'
ENTRY = ROOT / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
CATALOG = ENTRY.parent.parent / 'contracts/executable-task-catalog.json'
PROCESSOR = SCOPE / 'TIMEOUT-TERMINAL-PROCESSOR.py'


def sha(path):
    if path.is_symlink() or path.resolve() != path or not path.is_file():
        raise ValueError('noncanonical input')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('operation', choices=['terminate', 'successor', 'read-terminal'])
    parser.add_argument('--root-approval', required=True, type=Path)
    parser.add_argument('--root-approval-sha256', required=True)
    parser.add_argument('--termination-authorization', type=Path)
    args = parser.parse_args()
    if sha(ENTRY) != '7814fae90afd0076f081c18aca8f8a0e6ea3f410a81379a660d21d6adc18f9c9':
        raise ValueError('Canonical engine drift')
    # Approval SHA comes from the independently reviewing Root, never this
    # caller, the Queue, or a Current profile's self-provided trust value.
    if sha(args.root_approval) != args.root_approval_sha256 or args.root_approval.stat().st_mode & 0o777 != 0o600:
        raise ValueError('Root approval bytes/mode drift')
    approval = json.loads(args.root_approval.read_bytes())
    if (approval.get('decision') != 'approved' or approval.get('approver') != 'root-rule-governor'
        or approval.get('scope') != 'exact205-terminal-budget-successor'
        or approval.get('caller_sha256') != sha(Path(__file__).resolve())
        or approval.get('processor_sha256') != sha(PROCESSOR)
        or approval.get('plan_sha256') != sha(SCOPE / 'TIMEOUT-RECOVERY-PLAN.json')
        or approval.get('successor_path') != str(SUCCESSOR)):
        raise ValueError('independent Root approval binding mismatch')
    plan = json.loads((SCOPE / 'TIMEOUT-RECOVERY-PLAN.json').read_bytes())
    for target, expected in plan['current_existing_package']['new_transaction_current_pre_hashes'].items():
        if sha(Path(target)) != expected:
            raise ValueError('existing Current six-target prestate drift')
    for key, value in {
        'PAISHU_CURRENT_PROFILE_PROJECT': str(ROOT),
        'PAISHU_CURRENT_PROFILE_QUEUE_ID': 'queue-b4338a1fc282c8e06cd840f1',
        'PAISHU_CURRENT_PROFILE_ENVELOPE': '00_RUNTIME_GOVERNANCE/audits/sol-remediation-20260930/current-source-selection/ROOT-V8-ENVELOPE-FINAL-ROOTFIX-APPROVED.json',
        'PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256': '1fe44f1651bb43f515160bb4342907675a65262faffca452cc931808ea38c4ff',
    }.items():
        os.environ[key] = value
    sys.path[:0] = [str(ENTRY.parent), str(ROOT / 'scripts')]
    spec = importlib.util.spec_from_file_location('root_timeout_recovery', ENTRY)
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)
    original_path = SCOPE / 'TIMEOUT-205-ORIGINAL-PROOF.json'
    old_catalog_path = SCOPE / 'TIMEOUT-OLD-CATALOG-PROOF.json'
    if sha(original_path) != 'f14654c344d75c30aff160e21cb9293dfcc80f4c1e8198a9bb8d44a741fb1359' or sha(old_catalog_path) != 'fc769a2166a2aef675688eb067279c4e1bd1698cf241483ef4c45b9bb394f283':
        raise ValueError('historical proof bytes drift')
    original = engine.read_private_json_with_sha(original_path)[0]
    old_catalog = engine.read_private_json_with_sha(old_catalog_path)[0]
    runpy.run_path(str(PROCESSOR))['install_exact_terminal_reader'](engine, original, QUEUE, old_catalog)
    if args.operation == 'terminate':
        if not args.termination_authorization or sha(args.termination_authorization) != approval.get('termination_authorization_sha256'):
            raise ValueError('Root termination authorization mismatch')
        result = engine.supersede(QUEUE, args.termination_authorization, 205,
                                  'f14654c344d75c30aff160e21cb9293dfcc80f4c1e8198a9bb8d44a741fb1359')
    elif args.operation == 'successor':
        if sha(CATALOG) != approval.get('new_catalog_sha256'):
            raise ValueError('reviewed new Canonical catalog absent/drifted')
        result = engine.successor_from_terminated(QUEUE, CATALOG, ROOT, SUCCESSOR,
                    'run-20260930-sol-restore-budget-successor', AUDIT)
        # Import a separate, completely unchanged Canonical engine.  No
        # processor correction is installed in this fresh successor validator.
        stock_spec = importlib.util.spec_from_file_location('root_timeout_fresh_stock', ENTRY)
        stock = importlib.util.module_from_spec(stock_spec)
        sys.modules[stock_spec.name] = stock
        stock_spec.loader.exec_module(stock)
        stock.load_queue(SUCCESSOR)
    else:
        result = engine.load_queue(QUEUE)
    print(json.dumps({'operation': args.operation, 'revision': result['revision'],
                      'state': result['state'], 'processor_sha256': sha(PROCESSOR),
                      'canonical_engine_sha256': sha(ENTRY)}))


if __name__ == '__main__':
    main()
