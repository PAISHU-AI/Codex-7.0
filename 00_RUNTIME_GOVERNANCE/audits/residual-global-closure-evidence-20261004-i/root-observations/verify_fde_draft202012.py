"""One task-private, pinned-wheel Draft202012 validation; no runtime install."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request

ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
AUDIT = ROOT / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i'
SOURCE_SCHEMAS = ROOT / 'portable-runtime/.codex/agents/paishu-fde-agent/schemas'
EXPECTED_SCHEMAS = {
    'engagement-brief-v1.json': '7486127597d4dd67b37a7b951e6dcaebe62fa6457bcc9c31c01d7214cc271c81',
    'delivery-ledger-v1.json': '844dd94223a562b3ed13c6a161686ad372e9197339379853f3506a07a9f9288b',
    'delivery-closeout-v1.json': '62aa6a98fcb56ea917752d59b42d3c917a0aacd986d7206635ff4b0408f46f35',
    'productization-candidate-v1.json': '49830eb7e043f69910ad91ecee21c38925bf4d50a5853c457d81f4603e8cd201',
}
EXPECTED_WHEEL_SHA = '3fba0169e345c7175110351d456342c364814cfcf3b964ba4587f22915230a63'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def command(argv, env):
    result = subprocess.run(argv, env=env, capture_output=True, text=True, timeout=90)
    if result.returncode:
        raise RuntimeError('validator environment command failed: ' + str(result.returncode)
                           + '; ' + result.stderr[-1500:])
    return result


spec_path = Path(sys.argv[1])
spec = json.loads(spec_path.read_text())
report_path = Path(spec['report_path'])
assert report_path.parent == AUDIT / 'root-observations' and not report_path.exists()
assert len(spec['receipts']) == 4
assert {x['schema_name'] for x in spec['receipts']} == set(EXPECTED_SCHEMAS)
for item in spec['receipts']:
    instance = Path(item['path'])
    assert instance.is_relative_to(AUDIT) and not instance.is_symlink()
    assert sha(instance) == item['sha256']
    assert sha(SOURCE_SCHEMAS / item['schema_name']) == EXPECTED_SCHEMAS[item['schema_name']]
env = {k: v for k, v in os.environ.items()
       if not k.startswith('PIP_') and k not in ('PYTHONPATH', 'PYTHONHOME')}
env.update(PIP_CONFIG_FILE=os.devnull, PYTHONNOUSERSITE='1', PYTHONDONTWRITEBYTECODE='1')
receipt = {
    'schema': 'paishu/root-real-Draft202012-receipt-validation-v1',
    'started_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'request_sha256': sha(spec_path),
    'validator_version': 'jsonschema==4.25.1',
    'source': 'https://pypi.org/pypi/jsonschema/4.25.1/json',
    'wheel_only': True,
    'global_or_Host_install': False,
    'runtime_Source_Live_Current_Queue_HostMemory_writes': False,
    'temporary_environment_created': False,
    'temporary_environment_disposed': False,
    'schema_results': [],
    'mutation_authority': False,
}
temp_path = None
try:
    with tempfile.TemporaryDirectory(prefix='paishu-fde-schema-01a0f093-', dir='/private/tmp') as name:
        temp_path = Path(name)
        receipt['temporary_environment_path'] = name
        receipt['temporary_environment_created'] = True
        venv = temp_path / 'venv'
        command([sys.executable, '-B', '-m', 'venv', str(venv)], env)
        python = str(venv / 'bin/python')
        resolver = temp_path / 'resolver.json'
        command([python, '-B', '-m', 'pip', 'install', '--dry-run', '--ignore-installed',
                 '--no-cache-dir', '--disable-pip-version-check', '--only-binary=:all:',
                 '--index-url', 'https://pypi.org/simple', '--report', str(resolver),
                 'jsonschema==4.25.1'], env)
        packages = json.loads(resolver.read_text())['install']
        frozen = []
        for item in packages:
            info = item['download_info']
            url = info['url']
            parsed = urllib.parse.urlparse(url)
            assert parsed.scheme == 'https' and parsed.hostname == 'files.pythonhosted.org'
            filename = Path(parsed.path).name
            assert filename.endswith('.whl')
            digest = info['archive_info']['hashes']['sha256']
            package = item['metadata']['name']
            version = item['metadata']['version']
            if package == 'jsonschema':
                assert version == '4.25.1' and digest == EXPECTED_WHEEL_SHA
            frozen.append({'name': package, 'version': version, 'url': url,
                           'sha256': digest, 'filename': filename})
        assert len(frozen) <= 8 and any(x['name'] == 'jsonschema' for x in frozen)
        receipt['frozen_public_wheels'] = frozen
        receipt['frozen_before_install'] = True
        wheel_dir = temp_path / 'wheels'
        wheel_dir.mkdir()
        total = 0
        for item in frozen:
            target = wheel_dir / item['filename']
            with urllib.request.urlopen(item['url'], timeout=20) as response, target.open('xb') as output:
                assert urllib.parse.urlparse(response.geturl()).hostname == 'files.pythonhosted.org'
                while True:
                    data = response.read(1024 * 1024)
                    if not data:
                        break
                    total += len(data)
                    assert total < 100 * 1024 * 1024
                    output.write(data)
            assert sha(target) == item['sha256']
        lock = temp_path / 'wheel-lock.txt'
        lock.write_text('\n'.join(str(wheel_dir / x['filename']) + ' --hash=sha256:'
                                  + x['sha256'] for x in frozen) + '\n')
        command([python, '-B', '-m', 'pip', 'install', '--no-index', '--no-deps',
                 '--no-cache-dir', '--disable-pip-version-check', '--require-hashes',
                 '-r', str(lock)], env)
        runner = temp_path / 'validate.py'
        runner.write_text('''import json,sys\nfrom pathlib import Path\nnetwork_attempts=[]\ndef no_network(event,args):\n if event in ('socket.connect','urllib.Request'):\n  network_attempts.append(event)\n  raise RuntimeError('network prohibited during receipt validation')\nsys.addaudithook(no_network)\nfrom jsonschema import Draft202012Validator\nfrom importlib.metadata import version\ns=json.loads(Path(sys.argv[1]).read_text())\nr=[]\nfor item in s['receipts']:\n schema=json.loads((Path(sys.argv[2])/item['schema_name']).read_text())\n Draft202012Validator.check_schema(schema)\n errors=list(Draft202012Validator(schema).iter_errors(json.loads(Path(item['path']).read_text())))\n r.append({'path':item['path'],'schema_name':item['schema_name'],'passed':not errors,'errors':[{'path':list(e.absolute_path),'schema_path':list(e.absolute_schema_path),'message':e.message} for e in errors]})\nprint(json.dumps({'validator_version':version('jsonschema'),'results':r,'network_attempts':network_attempts},ensure_ascii=False))\n''')
        outcome = json.loads(command([python, '-B', '-I', str(runner), str(spec_path),
                                      str(SOURCE_SCHEMAS)], env).stdout)
        assert outcome['validator_version'] == '4.25.1'
        receipt['schema_results'] = outcome['results']
        receipt['all_four_passed'] = all(x['passed'] for x in outcome['results'])
        assert outcome['network_attempts'] == []
        receipt['validation_network_calls'] = len(outcome['network_attempts'])
        receipt['validation_network_attempts_blocked_by_audit_hook'] = True
        for item in spec['receipts']:
            assert sha(item['path']) == item['sha256']
            assert sha(SOURCE_SCHEMAS / item['schema_name']) == EXPECTED_SCHEMAS[item['schema_name']]
except Exception as error:
    receipt['all_four_passed'] = False
    receipt['error'] = {'type': type(error).__name__, 'message': str(error)}
finally:
    receipt['temporary_environment_disposed'] = temp_path is not None and not temp_path.exists()
    receipt['finished_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with report_path.open('x') as output:
        json.dump(receipt, output, ensure_ascii=False, indent=2)
        output.write('\n')
print(json.dumps({'all_four_passed': receipt.get('all_four_passed', False),
                  'temporary_environment_disposed': receipt['temporary_environment_disposed'],
                  'receipt_sha256': sha(report_path), 'report_path': str(report_path)}, ensure_ascii=False))
raise SystemExit(0 if receipt.get('all_four_passed') and receipt['temporary_environment_disposed'] else 1)
