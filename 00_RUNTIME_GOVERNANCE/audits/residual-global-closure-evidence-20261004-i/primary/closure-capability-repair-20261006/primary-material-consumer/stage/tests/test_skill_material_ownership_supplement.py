import ast
import copy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import subprocess
import tempfile
import unittest

CANDIDATE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CANDIDATE / 'scripts'))
import rights_source_selection as source
import skill_ownership_declarations as ownership
import skill_material_ownership_supplement as supplement
import current_package_contract as contract
import build_current_package as builder
spec = importlib.util.spec_from_file_location('supplement_generator', CANDIDATE / 'scripts/generate_skill_source_review.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)
SOURCE_ROOT = Path(os.environ.get('SUPPLEMENT_SOURCE_ROOT', str(CANDIDATE)))

class SupplementTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='exact-markdown-supplement-')
        self.project = Path(self.tmp.name).resolve()
        self.material = self.project / supplement.MEMBER_PATH
        self.material.parent.mkdir(parents=True)
        self.material.write_bytes((SOURCE_ROOT / supplement.MEMBER_PATH).read_bytes())
        self.packet = source.decode((CANDIDATE / supplement.SUPPLEMENT).read_bytes())
        # Keep original one-member v1 regression fixtures after additive v2 activation.
        if self.packet.get('schema_version') == supplement.SCHEMA_V2:
            self.packet = {
                'schema_version': supplement.SCHEMA,
                'declaration_receipt': self.packet['declaration_receipt'],
                'review_receipt': self.packet['member_review_receipts'][0]['review_receipt'],
                'members': self.packet['members'][:1],
                'excluded_scope': self.packet['excluded_scope'],
                'mutation_authority': self.packet['mutation_authority'],
            }
        self.packet_path = self.project / supplement.SUPPLEMENT
        self.packet_path.parent.mkdir(parents=True)
        self.write_packet()
        self.skill = self.material.parents[1]
        (self.skill / 'SKILL.md').write_text('---\nname: backend-design\n---\nSynthetic fixture, no ownership assertion.\n')
        self.before = (generator.PROJECT, generator.OUT, generator.PORTABLE_SKILLS, generator.INDEX)
        generator.PROJECT = self.project
        generator.OUT = self.packet_path.parent
        generator.PORTABLE_SKILLS = self.project / 'portable-runtime/.codex/skills'
        generator.INDEX = self.project / source.INDEX
    def tearDown(self):
        generator.PROJECT, generator.OUT, generator.PORTABLE_SKILLS, generator.INDEX = self.before
        self.tmp.cleanup()
    def write_packet(self):
        self.packet_path.write_bytes(source.packed(self.packet))
    def load(self):
        self.write_packet()
        return supplement.load_supplement(self.project)
    def test_actual_reference_and_fixed_review(self):
        actual = self.load()
        self.assertEqual(actual['members'][0]['path'], supplement.MEMBER_PATH)
        self.assertEqual(source.sha(self.material.read_bytes()), supplement.MATERIAL_SHA)
        self.assertEqual(supplement.metadata(actual)['rights_holder'] if 'rights_holder' in supplement.metadata(actual) else supplement.metadata(actual)['members'][0]['rights_holder'], 'PAISHU')
    def test_generator_and_checker_actually_consume_supplement(self):
        records = generator.build_records()
        payload = generator.manifest_payload(records)
        self.assertIn('material_ownership_supplement', payload)
        self.assertNotIn('rights_holder', records[0])
        (self.project / source.REVIEW).write_text(json.dumps(payload))
        self.assertTrue(generator.check_manifest(records)['ok'])
        payload['material_ownership_supplement']['members'][0]['rights_holder'] = 'other'
        (self.project / source.REVIEW).write_text(json.dumps(payload))
        self.assertIn('material-ownership-supplement-mismatch', generator.check_manifest(records)['errors'])
    def test_missing_supplement_preserves_existing_generator_path(self):
        self.packet_path.unlink()
        records = generator.build_records()
        payload = generator.manifest_payload(records)
        self.assertNotIn('material_ownership_supplement', payload)
        (self.project / source.REVIEW).write_text(json.dumps(payload))
        self.assertTrue(generator.check_manifest(records)['ok'])
    def test_bad_material_sha_rejected(self):
        self.packet['members'][0]['canonical_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'material_binding'): self.load()
    def test_actual_body_drift_rejected(self):
        self.material.write_bytes(b'changed bytes')
        with self.assertRaisesRegex(ValueError, 'material_drift'): self.load()
    def test_bad_declaration_rejected(self):
        self.packet['declaration_receipt']['raw_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'declaration_binding'): self.load()
    def test_changed_declaration_cannot_be_self_hash_accepted(self):
        receipt = self.packet['declaration_receipt']
        receipt['payload']['holder_display_name'] = 'Other'
        receipt['raw_utf8'] = source.packed(receipt['payload']).decode()
        receipt['raw_sha256'] = source.sha(receipt['raw_utf8'].encode())
        with self.assertRaisesRegex(ValueError, 'declaration_binding'): self.load()
    def test_review_hash_drift_rejected(self):
        self.packet['review_receipt']['raw_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'review_binding'): self.load()
    def test_actual_thirdparty_review_cannot_override_pinned_root(self):
        receipt = self.packet['review_receipt']
        receipt['payload']['third_party_rights_granted'] = True
        receipt['raw_utf8'] = source.packed(receipt['payload']).decode()
        receipt['raw_sha256'] = source.sha(receipt['raw_utf8'].encode())
        with self.assertRaisesRegex(ValueError, 'review_binding'): self.load()
    def test_held_review_rejected(self):
        self.packet['review_receipt']['payload']['full_text_read'] = False
        with self.assertRaisesRegex(ValueError, 'review_payload'): self.load()
    def test_grant_public_whole_license_authorship_rejected(self):
        for field, value in [('third_party_rights_granted', True), ('redistribution_grant_created', True), ('whole_package_rights_closed', True), ('public_customer_colleague_redistribution_accepted', True), ('license_selected', 'MIT'), ('independent_historical_authorship', True)]:
            with self.subTest(field=field):
                original = copy.deepcopy(self.packet)
                self.packet['members'][0][field] = value
                with self.assertRaisesRegex(ValueError, 'rights_or_license_upgrade'): self.load()
                self.packet = original
    def test_forbidden_members_rejected_before_body_read(self):
        for relative in ['portable-runtime/.codex/skills/04-backend-design/SKILL.md', 'portable-runtime/.codex/skills/04-backend-design/LICENSE', 'portable-runtime/.codex/skills/04-backend-design/NOTICE.md', 'portable-runtime/.codex/skills/04-backend-design/references/generated-note.md', 'portable-runtime/.codex/skills/04-backend-design/scripts/tool.py', 'portable-runtime/.codex/skills/04-backend-design/data.json', 'portable-runtime/.codex/agents/example/AGENT_RUNTIME.md']:
            with self.subTest(relative=relative):
                self.packet['members'][0]['path'] = relative
                with self.assertRaisesRegex(ValueError, 'forbidden_or_unreviewed_member'): self.load()
    def test_traversal_and_absolute_paths_rejected(self):
        for relative in ['../outside.md', '/outside.md', supplement.MEMBER_PATH.replace('/references/', '/references/../references/'), supplement.MEMBER_PATH.replace('/', '\\')]:
            with self.subTest(relative=relative):
                self.packet['members'][0]['path'] = relative
                with self.assertRaisesRegex(ValueError, 'supplement_path'): self.load()
    def test_member_symlink_rejected(self):
        real = self.project / 'controlled-real.md'
        real.write_bytes(self.material.read_bytes())
        self.material.unlink()
        self.material.symlink_to(real)
        with self.assertRaisesRegex(ValueError, 'symlink'): self.load()
    def test_manifest_symlink_rejected(self):
        real = self.project / 'controlled-packet.json'
        real.write_bytes(self.packet_path.read_bytes())
        self.packet_path.unlink()
        self.packet_path.symlink_to(real)
        with self.assertRaisesRegex(ValueError, 'symlink'): supplement.load_supplement(self.project)
    def test_duplicate_or_extra_member_rejected(self):
        self.packet['members'].append(copy.deepcopy(self.packet['members'][0]))
        with self.assertRaisesRegex(ValueError, 'exact_member_count'): self.load()
    def test_unknown_fields_rejected(self):
        self.packet['public_rights_granted'] = False
        with self.assertRaisesRegex(ValueError, 'fields'): self.load()
    def test_exclusion_drift_rejected(self):
        self.packet['excluded_scope'] = []
        with self.assertRaisesRegex(ValueError, 'exclusions'): self.load()
    def test_mutation_authority_rejected(self):
        self.packet['mutation_authority'] = True
        with self.assertRaisesRegex(ValueError, 'supplement_schema'): self.load()
    def test_existing227_baseline_and_v1v2_original_parser(self):
        # Compare the actual frozen manifests without replaying 227 outside bodies.
        real_packet = source.decode((SOURCE_ROOT / '00_RUNTIME_GOVERNANCE/manifests/skill-ownership-declarations.json').read_bytes())
        self.assertEqual(len(real_packet['ownership_reviews']), 227)
        self.assertEqual(real_packet['baseline_records_sha256'], 'd68b515cc29edb533ca4a329dc9984978396f8ae5e46fd946f0d49a21ea349b3')
        actual_review = source.decode((SOURCE_ROOT / source.REVIEW).read_bytes())
        after = generator.manifest_payload(actual_review['records'])
        self.assertEqual(source.packed(after['records']), source.packed(actual_review['records']))
        import test_skill_ownership_declarations as legacytests
        fixture = legacytests.OwnershipTests('test_declared_owner_separate_from_license')
        fixture.setUp()
        try:
            expected = fixture.load()
            base = source.decode(fixture.review_path.read_bytes())
            base['material_ownership_supplement'] = supplement.metadata(self.packet)
            fixture.review_path.write_bytes(source.packed(base))
            self.assertEqual(fixture.load(), expected)
        finally:
            fixture.tearDown()
    def test_natural_current_copy_scrub_and_restored_consumer(self):
        records = generator.build_records()
        review = generator.manifest_payload(records)
        (self.project / source.REVIEW).write_text(json.dumps(review, ensure_ascii=False))
        # Existing copy_item includes all required pure project consumers naturally.
        shutil.copytree(CANDIDATE / 'scripts', self.project / 'scripts')
        projected = self.project / 'controlled-current-fixture'
        projected.mkdir()
        for relative in ['scripts', 'portable-runtime', '00_RUNTIME_GOVERNANCE']:
            self.assertIn(relative, contract.INCLUDED_PATHS)
            builder.copy_item(self.project / relative, projected / relative, project_root=self.project)
        changed = contract.scrub_package_brand_tree(projected)
        verified = supplement.verify_natural_current(projected)
        self.assertEqual(verified['canonical_material_sha256'], supplement.MATERIAL_SHA)
        self.assertEqual(verified['packaged_material_sha256'], supplement.MATERIAL_SHA)
        self.assertTrue(verified['self_contained'])
        self.assertNotIn(supplement.MEMBER_PATH, changed)
        self.assertNotIn(supplement.SUPPLEMENT, changed)
        self.assertEqual((projected / supplement.SUPPLEMENT).read_bytes(), self.packet_path.read_bytes())
        # Old project pointers are not opened: only projected relative manifest/material are read.
        self.material.unlink()
        self.packet_path.unlink()
        self.assertTrue(supplement.verify_natural_current(projected)['self_contained'])
        argv = [sys.executable, '-B', '-c', 'import json; from pathlib import Path; from skill_material_ownership_supplement import verify_natural_current; print(json.dumps(verify_natural_current(Path.cwd())))']
        env = dict(os.environ, PYTHONPATH=str(projected / 'scripts'))
        process = subprocess.run(argv, cwd=projected, env=env, capture_output=True)
        logroot = Path(os.environ.get('SUPPLEMENT_TEST_LOG_ROOT', str(self.project / 'logs')))
        logroot.mkdir(parents=True, exist_ok=True)
        (logroot / 'current-relocated.stdout.txt').write_bytes(process.stdout)
        (logroot / 'current-relocated.stderr.txt').write_bytes(process.stderr)
        (logroot / 'current-relocated.process.json').write_text(json.dumps({'argv': argv, 'cwd': str(projected), 'exit_code': process.returncode, 'PYTHONPATH': env['PYTHONPATH']}))
        self.assertEqual(process.returncode, 0, process.stderr.decode())
        self.assertTrue(json.loads(process.stdout)['self_contained'])
    def test_existing_brand_transform_is_truthfully_distinct(self):
        raw = b'SHENLAN\nSynthetic brand transform fixture only.\n'
        transformed = contract.scrub_package_brand_bytes(raw)
        self.assertNotEqual(source.sha(raw), source.sha(transformed))
        self.assertIn(b'PAIHANG', transformed)

if __name__ == '__main__': unittest.main()
