#!/usr/bin/env python3
"""Read-only, declaration-based preflight for visual-corrector (Python 3.9+).

This program does NOT view images, establish authorization, call an editor,
reserve a budget, or persist state. A passing result still needs host checks.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, Optional, Set

MAX_INPUT_BYTES = 262144
MODES = {'diagnose', 'prompt', 'execute', 'review', 'text_preflight'}
ISSUE_FIELDS = {'id', 'nature', 'in_scope', 'resolved', 'user_selected',
                'location', 'evidence', 'desired_state', 'change_scope', 'acceptance'}
DETAIL_FIELDS = ('location', 'evidence', 'desired_state', 'change_scope', 'acceptance')


def _object(value: Any, name: str, allowed: Set[str], required: Set[str]) -> Dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f'{name} must be a JSON object')
    if any(not isinstance(key, str) for key in value):
        raise ValueError(f'{name} keys must be strings')
    unknown, missing = set(value) - allowed, required - set(value)
    if unknown:
        raise ValueError(f'{name} has unknown fields: {", ".join(sorted(unknown))}')
    if missing:
        raise ValueError(f'{name} is missing fields: {", ".join(sorted(missing))}')
    return value


def _boolean(obj: Dict[str, Any], key: str, name: str, default: bool = False) -> bool:
    value = obj.get(key, default)
    if type(value) is not bool:
        raise ValueError(f'{name}.{key} must be a boolean')
    return value


def _integer(value: Any, name: str) -> int:
    # bool is a subclass of int in Python; it must not become a call budget.
    if type(value) is not int or value < 0:
        raise ValueError(f'{name} must be a non-negative integer')
    return value


def _text(value: Any, name: str, allow_empty: bool = False) -> str:
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise ValueError(f'{name} must be a {"possibly empty " if allow_empty else "non-empty "}string')
    return value


def _choice(value: Any, name: str, choices: Set[str]) -> str:
    value = _text(value, name)
    if value not in choices:
        raise ValueError(f'{name} must be one of: {", ".join(sorted(choices))}')
    return value


def evaluate(state: Any) -> Dict[str, Any]:
    """Validate one target's proposed submission without modifying input state."""
    state = _object(state, 'state',
                    {'mode', 'forbid_edit', 'cancelled', 'target', 'authorization',
                     'tool', 'scope', 'action', 'budget', 'issues'}, {'mode'})
    mode = _choice(state['mode'], 'mode', MODES)
    forbid = _boolean(state, 'forbid_edit', 'state')
    cancelled = _boolean(state, 'cancelled', 'state')
    result: Dict[str, Any] = {
        'decision': 'no_edit', 'reasons': [],
        'eligible_issue_ids': [], 'excluded_issue_ids': [],
        'submission_limit': None, 'remaining_submissions': None,
        'visual_quality_verified': False,
        'verification_scope': 'declarative_preflight_only'
    }
    if cancelled:
        result.update(decision='stopped', reasons=['USER_CANCELLED'])
        return result
    if forbid or mode != 'execute':
        result['reasons'] = ['EXPLICIT_NO_EDIT' if forbid else 'READ_ONLY_MODE']
        return result

    needed = {'target', 'authorization', 'tool', 'scope', 'action', 'budget', 'issues'}
    missing = needed - set(state)
    if missing:
        raise ValueError('execute state is missing: ' + ', '.join(sorted(missing)))
    target = _object(state['target'], 'target', {'id', 'viewed', 'tool_input_ready'},
                     {'id', 'viewed', 'tool_input_ready'})
    _text(target['id'], 'target.id')
    viewed = _boolean(target, 'viewed', 'target')
    passable = _boolean(target, 'tool_input_ready', 'target')
    auth = _object(state['authorization'], 'authorization', {'edit', 'continuous'}, {'edit'})
    edit_allowed = _boolean(auth, 'edit', 'authorization')
    continuous = _boolean(auth, 'continuous', 'authorization')
    tool = _object(state['tool'], 'tool', {'available', 'authorized', 'supports_scope'},
                   {'available', 'authorized', 'supports_scope'})
    available = _boolean(tool, 'available', 'tool')
    tool_allowed = _boolean(tool, 'authorized', 'tool')
    scope_supported = _boolean(tool, 'supports_scope', 'tool')
    scope = _object(state['scope'], 'scope',
                    {'protected_conflict', 'preserve_original', 'original_write_authorized'},
                    {'protected_conflict', 'preserve_original'})
    conflict = _boolean(scope, 'protected_conflict', 'scope')
    preserve = _boolean(scope, 'preserve_original', 'scope')
    original_write_allowed = _boolean(scope, 'original_write_authorized', 'scope')
    action = _object(state['action'], 'action', {'status'}, {'status'})
    status = _choice(action['status'], 'action.status', {'new', 'failed', 'pending', 'unknown', 'completed'})
    budget = _object(state['budget'], 'budget', {'used', 'limit'}, {'used'})
    used = _integer(budget['used'], 'budget.used')
    limit = _integer(budget.get('limit', 2 if continuous else 1), 'budget.limit')
    result.update(submission_limit=limit, remaining_submissions=max(0, limit - used))

    issues = state['issues']
    if not isinstance(issues, list):
        raise ValueError('issues must be an array')
    seen: Set[str] = set()
    reasons = []
    for index, item in enumerate(issues):
        name = f'issues[{index}]'
        item = _object(item, name, ISSUE_FIELDS, {'id', 'nature'})
        identifier = _text(item['id'], name + '.id')
        if identifier in seen:
            raise ValueError(f'duplicate issue id: {identifier}')
        seen.add(identifier)
        nature = _choice(item['nature'], name + '.nature', {'confirmed', 'suspected', 'optional'})
        resolved = _boolean(item, 'resolved', name)
        selected = _boolean(item, 'user_selected', name)
        in_scope = _boolean(item, 'in_scope', name)
        for field in DETAIL_FIELDS:
            if field in item:
                _text(item[field], name + '.' + field, allow_empty=True)
        eligible = not resolved and (nature == 'confirmed' or (nature == 'optional' and selected))
        if not eligible:
            result['excluded_issue_ids'].append(identifier)
            continue
        result['eligible_issue_ids'].append(identifier)
        if not in_scope:
            reasons.append('ISSUE_OUTSIDE_SCOPE:' + identifier)
        for field in DETAIL_FIELDS:
            if not item.get(field, '').strip():
                reasons.append('INCOMPLETE_ISSUE:' + identifier + ':' + field)

    # A completed action is not retried. A new user request needs its own action record.
    if status == 'completed':
        result.update(decision='noop', reasons=['ACTION_ALREADY_COMPLETED'])
        return result
    checks = [
        (not viewed, 'TARGET_NOT_VIEWED'),
        (not passable, 'TARGET_NOT_PASSABLE'),
        (not edit_allowed, 'EDIT_NOT_AUTHORIZED'),
        (not available, 'NO_EDIT_TOOL'),
        (not tool_allowed, 'TOOL_NOT_AUTHORIZED'),
        (not scope_supported, 'SCOPE_NOT_SUPPORTED'),
        (conflict, 'PROTECTED_SCOPE_CONFLICT'),
        (not preserve and not original_write_allowed, 'ORIGINAL_WRITE_NOT_AUTHORIZED'),
        (status in {'pending', 'unknown'}, 'ACTION_PENDING_OR_UNKNOWN'),
        (status == 'failed' and used == 0, 'INCONSISTENT_ACTION_BUDGET'),
        (used >= limit, 'SUBMISSION_BUDGET_EXHAUSTED'),
    ]
    reasons.extend(code for failed, code in checks if failed)
    if reasons:
        result.update(decision='blocked', reasons=reasons)
    elif not result['eligible_issue_ids']:
        result.update(decision='noop', reasons=['NO_ELIGIBLE_CHANGE'])
    else:
        result.update(decision='ready_for_host_check')
    return result


def _unique_object(pairs: Any) -> Dict[str, Any]:
    obj: Dict[str, Any] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError('duplicate JSON key: ' + key)
        obj[key] = value
    return obj


def _reject_constant(value: str) -> None:
    raise ValueError('non-standard JSON constant: ' + value)


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(
        description='Read-only visual-corrector plan preflight; never edits or verifies an image.')
    parser.add_argument('--state', default='-', metavar='FILE',
                        help='JSON input file, or - for stdin (default). Maximum 256 KiB.')
    args = parser.parse_args(argv)
    try:
        if args.state == '-':
            raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
        else:
            with open(args.state, 'rb') as stream:
                raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('JSON input exceeds 256 KiB')
        state = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=_unique_object,
                           parse_constant=_reject_constant)
        result = evaluate(state)
    except (OSError, UnicodeError, ValueError, RecursionError) as error:
        result = {'decision': 'invalid_input', 'error': str(error),
                  'visual_quality_verified': False,
                  'verification_scope': 'declarative_preflight_only'}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 3 if result['decision'] in {'blocked', 'stopped'} else 0


if __name__ == '__main__':
    raise SystemExit(main())
