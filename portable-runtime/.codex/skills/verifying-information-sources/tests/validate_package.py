#!/usr/bin/env python3
"""Check package structure and synthetic fixtures, not real-world truth or agent behavior."""
from __future__ import annotations

import copy
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

try:
    import yaml
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError as exc:
    print(f'Missing validation dependency: {exc}. Required: PyYAML and jsonschema.', file=sys.stderr)
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parents[1]
RESULTS: list[dict[str, Any]] = []


def require(value: bool, message: str) -> None:
    if not value:
        raise AssertionError(message)


def check(name: str, fn: Callable[[], None]) -> None:
    try:
        fn()
    except Exception as exc:
        RESULTS.append({'name': name, 'status': 'failed', 'detail': str(exc)})
        print(f'FAIL {name}: {exc}')
    else:
        RESULTS.append({'name': name, 'status': 'passed'})
        print(f'PASS {name}')


def semantic_errors(report: dict[str, Any]) -> list[str]:
    """Basic ledger consistency only; this does not assess textual entailment."""
    errors: list[str] = []
    maps: dict[str, dict[str, Any]] = {}
    for key in ('claims', 'sources', 'evidence'):
        rows = report[key]
        maps[key] = {item['id']: item for item in rows}
        if len(maps[key]) != len(rows):
            errors.append(f'{key}: duplicate IDs')
    claims, sources, evidence = maps['claims'], maps['sources'], maps['evidence']
    for cid, claim in claims.items():
        for eid in claim['evidence_ids']:
            if eid not in evidence or evidence[eid]['claim_id'] != cid:
                errors.append(f'{cid}: invalid evidence reference {eid}')
        for child in claim['subclaim_ids']:
            if child not in claims:
                errors.append(f'{cid}: missing child {child}')
    for eid, item in evidence.items():
        cid, sid = item['claim_id'], item['source_id']
        if cid not in claims or eid not in claims[cid]['evidence_ids']:
            errors.append(f'{eid}: invalid reciprocal claim reference')
        if sid not in sources:
            errors.append(f'{eid}: missing source {sid}')
            continue
        status = sources[sid]['content_status']
        if status == 'unavailable':
            errors.append(f'{eid}: cites unread unavailable content')
        if status == 'snippet_only' and item['source_role'] != 'lead':
            errors.append(f'{eid}: search snippet is not a primary reading')
    for sid, source in sources.items():
        for upstream in source['upstream_source_ids']:
            if upstream not in sources:
                errors.append(f'{sid}: missing upstream source {upstream}')
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(cid: str) -> None:
        if cid in visiting:
            errors.append(f'{cid}: cyclic subclaim relation')
            return
        if cid in visited or cid not in claims:
            return
        visiting.add(cid)
        for child in claims[cid]['subclaim_ids']:
            visit(child)
        visiting.remove(cid)
        visited.add(cid)

    for cid in claims:
        visit(cid)
    return errors


required = [
    'SKILL.md', 'README.md', 'references/evidence-rules.md',
    'references/output-contract.md', 'references/methodology-sources.md',
    'assets/report.schema.json', 'assets/example-report.json',
    'assets/example-input.txt', 'tests/acceptance-cases.md', 'tests/validate_package.py'
]
check('required_files', lambda: require(all((ROOT / x).is_file() for x in required), 'Missing package file'))
if RESULTS[-1]['status'] != 'passed':
    raise SystemExit(1)

skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
match = re.match(r'\A---\n(.*?)\n---\n', skill, flags=re.S)


def frontmatter() -> None:
    require(match is not None, 'Missing YAML frontmatter')
    data = yaml.safe_load(match.group(1))
    name = data.get('name', '')
    require(isinstance(name, str) and 1 <= len(name) <= 64, 'Invalid name length')
    require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) is not None, 'Invalid name syntax')
    require(name == ROOT.name, 'Directory name differs from metadata name')
    description = data.get('description', '')
    require(isinstance(description, str) and 1 <= len(description) <= 1024, 'Invalid description')
    require(len(skill.splitlines()) < 500, 'Main file exceeds package length target')


