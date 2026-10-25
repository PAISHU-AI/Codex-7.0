"""Root-reviewed Release caller: only the exact developer child loses Root context."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BINDING_SHA = 'fad8693259a7a18efa99015c2a3d50692b1b69f3bcd29f52e35dadf2266cce7f'
ROOT_FIELDS = ('PAISHU_CURRENT_PROFILE_PROJECT', 'PAISHU_CURRENT_PROFILE_QUEUE_ID',
               'PAISHU_CURRENT_PROFILE_ENVELOPE', 'PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256')

def sha(path):
    if any(p.is_symlink() for p in [path, *path.parents]) or not path.is_file():
        raise ValueError('caller dependency identity drift')
    return hashlib.sha256(path.read_bytes()).hexdigest()

def binding():
    path = HERE / 'binding.json'
    if sha(path) != BINDING_SHA:
        raise ValueError('caller binding drift')
    return json.loads(path.read_text())

def child_environment(arguments, incoming, config):
    """Pure routing; flags and script arguments remain byte-for-byte unchanged."""
    env = dict(incoming)
    project = Path(config['project'])
    env['PYTHONPATH'] = os.pathsep.join([str(project / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts'),
                                       str(project / 'scripts')])
    if arguments == ['-B', 'scripts/validate_paishu_ceo_agent.py']:
        if Path.cwd() != project or sha(project / 'scripts/validate_paishu_ceo_agent.py') != config['validator_sha256']:
            raise ValueError('exact developer validator Source drift')
        for key in ROOT_FIELDS:
            env.pop(key, None)
    if arguments == ['scripts/generate_skill_source_review.py', '--check']:
        if Path.cwd() != project or sha(project / 'scripts/generate_skill_source_review.py') != config['source_review_sha256']:
            raise ValueError('exact Source-review checker drift')
        for key in ('PAISHU_RIGHTS_SELECTION', 'PAISHU_RIGHTS_SELECTION_SHA256', 'PAISHU_RIGHTS_SELECTION_SCOPE'):
            env.pop(key, None)
    return env

def python_child(arguments):
    config = binding()
    real = Path(config['real_python'])
    if sha(real) != config['real_python_sha256']:
        raise ValueError('real Python interpreter drift')
    env = child_environment(arguments, os.environ, config)
    os.execve(str(real), [str(real), *arguments], env)

def require_fresh_authority(envelope_sha, policy_sha=None):
    # These exact retired packets belong to the cancelled prior lineage; they
    # are rejection references only, never defaults or accepted authority.
    if envelope_sha in {'1fe44f1651bb43f515160bb4342907675a65262faffca452cc931808ea38c4ff', '553319c84cbf82b814c62471f93441a77e85b6663f5aae09c611bad99a9dba88'}:
        raise ValueError('retired prior envelope cannot authorize release-boundary Release')
    if policy_sha in {'1350024bc5d24d384b0f4754a3f103fad29cab0657850258433d42084c0a5130', '99b2bdd93f9edb3a308c7e6876ecd7e5d22e8b72d9812bc61ede798a583074f3'}:
        raise ValueError('retired prior policy cannot authorize release-boundary Release')


def validate_queue_identity(queue, config):
    """Reject every old/cancelled lineage; publication still uses native gates."""
    expected = {'queue_id': config['queue_id'], 'run_id': config['run_id'],
                'project_root': config['project'], 'audit_directory': config['audit_directory'],
                'post_audit_directory': config['post_audit_directory'], 'target_mode': 'REMEDIATE'}
    if any(queue.get(key) != value for key, value in expected.items()):
        raise ValueError('strict release-boundary Queue/run/audit identity drift')
    if queue.get('state') in {'CANCELLED', 'COMPLETE'} or queue.get('cancel_requested'):
        raise ValueError('Release caller rejects terminated Queue')
    if (queue.get('audit_lineage') or {}).get('audit_id') != config['audit_id']:
        raise ValueError('strict release-boundary audit lineage drift')
    if (queue.get('post_audit_lineage') or {}).get('audit_id') != config['post_audit_id']:
        raise ValueError('Release requires exact completed post-audit lineage')


def raw_release_environment(config, expected_raw_sha, incoming):
    path = Path(config['project']) / config['raw_source_manifest_relative_path']
    if len(expected_raw_sha) != 64 or any(c not in '0123456789abcdef' for c in expected_raw_sha):
        raise ValueError('explicit raw Source digest required')
    if sha(path) != expected_raw_sha:
        raise ValueError('raw workspace Source manifest drift or package projection substituted')
    env = dict(incoming)
    env['PAISHU_PACKAGE_SOURCE_MANIFEST'] = str(path)
    env['PAISHU_PACKAGE_SOURCE_SHA256'] = expected_raw_sha
    return env

def release_capture(delegate, exact_argv, config, expected_raw_sha):
    # Delegate actual subprocess return untouched; only this exact outer argv
    # receives raw Source binding. Native claim/lease/result logic is unchanged.
    expected = ['bash', str(Path(config['project']) / 'scripts/final_release_check.sh'),
                '--package', 'PAISHU-Codex-Current']
    if exact_argv != expected:
        raise ValueError('native Release outer argv drift')
    def run(arguments, *args, **kwargs):
        if arguments == exact_argv:
            if kwargs.get('cwd') != config['project'] or kwargs.get('shell', False):
                raise ValueError('Release process scope drift')
            kwargs['env'] = raw_release_environment(config, expected_raw_sha,
                                                   kwargs.get('env', os.environ))
        return delegate(arguments, *args, **kwargs)
    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected-caller-sha256', required=True)
    parser.add_argument('--envelope-relative-path', required=True)
    parser.add_argument('--envelope-sha256', required=True)
    parser.add_argument('--expected-revision', required=True, type=int)
    parser.add_argument('--policy-sha256', required=True)
    parser.add_argument('--raw-source-manifest-sha256', required=True)
    args = parser.parse_args()
    if sha(Path(__file__)) != args.expected_caller_sha256:
        raise ValueError('independently approved caller digest drift')
    require_fresh_authority(args.envelope_sha256, args.policy_sha256)
    config = binding(); project = Path(config['project']); queue_path = Path(config['queue_path'])
    if sha(project / 'scripts/final_release_check.sh') != config['release_script_sha256']:
        raise ValueError('production Release Source drift')
    if sha(project / 'scripts/validate_paishu_ceo_agent.py') != config['validator_sha256']:
        raise ValueError('developer validator Source drift')
    raw_release_environment(config, args.raw_source_manifest_sha256, {})
    queue = json.loads(queue_path.read_text())
    validate_queue_identity(queue, config)
    # Root supplies these explicit fresh bindings independently. There is no old
    # policy/envelope fallback and no inference from a settlement-owned digest.
    values = (str(project), config['queue_id'], args.envelope_relative_path, args.envelope_sha256)
    os.environ.update(dict(zip(ROOT_FIELDS, values)))
    agent_scripts = project / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts'
    os.environ['PYTHONPATH'] = os.pathsep.join([str(agent_scripts), str(project / 'scripts')])
    sys.path[:0] = [str(agent_scripts), str(project / 'scripts')]
    entry = agent_scripts / 'task_queue.py'
    spec = importlib.util.spec_from_file_location('g14_release_native', entry)
    engine = importlib.util.module_from_spec(spec); sys.modules[spec.name] = engine; spec.loader.exec_module(engine)
    queue = engine.load_queue(queue_path)
    validate_queue_identity(queue, config)
    profile = engine._v8_profile(queue)
    require_fresh_authority(args.envelope_sha256, profile.envelope["policy_sha256"])
    if profile.envelope['policy_sha256'] != args.policy_sha256:
        raise ValueError('explicit Root policy digest differs from envelope')
    profile.policy().recheck()
    os.environ['PAISHU_CURRENT_PROFILE_QUEUE'] = str(queue_path)
    os.environ['PAISHU_RIGHTS_SELECTION'] = str(project / profile.envelope['policy_relative_path'])
    os.environ['PAISHU_RIGHTS_SELECTION_SHA256'] = profile.envelope['policy_sha256']
    os.environ['PAISHU_RIGHTS_SELECTION_SCOPE'] = 'current-internal-only'
    os.environ['PAISHU_G14_RELEASE_CALLER_SHA256'] = args.expected_caller_sha256
    os.environ['PATH'] = str(HERE / 'bin') + os.pathsep + os.environ['PATH']
    original_run = engine.subprocess.run
    engine.subprocess.run = release_capture(original_run, engine.handler_argv(queue, 'VERIFY-RELEASE', queue_path), config, args.raw_source_manifest_sha256)
    try:
        result = engine.execute_task(queue_path, 'VERIFY-RELEASE', args.expected_revision)
    finally:
        engine.subprocess.run = original_run
    print(json.dumps({'revision': result['revision'], 'task_status': result['tasks']['VERIFY-RELEASE']['status']}))

if __name__ == '__main__':
    main()
