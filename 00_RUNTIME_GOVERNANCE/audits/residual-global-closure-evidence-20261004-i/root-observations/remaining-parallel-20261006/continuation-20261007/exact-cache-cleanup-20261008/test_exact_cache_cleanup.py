"""Destructive tests use only newly created synthetic fixture cache roots."""
import copy
import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('exact_cache_test_tool', OUT/'exact_cache_cleanup.py')
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)


class ExactCacheTests(unittest.TestCase):
    def setUp(self):
        fixtures = OUT/'synthetic-fixtures'
        fixtures.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix='cache-', dir=fixtures)
        self.root = Path(self.temp.name).resolve()
        self.addCleanup(self.temp.cleanup)
        self.proof = []
        for cache, names in zip(m.CACHE_PATHS, [('alpha',), ('beta', 'gamma')]):
            (self.root/cache).mkdir(parents=True)
            for name in names:
                source = Path(cache).parent/(name+'.py')
                (self.root/source).write_bytes(b'fixture_value = 1\n')
                target = Path(cache)/(name+'.cpython-314.pyc')
                (self.root/target).write_bytes(b'synthetic-regenerable-bytecode:'+name.encode())
                self.proof.append({'path': str(target), 'source': str(source),
                    'source_sha256': m.digest((self.root/source).read_bytes()), 'interpreter': sys.executable,
                    'status': 'regeneration_proven', 'exit_code': 0})
        self.hold = Path(m.CACHE_PATHS[0])/'held.cpython-312-pytest-7.4.4.pyc'
        (self.root/self.hold).write_bytes(b'unknown pytest artifact stays')
        self.proof.append({'path': str(self.hold), 'status': 'hold_unknown_tag'})
        self.proof_path = self.put('regeneration.json', self.proof)
        self.preflight = self.prestate()
        self.preflight_path = self.put('preflight.json', self.preflight)
        self.plan = m.freeze(self.root, self.proof_path, m.digest(self.proof_path.read_bytes()),
                             self.preflight_path, m.digest(self.preflight_path.read_bytes()))
        self.plan_path = self.put('plan.json', self.plan)
        self.user = self.auth('Root-user')
        self.platform = self.auth('platform')
        self.user_path = self.put('user.json', self.user)
        self.platform_path = self.put('platform.json', self.platform)

    def put(self, name, value):
        path = self.root/name
        path.write_bytes(m.packed(value))
        path.chmod(0o600)
        return path

    def prestate(self):
        targets = []
        for row in self.proof:
            if row['status'] != 'regeneration_proven':
                continue
            path = self.root/row['path']
            info = path.stat()
            targets.append({'path': str(path), 'sha256': m.digest(path.read_bytes()),
                'size': info.st_size, 'device': info.st_dev, 'inode': info.st_ino, 'nlink': info.st_nlink,
                'source': str(self.root/row['source']), 'source_sha256': row['source_sha256']})
        protected = self.root/'protected-queue.json'
        protected.write_bytes(b'{"unchanged":true}')
        return {'targets': targets, 'held': [str(self.hold)],
                'logical_bytes': sum(row['size'] for row in targets),
                'protected_hashes': {str(protected): m.digest(protected.read_bytes())}, 'mutation_authority': False}

    def auth(self, role):
        instant = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        return {'schema': m.AUTH_SCHEMA, 'role': role, 'decision': 'approved', 'scope': m.SCOPE,
            'project_root': str(self.root), 'plan_sha256': self.plan['plan_sha256'],
            'target_order': self.plan['target_order'], 'source_bindings_sha256': m.sha(self.plan['source_bindings']),
            'source_pins_sha256': m.sha(self.plan['source_pins']),
            'regeneration_proof_sha256': self.plan['regeneration_proof']['sha256'], 'receipt_id': 'synthetic-only-receipt',
            'issued_at': instant.isoformat(), 'expires_at': (instant+dt.timedelta(minutes=20)).isoformat(),
            'risk_acceptance': m.RISK if role == 'Root-user' else None, 'atomic_guarantee_required': False,
            'host_memory_write_authorized': False, 'runtime_write_authorized': False}

    def argv(self):
        return ['apply', '--plan', str(self.plan_path), '--plan-sha256', m.digest(self.plan_path.read_bytes()),
            '--user-authority', str(self.user_path), '--user-sha256', m.digest(self.user_path.read_bytes()),
            '--platform-authority', str(self.platform_path), '--platform-sha256', m.digest(self.platform_path.read_bytes())]

    def execute(self, **kw):
        return m.apply(self.plan_path, m.digest(self.plan_path.read_bytes()), self.user_path,
            m.digest(self.user_path.read_bytes()), self.platform_path, m.digest(self.platform_path.read_bytes()),
            checker=lambda p: {'status': 'closed', 'method': 'synthetic-exact-open-state'}, **kw)

    def cli(self, argv, label):
        label=os.environ.get('PAISHU_CACHE_TEST_PREFIX','RUN-'+str(os.getpid()))+'-'+label
        command = [sys.executable, '-I', '-S', '-B', str(OUT/'exact_cache_cleanup.py'), *argv]
        result = subprocess.run(command, capture_output=True, timeout=120)
        stdout, stderr = OUT/(label+'.stdout'), OUT/(label+'.stderr')
        stdout.write_bytes(result.stdout)
        stderr.write_bytes(result.stderr)
        receipt = {'argv': command, 'exit_code': result.returncode, 'fixture_only': True,
                   'tool_sha256': m.digest((OUT/'exact_cache_cleanup.py').read_bytes()),
                   'test_sha256': m.digest(Path(__file__).read_bytes()),
                   'stdout_path': str(stdout), 'stdout_sha256': m.digest(result.stdout),
                   'stderr_path': str(stderr), 'stderr_sha256': m.digest(result.stderr)}
        (OUT/(label+'-RECEIPT.json')).write_bytes(m.packed(receipt))
        print('ACTUAL_CLI_RECEIPT='+json.dumps(receipt, sort_keys=True))
        return result

    def test_actual_cli_positive_freeze_apply_hold_and_empty_directory(self):
        before = m.snapshot(self.root)
        result = self.cli(['freeze', '--project-root', str(self.root), '--regeneration-proof', str(self.proof_path),
            '--proof-sha256', m.digest(self.proof_path.read_bytes()), '--root-preflight', str(self.preflight_path),
            '--root-preflight-sha256', m.digest(self.preflight_path.read_bytes())], 'CORE-FREEZE-ACTUAL')
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(m.snapshot(self.root), before)
        self.assertEqual(json.loads(result.stdout), self.plan)
        result = self.cli(self.argv(), 'CORE-APPLY-ACTUAL')
        self.assertEqual(result.returncode, 0, result.stdout.decode()+result.stderr.decode())
        receipt = json.loads(result.stdout)
        self.assertEqual(receipt['status'], 'complete')
        self.assertEqual(len(receipt['deleted_files']), 3)
        self.assertEqual(len(receipt['removed_directories']), 1)
        self.assertEqual(len([x for x in receipt['environment_observation'] if isinstance(x['boundary'], int)]), 4)
        self.assertEqual((self.root/self.hold).read_bytes(), b'unknown pytest artifact stays')
        self.assertFalse((self.root/m.CACHE_PATHS[1]).exists())
        self.assertEqual((self.root/'protected-queue.json').read_bytes(), b'{"unchanged":true}')

    def assert_zero(self, result):
        self.assertEqual(result['status'], 'blocked', result)
        self.assertFalse(result['writes_performed'])
        self.assertEqual(result['completed_targets'], [])
        self.assertTrue(all((self.root/p).exists() for p in self.plan['files']))
        self.assertEqual((self.root/self.hold).read_bytes(), b'unknown pytest artifact stays')

    def resign_fixture(self):
        self.plan['plan_sha256'] = m.sha({k:v for k,v in self.plan.items() if k != 'plan_sha256'})
        self.put('plan.json', self.plan)
        self.user = self.auth('Root-user'); self.platform = self.auth('platform')
        self.put('user.json', self.user); self.put('platform.json', self.platform)

    def test_wrong_and_extra_authority_fields_actual_CLI_zero_write(self):
        for key, value in [('scope', 'general-delete'), ('target_order', []), ('runtime_write_authorized', True),
                            ('risk_acceptance', None), ('atomic_guarantee_required', True), ('extra', True)]:
            with self.subTest(key=key):
                self.user = self.auth('Root-user'); self.user[key] = value; self.put('user.json', self.user)
                result = self.cli(self.argv(), 'NEGATIVE-AUTH-'+key)
                self.assertEqual(result.returncode, 2)
                self.assert_zero(json.loads(result.stdout))

    def test_missing_authority_actual_CLI_zero_write(self):
        args = self.argv()
        self.user_path.unlink()
        result = self.cli(args, 'NEGATIVE-MISSING-AUTH')
        self.assertEqual(result.returncode, 2)
        self.assert_zero(json.loads(result.stdout))

    def test_expired_authority_actual_CLI_zero_write(self):
        self.user['expires_at'] = '2026-01-01T00:00:00+00:00';self.put('user.json', self.user)
        result = self.cli(self.argv(), 'NEGATIVE-EXPIRED-AUTH')
        self.assertEqual(result.returncode, 2)
        receipt = json.loads(result.stdout)
        self.assertIn('expired', receipt['reason']);self.assert_zero(receipt)

    def test_source_drift_actual_CLI_zero_write(self):
        (self.root/self.proof[0]['source']).write_bytes(b'changed direct source')
        result = self.cli(self.argv(), 'NEGATIVE-SOURCE-DRIFT')
        self.assertEqual(result.returncode, 2)
        self.assertIn('source', json.loads(result.stdout)['reason']);self.assert_zero(json.loads(result.stdout))

    def test_source_pin_missing_or_modified_rejects(self):
        del self.plan['source_pins'][str(m.ENGINE)]
        self.resign_fixture()
        result = self.execute();self.assertIn('Source_drift', result['reason']);self.assert_zero(result)

    def test_set_added_or_held_changed_rejects_whole_plan(self):
        extra = self.root/m.CACHE_PATHS[0]/'extra.cpython-314.pyc'
        extra.write_bytes(b'outside frozen set')
        result = self.execute();self.assertIn('set_drift', result['reason']);self.assert_zero(result)
        extra.unlink()
        held = self.root/self.hold;held.write_bytes(b'changed held bytecode')
        result = self.execute();self.assertFalse(result['writes_performed']);self.assertIn('content_drift', result['reason'])

    def test_symlink_hardlink_and_nonregular_fail_before_write(self):
        path = self.root/self.plan['files'][0]
        original = path.read_bytes()
        path.unlink();path.symlink_to(self.root/self.proof[0]['source'])
        result = self.execute();self.assertFalse(result['writes_performed'])
        path.unlink();path.write_bytes(original)
        linked = self.root/'extra-hardlink.pyc';os.link(path, linked)
        result = self.execute();self.assertFalse(result['writes_performed']);self.assertIn('link', result['reason'])
        linked.unlink();path.unlink();os.mkfifo(path)
        result = self.execute();self.assertFalse(result['writes_performed']);self.assertEqual(result['completed_targets'], [])

    def test_nonpyc_and_unknown_regeneration_fail_readonly_freeze(self):
        bad = self.root/m.CACHE_PATHS[0]/'not-cache.txt';bad.write_bytes(b'retain business bytes')
        proof = self.proof+[{'path': str(bad.relative_to(self.root)), 'status': 'hold_unknown_tag'}]
        self.put('regeneration.json', proof)
        with self.assertRaisesRegex(m.GuardError, 'hold_proof_fields'):
            m.freeze(self.root, self.proof_path, m.digest(self.proof_path.read_bytes()),
                     self.preflight_path, m.digest(self.preflight_path.read_bytes()))
        self.assertEqual(bad.read_bytes(), b'retain business bytes')

    def test_missing_or_changed_regeneration_proof_rejects(self):
        self.proof[0]['exit_code'] = 1;self.put('regeneration.json', self.proof)
        result = self.execute();self.assertIn('sha_drift', result['reason']);self.assert_zero(result)

    def test_open_unknown_checker_failure_preserves_evidence(self):
        for state in ('open', 'unknown'):
            with self.subTest(state=state):
                result = m.apply(self.plan_path, m.digest(self.plan_path.read_bytes()), self.user_path,
                    m.digest(self.user_path.read_bytes()), self.platform_path, m.digest(self.platform_path.read_bytes()),
                    checker=lambda p: {'status': state, 'method':'fixture-live-probe', 'exit_code':7,
                        'stdout_sha256':m.digest(b'fixture'), 'stderr_sha256':m.digest(b'fixture-error')})
                self.assert_zero(result)
                observations = result['environment_observation'][0]['observations']
                self.assertEqual(observations[-1]['status'], state)
                self.assertEqual(observations[-1]['method'], 'fixture-live-probe')
                self.assertEqual(observations[-1]['stderr_sha256'], m.digest(b'fixture-error'))
                self.assertIn('observed_at', observations[-1])

    def test_after_first_delete_source_or_set_drift_stops_exact_suffix(self):
        first = self.plan['files'][0]
        archive = self.root/'unrelated-preserved-cache-copy'
        def changed(index, relative):
            if index == 1:
                # A competing writer changed another file after one irreversible unlink.
                (self.root/self.plan['files'][1]).write_bytes(b'competing content')
                archive.write_bytes(b'not touched by the cleanup candidate')
        result = self.execute(before_boundary=changed)
        self.assertEqual(result['status'], 'partial_failure')
        self.assertEqual(result['completed_targets'], [first])
        self.assertEqual(result['remaining_targets'], self.plan['target_order'][1:])
        self.assertEqual(result['deleted_files'][0]['inode'], self.plan['snapshot'][str(Path(first).parent)]['entries'][Path(first).name]['inode'])
        self.assertEqual(result['deleted_files'][0]['content_sha256'], self.plan['snapshot'][str(Path(first).parent)]['entries'][Path(first).name]['content_sha256'])
        self.assertEqual(archive.read_bytes(), b'not touched by the cleanup candidate')
        self.assertTrue((self.root/self.plan['files'][1]).exists())

    def test_authority_expiry_between_mutations_stops_suffix(self):
        def expired(index, relative):
            if index == 1:
                self.user['expires_at'] = '2026-01-01T00:00:00+00:00';self.put('user.json', self.user)
        result = self.execute(before_boundary=expired)
        self.assertEqual(result['status'], 'partial_failure')
        self.assertEqual(len(result['completed_targets']), 1)
        self.assertIn('sha_drift', result['reason'])

    def test_pre_mutation_rename_or_restore_conflict_never_recovered_or_deleted(self):
        cache = self.root/m.CACHE_PATHS[1]
        displaced = cache.parent/'concurrent-renamed-cache'
        cache.rename(displaced);cache.mkdir()
        (cache/'foreign.pyc').write_bytes(b'foreign restore-name conflict')
        result = self.execute()
        self.assertFalse(result['writes_performed']);self.assertEqual(result['completed_targets'], [])
        self.assertTrue(all((displaced/Path(p).name).exists() for p in self.plan['files'] if str(Path(p).parent) == m.CACHE_PATHS[1]))
        self.assertEqual((cache/'foreign.pyc').read_bytes(), b'foreign restore-name conflict')
        self.assertTrue(displaced.exists())

    def test_post_first_delete_rename_conflict_stops_without_restore(self):
        cache = self.root/m.CACHE_PATHS[1]
        displaced = cache.parent/'renamed-after-first-delete'
        def rename(index, relative):
            if index == 1:
                cache.rename(displaced);cache.mkdir();(cache/'foreign.pyc').write_bytes(b'foreign')
        result = self.execute(before_boundary=rename)
        self.assertEqual(result['status'], 'partial_failure');self.assertEqual(len(result['completed_targets']), 1)
        self.assertTrue(displaced.exists());self.assertEqual((cache/'foreign.pyc').read_bytes(), b'foreign')
        self.assertTrue((displaced/Path(self.plan['files'][1]).name).exists())

    def test_replay_is_drift_no_inferred_success(self):
        result = self.execute();self.assertEqual(result['status'], 'complete')
        replay = self.execute();self.assertFalse(replay['writes_performed']);self.assertEqual(replay['completed_targets'], [])
        self.assertEqual(replay['status'], 'blocked')

    def test_lsof_exit_status_stderr_and_parse_failclosed(self):
        cases = [(1, b'', b'', 'closed'), (1, b'', b'permission denied', 'unknown'),
                 (0, b'p123\nn'+str(self.root/self.hold).encode()+b'\n', b'', 'open'),
                 (0, b'invalid-output', b'', 'unknown'), (2, b'', b'', 'unknown')]
        for code, out, err, expected in cases:
            with self.subTest(code=code, stderr=err), patch.object(m.subprocess, 'run', return_value=subprocess.CompletedProcess([],code,out,err)):
                observed = m.real_open_checker(str(self.root/self.hold))
                self.assertEqual(observed['status'], expected)
                self.assertEqual(observed['stderr_sha256'], m.digest(err))

    def test_old_rename_apply_entry_not_reachable_from_CLI(self):
        before = m.snapshot(self.root)
        result = self.cli(['apply-exact'], 'NEGATIVE-LEGACY-ENTRY')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(m.snapshot(self.root), before)
        self.assertFalse(any(p.name.startswith('.paishu-cleaner-python-cache-txn-') for p in self.root.rglob('*')))


if __name__ == '__main__':
    unittest.main(verbosity=2)
