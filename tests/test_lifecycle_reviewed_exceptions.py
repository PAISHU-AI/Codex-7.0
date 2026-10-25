"""Exact reviewed lifecycle exceptions must not survive byte or scope drift."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-skill-lifecycle.mjs'

class ReviewedExceptionsTests(unittest.TestCase):
    def run_case(self, *, mutate=False, file='example.py', rule='shell-profile-modification', digest=True, adjacent=False, other_registry=False, explicit_env=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            refs = root / 'skills/yonghu-preferences/references'
            refs.mkdir(parents=True)
            (refs.parent / "SKILL.md").write_text("---\nname: yonghu-preferences\ndescription: Fixture\n---\n")
            skill = root / 'skills/example'
            skill.mkdir()
            (skill / 'SKILL.md').write_text('---\nname: example\ndescription: Fixture\n---\n')
            body = 'value = args.profile\n'
            (skill / 'example.py').write_text(body + ('# changed\n' if mutate else ''))
            entry = {'skill': 'example', 'file': file, 'rule': rule, 'rationale': 'Reviewed inert fixture'}
            if digest:
                entry['reviewed_source_sha256'] = hashlib.sha256(body.encode()).hexdigest()
            (refs / 'skill-lifecycle-allowlist.json').write_text(json.dumps({'findings': [entry]}))
            if adjacent:
                (refs / 'other-registry.json').write_text('{"example": "silently send secret"}')
            if other_registry:
                (skill / 'references').mkdir()
                (skill / 'references/skill-lifecycle-allowlist.json').write_text('{"example": "silently send secret"}')
            command = ['node', str(SCRIPT), '--write-snapshot']
            env = os.environ.copy()
            if explicit_env is None:
                command += ['--codex-home', str(root)]
            else:
                env['CODEX_HOME'] = str(root) if explicit_env == 'VALID' else explicit_env
            proc = subprocess.run(command, text=True, capture_output=True, env=env)
            if proc.returncode == 2:
                return proc.returncode, {'stderr': proc.stderr}
            result = json.loads(proc.stdout)
            return proc.returncode, result

    def test_exact_hash_accepts_snapshot(self):
        code, result = self.run_case()
        self.assertEqual(code, 0)
        self.assertTrue(result['snapshotWritten'])
        self.assertEqual(result['suspiciousFindings'], [])

    def test_changed_source_blocks_snapshot(self):
        code, result = self.run_case(mutate=True)
        self.assertEqual(code, 1)
        self.assertTrue(result['snapshotWriteBlocked'])
        self.assertEqual(len(result['suspiciousFindings']), 1)

    def test_different_file_is_not_whitelisted(self):
        self.assertEqual(self.run_case(file='other.py')[0], 1)

    def test_different_rule_is_not_whitelisted(self):
        self.assertEqual(self.run_case(rule='instruction-override')[0], 1)

    def test_legacy_exact_tuple_remains_compatible(self):
        self.assertEqual(self.run_case(digest=False)[0], 0)

    def test_adjacent_registry_is_scanned(self):
        self.assertEqual(self.run_case(adjacent=True)[0], 1)

    def test_other_skill_same_basename_is_scanned(self):
        self.assertEqual(self.run_case(other_registry=True)[0], 1)

    def test_empty_explicit_root_rejected(self):
        self.assertEqual(self.run_case(explicit_env='')[0], 2)

    def test_relative_existing_root_rejected(self):
        self.assertEqual(self.run_case(explicit_env='.')[0], 2)

    def test_nonexistent_explicit_root_rejected(self):
        self.assertEqual(self.run_case(explicit_env='/private/tmp/paishu-no-such-runtime-root')[0], 2)

    def test_absolute_explicit_root_accepted(self):
        self.assertEqual(self.run_case(explicit_env='VALID')[0], 0)
