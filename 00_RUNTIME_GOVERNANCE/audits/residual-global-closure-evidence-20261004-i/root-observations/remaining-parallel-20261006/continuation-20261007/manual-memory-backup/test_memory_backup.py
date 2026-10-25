import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import memory_backup as mb


class BackupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='paishu-backup-fixture-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        (self.source / 'MEMORY.md').write_text('合成测试；不是用户记忆\n')
        (self.source / 'rollout_summaries').mkdir()
        (self.source / 'rollout_summaries/demo.md').write_bytes(b'synthetic\n')
        self.selection = self.root / 'selection.json'
        self.names = ['MEMORY.md', 'rollout_summaries/demo.md']
        self.selection.write_text(json.dumps(self.names))
        self.archive = self.root / 'backup.zip'

    def make(self):
        return mb.create(self.source, self.selection, self.archive)

    def test_real_cli_backup_verify_restore(self):
        script = str(Path(mb.__file__))
        def run(*args):
            result = subprocess.run([sys.executable, '-B', script, *map(str, args)],
                                    capture_output=True, text=True, check=True)
            return json.loads(result.stdout)
        receipt = run('backup', '--source', self.source, '--selection', self.selection, '--output', self.archive)
        self.assertEqual(run('verify', '--archive', self.archive, '--sha256', receipt['sha256'])['verified_files'], 2)
        restored = self.root / 'restored'
        result = run('restore-test', '--archive', self.archive, '--sha256', receipt['sha256'], '--output', restored)
        self.assertTrue(result['byte_verified'])
        self.assertEqual(mb.read_selected(self.source, self.names), mb.read_selected(restored, self.names))
        self.assertEqual(self.archive.stat().st_mode & 0o777, 0o600)

    def test_selection_paths_and_duplicates(self):
        for names in [['../secret'], ['/MEMORY.md'], ['auth.json'], ['sessions/a.md'],
                      ['extensions/skysight/instructions.md'], ['MEMORY.md', 'MEMORY.md']]:
            with self.subTest(names=names):
                self.selection.write_text(json.dumps(names))
                with self.assertRaises(ValueError): self.make()
                self.assertFalse(self.archive.exists())

    def test_retained_addenda_exact_allowlist(self):
        for name in mb.RETAINED_ADDENDA:
            self.assertTrue(mb.allowed(name))
        self.assertFalse(mb.allowed('extensions/raw_variant_preservation/unreviewed.md'))

    def test_symlink_source(self):
        p = self.source / 'MEMORY.md'
        p.unlink()
        p.symlink_to(self.source / 'rollout_summaries/demo.md')
        with self.assertRaises(ValueError): self.make()

    def test_source_drift_no_publish(self):
        original = mb.read_selected
        calls = 0
        def drift(*args):
            nonlocal calls
            calls += 1
            data = original(*args)
            if calls == 2: data['MEMORY.md'] = b'changed'
            return data
        with patch.object(mb, 'read_selected', side_effect=drift):
            with self.assertRaisesRegex(ValueError, 'drift'): self.make()
        self.assertFalse(self.archive.exists())

    def test_wrong_archive_hash(self):
        self.make()
        with self.assertRaises(ValueError): mb.verified(self.archive, '0' * 64)

    def test_no_overwrite(self):
        receipt = self.make()
        with self.assertRaises(ValueError): self.make()
        with self.assertRaises(ValueError): mb.restore(self.archive, receipt['sha256'], self.source)

    def test_runtime_restore_forbidden(self):
        receipt = self.make()
        for name in ['.codex', 'portable-runtime']:
            with self.assertRaises(ValueError): mb.restore(self.archive, receipt['sha256'], self.root / name)

    def test_nested_source_destination(self):
        with self.assertRaises(ValueError): mb.create(self.source, self.selection, self.source / 'backup.zip')

    def test_malicious_archives(self):
        for name in ['files/../escape.md', '/outside', 'files/extensions/skysight/x.md']:
            with self.subTest(name=name):
                bad = self.root / 'bad.zip'
                with zipfile.ZipFile(bad, 'w') as z:
                    z.writestr('manifest.json', json.dumps({'schema': 'selected-memory-backup/v1',
                                 'files': {'../escape.md': {'sha256': mb.digest(b'x'), 'size': 1}}}))
                    z.writestr(name, b'x')
                with self.assertRaises(ValueError): mb.verified(bad, mb.digest(bad.read_bytes()))

    def test_extra_missing_corrupt_or_duplicate_members(self):
        receipt = self.make()
        with zipfile.ZipFile(self.archive) as z: entries = [(i.filename, z.read(i)) for i in z.infolist()]
        for mode in ['extra', 'missing', 'corrupt', 'duplicate']:
            bad = self.root / (mode + '.zip')
            with zipfile.ZipFile(bad, 'w') as z:
                for name, data in entries:
                    if mode == 'missing' and name == 'files/MEMORY.md': continue
                    z.writestr(name, b'tampered' if mode == 'corrupt' and name == 'files/MEMORY.md' else data)
                if mode == 'extra': z.writestr('unexpected', b'x')
                if mode == 'duplicate': z.writestr('files/MEMORY.md', b'x')
            with self.assertRaises((ValueError, KeyError)): mb.verified(bad, mb.digest(bad.read_bytes()))


if __name__ == '__main__':
    unittest.main()
