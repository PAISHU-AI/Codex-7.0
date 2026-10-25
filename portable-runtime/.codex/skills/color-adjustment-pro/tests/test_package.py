"""Format, schema, documentation references and delivery completeness."""
import ast
import json
from pathlib import Path
import re
import sys
import pytest
import yaml
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import recipe

def test_main_skill_format():
    p=ROOT/'SKILL.md';assert p.is_file(),'SKILL.md missing'
    text=p.read_text('utf-8');assert text.startswith('---\n')
    front,body=text[4:].split('\n---\n',1);meta=yaml.safe_load(front)
    assert meta['name']==ROOT.name=='color-adjustment-pro'
    assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',meta['name'])
    assert len(meta['name'])<=64 and 1<=len(meta['description'])<=1024
    assert meta['metadata']['version']=='2.0.1'
    assert all(isinstance(k,str) and isinstance(v,str) for k,v in meta['metadata'].items())
    assert len(text.splitlines())<500 and len(body)>1000
    assert 'widgets_values' not in body and 'GLSLShader' not in body

def test_required_resources_exist():
    required=['README.md','CHANGELOG.md','requirements.txt','requirements-test.txt',
      'references/universal-protocol.md','references/tool-routing.md','references/operations.md',
      'references/quality.md','references/examples.md','references/migration.md','references/sources.md',
      'scripts/README.md','scripts/run_acceptance.py','tests/support.py',
      'tests/test_distribution.py','evals/VALIDATION.md','evals/behavior-cases.json']
    assert not [p for p in required if not (ROOT/p).is_file()]
    assert not (ROOT/'assets/workflows').exists()

def test_all_markdown_local_links_exist():
    for p in ROOT.rglob('*.md'):
        for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',p.read_text('utf-8')):
            if '://' in target or target.startswith('#'):continue
            assert (p.parent/target.split('#')[0]).resolve().exists(),f'{p.name}: {target}'

def test_recipe_examples_match_json_schema_and_semantic_validator():
    schema=json.loads((ROOT/'assets/recipe.schema.json').read_text());Draft202012Validator.check_schema(schema)
    validator=Draft202012Validator(schema)
    examples=list((ROOT/'assets/recipes').glob('*.json'));assert len(examples)==9
    for p in examples:
        value=json.loads(p.read_text());validator.validate(value);recipe.validate(value)

def test_all_registry_defaults_are_valid():
    for op in recipe.registry():
        recipe.validate({'schema_version':'2.0','name':'default test','scope':'global','steps':[{'operation':op,'parameters':{}}]})

def test_python_syntax():
    for p in (ROOT/'scripts').glob('*.py'):ast.parse(p.read_text('utf-8'),filename=p.name)

def test_behavior_specs_are_honest_and_cover_boundaries():
    e=json.loads((ROOT/'evals/behavior-cases.json').read_text());cases=e['cases']
    assert len(cases)>=6 and e['execution_status']=='not_run'
    assert sum(c['should_trigger'] is False for c in cases)>=2
    assert sum(c['should_trigger'] is True for c in cases)>=2
    for c in cases:
        assert c['status']=='not_run' and c['actual_output'] is None
        assert set(['id','user_request','preconditions','should_trigger','expected_behavior','forbidden_behavior','assertions','status'])<=set(c)

def test_source_migration_documents_fourteen_modules():
    m=json.loads((ROOT/'assets/migration-manifest.json').read_text())
    assert len(m['original_modules'])==14 and m['from_version']=='1.0.0' and m['to_version']=='2.0.0'
    assert all(re.fullmatch('[0-9a-f]{64}',f['sha256']) for f in m['original_modules'])

def test_acceptance_runner_single_operation(tmp_path):
    import subprocess
    from support import write_fixture_set
    fixtures=write_fixture_set(tmp_path/'fixtures')
    out=tmp_path/'acceptance'
    result=subprocess.run([sys.executable,str(ROOT/'scripts/run_acceptance.py'),'--fixtures',str(fixtures),'--out',str(out),'--only-operation','curves'],capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    report=json.loads((out/'acceptance-results.json').read_text())
    assert report['status']=='passed' and report['case_count']==1
    from datetime import datetime
    assert datetime.fromisoformat(report['executed_at_utc']).tzinfo is not None
    assert report['cases'][0]['operation']=='curves' and report['cases'][0]['saved_files_reverified']
