#!/usr/bin/env python3
"""Real source validation under a caller-declared input root; no fake core.

Only FILES/PROJECT/SERVICE input roots are rebased for the task-owned staged
script. All other files remain the actual canonical source paths. The sole
content substitution is parser_skill pointing at the Primary's final Skill.
No parser tests, providers, database, shell execution or service writes.
"""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import traceback


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', type=Path, required=True)
    ap.add_argument('--final-skill', type=Path, required=True)
    args = ap.parse_args()
    project = args.project.resolve()
    skill = args.final_skill.resolve()
    root = Path(__file__).resolve().parents[1]
    candidate_path = root / 'candidate/scripts/validate_knowledge_os_2.py'
    source_path = project / 'scripts/validate_knowledge_os_2.py'
    source = load('readonly_source_validator_baseline', source_path)
    candidate = load('readonly_staged_validator_candidate', candidate_path)
    source_inputs = dict(source.FILES)
    package = source_inputs['core'].parent
    tracked = [source_path, candidate_path, skill, *source_inputs.values(),
               package / '__init__.py', package / 'evidence_gate.py']
    before = {str(p): sha(p) for p in tracked}
    candidate.PROJECT = project
    candidate.SERVICE = source.SERVICE
    candidate.FILES = dict(source_inputs, parser_skill=skill)
    results = []
    artifacts = {}

    def run(label, fn):
        try:
            fn()
        except Exception as exc:
            results.append({'test': label, 'status': 'failed', 'class': type(exc).__name__,
                            'error': str(exc), 'traceback': traceback.format_exc()})
        else:
            results.append({'test': label, 'status': 'passed'})

    def baseline():
        try:
            source.load_core()
        except ImportError as exc:
            assert str(exc) == 'attempted relative import with no known parent package'
            artifacts['baseline'] = {'status': 'rejected', 'class': type(exc).__name__, 'error': str(exc)}
        else:
            raise AssertionError('baseline relative-import defect unexpectedly absent')

    def version_accepts():
        text = skill.read_text()
        assert candidate.parser_skill_version_matches(text)
        assert not candidate.parser_skill_version_matches(source_inputs['parser_skill'].read_text())

    def version_rejects():
        template = '---\nname: structured-text-pipeline\nmetadata:\n  version: %s\n---\nbody\n'
        for value in ['v2.0', 'v3.01', 'v3.0-extra', 'v3.1', 'v4.0', '"v3.0"']:
            assert not candidate.parser_skill_version_matches(template % value), value
        assert not candidate.parser_skill_version_matches('version: v3.0\n')
        assert not candidate.parser_skill_version_matches((template % 'v2.0') + '\nversion: v3.0\n')
        assert not candidate.parser_skill_version_matches('---\nmetadata:\n  version: v3.0\n  version: v3.0\n---\n')
        assert not candidate.parser_skill_version_matches('---\nmetadata:\n  version: v3.0\nmetadata:\n  version: v3.0\n---\n')

    def genuine_package():
        installed_before = sys.modules.get('paishu_kb')
        core = candidate.load_core()
        assert Path(core.__file__).resolve() == source_inputs['core'].resolve()
        namespace = '_paishu_knowledge_os_source_contract'
        assert core.__name__ == namespace + '.knowledge_os'
        evidence = sys.modules[namespace + '.evidence_gate']
        assert Path(evidence.__file__).resolve() == package / 'evidence_gate.py'
        assert core.assess_entity_evidence is evidence.assess_entity_evidence
        assert sys.modules.get('paishu_kb') is installed_before
        cases = [('FAQ-0042', 'exact'), ('退款政策和售后 SOP 有什么关联？', 'relationship'),
                 ('客户退款应该怎么处理', 'hybrid')]
        artifacts['real_routes'] = []
        for text, expected in cases:
            route = core.route_query(text)
            assert route.resolved_mode == expected
            artifacts['real_routes'].append(route.to_dict())
        fallback = core.route_without_semantic(core.route_query(cases[-1][0]), 'embedding_unavailable')
        assert 'semantic' not in fallback.channels and 'lexical' in fallback.channels
        actual = evidence.assess_entity_evidence('AB123', [], [], ['AB123'])
        assert actual['status'] == 'missing' and actual['claim_support'] == 'not_assessed'

    def complete_native_main():
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = candidate.main()
        actual = json.loads(stdout.getvalue())
        artifacts['candidate_main'] = {'exit_code': exit_code, 'output': actual}
        assert exit_code == 0 and actual['ok'] is True, actual['errors']
        assert actual['state'] == 'A1_source_ready'
        assert actual['runtime_validation'] == 'not_checked_by_source_validator'
        assert actual['runtime_active'] is None
        assert len(actual['checked_files']) == len(source_inputs)
        assert candidate.FILES['core'] == source_inputs['core']
        assert all(candidate.FILES[k] == path for k, path in source_inputs.items() if k != 'parser_skill')

    for label, fn in [('baseline_actual_relative_import_failure', baseline),
                      ('final_v3_exact_pin_accepts_current_v2_rejects', version_accepts),
                      ('wrong_or_forged_version_rejected', version_rejects),
                      ('genuine_core_package_relative_dependency_and_queries', genuine_package),
                      ('full_native_source_main_actual_output', complete_native_main)]:
        run(label, fn)
    after = {str(p): sha(p) for p in tracked}
    unchanged = before == after
    outcome = {'schema_version': 'structured-validator/isolated-source-review-v1',
               'status': 'passed' if unchanged and all(r['status'] == 'passed' for r in results) else 'failed',
               'results': results, 'artifacts': artifacts, 'before': before, 'after': after,
               'source_and_service_inputs_unchanged': unchanged, 'source_writes': 0,
               'input_root_rebase': {'project': str(project), 'core': str(candidate.FILES['core']),
                                    'only_content_substitution': {'parser_skill': str(skill)}},
               'parser_behavior_suite_repeated': False, 'provider_database_calls': 0}
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    return 0 if outcome['status'] == 'passed' else 2


if __name__ == '__main__':
    raise SystemExit(main())