check('frontmatter_and_main_length', frontmatter)
refs = re.findall(r'`((?:references|assets|tests)/[A-Za-z0-9._/-]+)`', skill)
check('main_resource_references', lambda: require(bool(refs) and all((ROOT / p).is_file() for p in refs), 'Broken resource reference'))
case_text = (ROOT / 'tests/acceptance-cases.md').read_text(encoding='utf-8')
case_ids = re.findall(r'^## (T\d{2})：', case_text, flags=re.M)
check('24_distinct_behavior_cases_present', lambda: require(case_ids == [f'T{i:02d}' for i in range(1, 25)], 'Unexpected case IDs'))
check('utf8_no_replacement_characters', lambda: require(all('\ufffd' not in (ROOT / p).read_text(encoding='utf-8') for p in required), 'Replacement character found'))

schema = json.loads((ROOT / 'assets/report.schema.json').read_text(encoding='utf-8'))
example = json.loads((ROOT / 'assets/example-report.json').read_text(encoding='utf-8'))
check('schema_self_valid', lambda: Draft202012Validator.check_schema(schema))
validator = Draft202012Validator(schema, format_checker=FormatChecker())
check('synthetic_example_schema_valid', lambda: validator.validate(example))
check('synthetic_example_id_consistency', lambda: require(not semantic_errors(example), str(semantic_errors(example))))
check('example_explicitly_synthetic', lambda: require(example['is_synthetic'] is True and not example['search_log'], 'Example misrepresents provenance'))
check('example_arithmetic', lambda: require(abs(((0.02 - 0.01) / 0.01) * 100 - 100) < 1e-10, 'Incorrect growth calculation'))


def reject_schema(name: str, edit: Callable[[dict[str, Any]], None]) -> None:
    report = copy.deepcopy(example)
    edit(report)
    check(name, lambda: require(bool(list(validator.iter_errors(report))), 'Invalid fixture unexpectedly accepted'))


def reject_semantics(name: str, edit: Callable[[dict[str, Any]], None]) -> None:
    report = copy.deepcopy(example)
    edit(report)
    check(name, lambda: require(bool(semantic_errors(report)), 'Broken ledger unexpectedly accepted'))


reject_schema('reject_insufficient_usable', lambda x: x['claims'][1].update(use_policy='usable'))
reject_schema('reject_decisive_without_evidence', lambda x: x['claims'][0].update(evidence_ids=[]))
reject_schema('reject_low_confidence_usable', lambda x: x['claims'][0].update(verdict='supported', confidence='low', use_policy='usable'))


def high_risk_usable(x: dict[str, Any]) -> None:
    x['risk'] = 'high'
    x['claims'][0].update(verdict='supported', confidence='high', use_policy='usable')


reject_schema('reject_high_risk_usable', high_risk_usable)
reject_schema('reject_partial_without_subclaims', lambda x: x['claims'][0].update(verdict='partial', use_policy='qualified'))
reject_schema('reject_malformed_date', lambda x: x.update(checked_at='2026-13-99'))
reject_semantics('reject_dangling_source', lambda x: x['evidence'][0].update(source_id='S999'))
reject_semantics('reject_mismatched_claim_evidence', lambda x: x['evidence'][0].update(claim_id='C2'))
reject_semantics('reject_unavailable_source_as_read', lambda x: x['sources'][0].update(content_status='unavailable'))
reject_semantics('reject_snippet_as_primary', lambda x: x['sources'][0].update(content_status='snippet_only'))
reject_semantics('reject_cyclic_subclaims', lambda x: x['claims'][0].update(subclaim_ids=['C1']))

# This run describes structural checks only. No agent behavior was executed.
failures = sum(row['status'] == 'failed' for row in RESULTS)
result = {
    'validation_kind': 'static_package_and_synthetic_fixture_checks',
    'run_at_utc': datetime.now(timezone.utc).isoformat(),
    'passed': len(RESULTS) - failures, 'failed': failures, 'checks': RESULTS,
    'behavioral_evaluation': {'status': 'not_run', 'defined_cases': 24,
                             'baseline_runs': 0, 'skill_runs': 0,
                             'note': 'No cross-model, accuracy, or prompt-injection success claims are supported.'}
}
(ROOT / 'tests/validation-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Static checks: {result["passed"]} passed, {failures} failed. Behavioral cases: not run.')
raise SystemExit(1 if failures else 0)
