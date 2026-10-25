import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

WORKSPACE = next(p for p in Path(__file__).resolve().parents if (p / 'scripts/rights_source_selection.py').is_file())
SCRIPTS = WORKSPACE / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import rights_source_selection as source
import skill_ownership_declarations as ownership
spec = importlib.util.spec_from_file_location('candidate_source_review', SCRIPTS / 'generate_skill_source_review.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class OwnershipTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='paishu-owner-synthetic-')
        self.project = Path(self.tmp.name).resolve()
        self.skill = self.project / 'portable-runtime/.codex/skills/example'
        self.skill.mkdir(parents=True)
        (self.skill / 'SKILL.md').write_text('---\nname: example\nlicense: PAISHU-Proprietary\n---\nSynthetic user-supplied method.\n')
        self.review_path = self.project / source.REVIEW
        self.review_path.parent.mkdir(parents=True)
        self.record = {'name': 'example', 'path': 'portable-runtime/.codex/skills/example', 'license': 'PAISHU-Proprietary', 'redistribution_status': 'manual-review-required', 'active_route': 'PAISHU Source Route'}
        self.baseline = {'active_route': 'PAISHU Source Route', 'record_count': 1, 'records': [self.record]}
        self.review_path.write_text(json.dumps(self.baseline))
        declared = {'schema': 'paishu/root-direct-user-material-ownership-declaration-v1', 'holder_display_name': 'PAISHU', 'ownership_basis': 'user_declaration', 'existing_third_party_copyright_license_NOTICE_preserved': True, 'MIT_selected_automatically_by_this_declaration': False, 'independent_historical_authorship_proven': False, 'declaration': 'Synthetic fixture; no actual ownership fact.'}
        declared_raw = json.dumps(declared)
        self.review = {'frontmatter_provenance_fields': [], 'existing_attribution': None, 'actual_thirdparty_marker': None, 'prior_accepted_summary': '', 'held_body_not_read': False}
        material_hash = source.sha((self.skill / 'SKILL.md').read_bytes())
        evidence = {'declaration_id': 'synthetic-user-declaration', 'declaration_raw_sha256': source.sha(declared_raw.encode()), 'provided_material': [{'record_name': 'example', 'source_id': 'synthetic-user-fixture'}], 'source_absence_review_inline': self.review, 'source_absence_review_inline_sha256': source.sha(source.packed(self.review)), 'source_absence_review_receipt_sha256': 'synthetic-full-review-receipt-citation', 'material_sha256': material_hash, 'scope': {'path': self.record['path'] + '/SKILL.md', 'sha256': material_hash, 'scope': ownership.SCOPE_DESCRIPTION}}
        self.row = {'name': 'example', 'path': self.record['path'], 'rights_holder': 'PAISHU', 'ownership_basis': 'user_declaration', 'ownership_review_status': 'reviewed_user_declaration', 'independent_historical_authorship': False, 'third_party_rights_granted': False, 'ownership_evidence': evidence, 'retained_license': {'declaration': 'PAISHU-Proprietary', 'files': [], 'no_license_conversion': True}, 'excluded_scope': ['fonts', 'vendor', 'data', 'third-party passages'], 'whole_package_rights_closed': False, 'redistribution_grant_created': False}
        self.packet = {'schema_version': 'paishu/skill-ownership-declarations-v1', 'baseline_review_sha256': source.sha(self.review_path.read_bytes()), 'baseline_records_sha256': source.sha(source.packed([self.record])), 'declaration_receipt': {'raw_utf8': declared_raw, 'raw_sha256': source.sha(declared_raw.encode()), 'payload': declared}, 'mutation_authority': False, 'ownership_reviews': [self.row]}
        self.packet_path = self.review_path.parent / 'skill-ownership-declarations.json'
        self.original_project, self.original_out = generator.PROJECT, generator.OUT
        generator.PROJECT, generator.OUT = self.project, self.review_path.parent

    def tearDown(self):
        generator.PROJECT, generator.OUT = self.original_project, self.original_out
        self.tmp.cleanup()

    def ref(self, path):
        return {'path': str(path), 'sha256': source.sha(path.read_bytes())}

    def load(self):
        self.packet_path.write_text(json.dumps(self.packet))
        return ownership.load_ownership(self.project, self.packet_path)

    def change_review(self, field, value):
        self.row['ownership_evidence']['source_absence_review_inline'][field] = value
        self.row['ownership_evidence']['source_absence_review_inline_sha256'] = source.sha(source.packed(self.row['ownership_evidence']['source_absence_review_inline']))

    def test_declared_owner_separate_from_license(self):
        fields = self.load()['example']
        self.assertEqual(fields['rights_holder'], 'PAISHU')
        self.assertEqual(fields['ownership_basis'], 'user_declaration')
        self.assertFalse(fields['independent_historical_authorship'])
        self.assertFalse(fields['third_party_rights_granted'])
        self.assertNotIn('license', fields)
        self.assertNotIn('redistribution_status', fields)

    def test_missing_packet_preserves_legacy(self):
        self.assertEqual(ownership.load_ownership(self.project, self.packet_path), {})

    def test_user_provided_required(self):
        self.row['ownership_evidence']['provided_material'] = []
        with self.assertRaisesRegex(ValueError, 'missing_provided'): self.load()

    def test_known_upstream_rejected(self):
        self.change_review('frontmatter_provenance_fields', ['known upstream'])
        with self.assertRaisesRegex(ValueError, 'non_thirdparty_review_binding'): self.load()

    def test_fonts_vendor_data_notice_hold(self):
        for kind in ['font', 'vendor', 'data', 'copyright', 'NOTICE']:
            self.change_review('actual_thirdparty_marker', kind)
            with self.assertRaisesRegex(ValueError, 'source_or_third_party'): self.load()

    def test_provided_evidence_required(self):
        self.row['ownership_evidence']['provided_material'] = []
        with self.assertRaisesRegex(ValueError, 'missing_provided'): self.load()

    def test_empty_declaration_rejected(self):
        self.packet['declaration_receipt']['raw_utf8'] = '  '
        with self.assertRaisesRegex(ValueError, 'declaration_drift'): self.load()

    def test_source_drift_rejected(self):
        (self.skill / 'SKILL.md').write_text('drift')
        with self.assertRaisesRegex(ValueError, 'material_drift'): self.load()

    def test_baseline_status_drift_rejected(self):
        baseline = copy.deepcopy(self.baseline)
        baseline['records'][0]['redistribution_status'] = 'reviewed-license-and-attribution'
        self.review_path.write_text(json.dumps(baseline))
        with self.assertRaisesRegex(ValueError, 'baseline_records_drift'): self.load()

    def test_duplicate_rejected(self):
        self.packet['ownership_reviews'] *= 2
        with self.assertRaisesRegex(ValueError, 'duplicate_name'): self.load()

    def test_external_license_not_relabelled(self):
        self.row['retained_license']['declaration'] = 'MIT'
        with self.assertRaisesRegex(ValueError, 'license_conversion'): self.load()

    def test_overlay_survives_regeneration_without_old_review_bytes(self):
        fields = self.load()['example']
        new = copy.deepcopy(self.baseline)
        new['records'][0].update(fields)
        new['generated_at'] = 'new-candidate-time'
        self.review_path.write_text(json.dumps(new))
        self.assertEqual(self.load()['example'], fields)

    def test_closed_packet_rejects_mutation_field(self):
        self.packet['extra_permission'] = True
        with self.assertRaisesRegex(ValueError, 'fields'): self.load()

    def test_empty_attribution_not_green(self):
        references = self.skill / 'references'
        references.mkdir()
        (references / 'source-attribution.md').write_text(' \n')
        self.assertEqual(generator.attribution_evidence(self.skill), '')
        status = generator.review_status('MIT', 'LICENSE', '')
        self.assertEqual(status['redistribution_status'], 'license-recorded-review-before-sharing')

    def test_checker_compares_ownership_and_preserves_count(self):
        fields = self.load()['example']
        expected = dict(self.record, **fields)
        value = copy.deepcopy(self.baseline)
        value['records'] = [copy.deepcopy(expected)]
        self.review_path.write_text(json.dumps(value))
        result = generator.check_manifest([expected])
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['declared_owner_count'], 1)
        self.assertEqual(result['reviewed_license_attribution_count'], 0)
        value['records'][0]['rights_holder'] = 'Other'
        self.review_path.write_text(json.dumps(value))
        self.assertIn('record-mismatch:example:rights_holder', generator.check_manifest([expected])['errors'])

    def test_reviewed_count_does_not_count_unreviewed_basis(self):
        record = dict(self.record, ownership_basis='user_declaration', ownership_review_status='pending')
        value = copy.deepcopy(self.baseline)
        value['records'] = [record]
        self.review_path.write_text(json.dumps(value))
        self.assertEqual(generator.check_manifest([record])['declared_owner_count'], 0)

    def test_held_material_body_stays_blocked(self):
        self.change_review('held_body_not_read', True)
        with self.assertRaisesRegex(ValueError, 'source_or_third_party'): self.load()

    def test_existing_attribution_stays_preserved(self):
        self.change_review('existing_attribution', {'owner': 'Known other author'})
        with self.assertRaisesRegex(ValueError, 'fields'): self.load()

    def test_no_full_package_promotion(self):
        self.row['whole_package_rights_closed'] = True
        with self.assertRaisesRegex(ValueError, 'bundle_or_rights'): self.load()

    def test_scoped_material_cannot_expand_to_whole_tree(self):
        self.row['ownership_evidence']['scope']['path'] = self.row['path']
        with self.assertRaisesRegex(ValueError, 'material_scope'): self.load()

    def test_audit_citations_do_not_become_runtime_reads(self):
        self.row['ownership_evidence']['provided_material'][0]['path'] = '00_RUNTIME_GOVERNANCE/audits/absent-historical-citation.json'
        self.assertEqual(self.load()['example']['rights_holder'], 'PAISHU')

    def test_inline_review_digest_is_real(self):
        self.row['ownership_evidence']['source_absence_review_inline']['prior_accepted_summary'] = 'drift'
        with self.assertRaisesRegex(ValueError, 'inline_review_drift'): self.load()

    def test_current_direct_declaration_needs_no_old_intake(self):
        self.change_review('origin_counterevidence', [])
        self.row['ownership_evidence']['provided_material'] = [{'record_name': 'example', 'basis': 'current_direct_user_declaration', 'declaration_raw_sha256': self.packet['declaration_receipt']['raw_sha256']}]
        self.assertEqual(self.load()['example']['rights_holder'], 'PAISHU')

    def test_download_plugin_system_counterevidence_holds(self):
        for kind in ['download', 'plugin', 'system']:
            self.change_review('origin_counterevidence', [kind])
            with self.assertRaisesRegex(ValueError, 'origin_counterevidence'): self.load()

    def test_paishu_frontmatter_requires_exact_non_thirdparty_review(self):
        fields = [{'field': 'author', 'value': 'PAISHU'}, {'field': 'license', 'value': 'PAISHU-Proprietary'}]
        self.change_review('frontmatter_provenance_fields', fields)
        self.change_review('reviewed_non_thirdparty_fields', [dict(x, review_basis='PAISHU_self_attribution') for x in fields])
        self.assertEqual(self.load()['example']['rights_holder'], 'PAISHU')
        self.change_review('frontmatter_provenance_fields', [{'field': 'author', 'value': 'Other'}])
        with self.assertRaisesRegex(ValueError, 'review_binding'): self.load()

    def test_generic_api_standards_are_not_automatically_upstream_rights(self):
        fields = [{'field': 'source_attribution', 'value': 'API standard reference'}]
        self.change_review('frontmatter_provenance_fields', fields)
        self.change_review('reviewed_non_thirdparty_fields', [dict(fields[0], review_basis='API_or_standard_reference')])
        self.assertEqual(self.load()['example']['ownership_review_status'], 'reviewed_user_declaration')

    def test_existing_paishu_attribution_requires_exact_review(self):
        attribution = {'path': 'references/source-attribution.md', 'declared_holder': 'PAISHU'}
        self.change_review('existing_attribution', attribution)
        self.change_review('existing_PAISHU_attribution', {'evidence': attribution, 'rights_holder': 'PAISHU', 'review_basis': 'PAISHU_self_attribution'})
        self.assertEqual(self.load()['example']['rights_holder'], 'PAISHU')

    def test_adapted_known_source_remains_hold(self):
        self.change_review('actual_thirdparty_marker', {'source': 'adapted from known author'})
        with self.assertRaisesRegex(ValueError, 'source_or_third_party'): self.load()

    def test_direct_declaration_missing_origin_review_rejected(self):
        self.row['ownership_evidence']['provided_material'] = [{'record_name': 'example', 'basis': 'current_direct_user_declaration', 'declaration_raw_sha256': self.packet['declaration_receipt']['raw_sha256']}]
        with self.assertRaisesRegex(ValueError, 'direct_origin_review_missing'): self.load()




class LicenseSuccessorTests(unittest.TestCase):
    """Synthetic bounded license transitions; never real ownership grants."""
    load = OwnershipTests.load

    def setUp(self):
        OwnershipTests.setUp(self)
        self.original_skills, self.original_index = generator.PORTABLE_SKILLS, generator.INDEX
        generator.PORTABLE_SKILLS = self.skill.parent
        generator.INDEX = self.project / 'synthetic-missing-index.md'
        self.before = [copy.deepcopy(self.record)]
        self.transitions = []
        terms = (WORKSPACE / 'portable-runtime/.codex/skills/doubt-driven-development/LICENSE').read_bytes()
        for name in sorted(ownership.LICENSE_SUCCESSOR_NAMES):
            root = self.skill.parent / name
            root.mkdir()
            (root / 'SKILL.md').write_text('---\nname: ' + name + '\n---\nSynthetic third-party fixture, exclusively testing metadata.\n')
            (root / 'LICENSE').write_bytes(terms)
            before = {'name': name, 'path': str(root.relative_to(self.project)), 'license': '', 'license_evidence': '', 'redistribution_status': 'manual-review-required', 'source_review': 'synthetic-only'}
            after = dict(before, license='MIT', license_evidence=before['path'] + '/LICENSE', redistribution_status='license-recorded-review-before-sharing')
            self.before.append(before)
            self.transitions.append({'name': name, 'before': copy.deepcopy(before), 'after': after, 'license_file': {'path': after['license_evidence'], 'sha256': source.sha(terms)}})
        self.current = [copy.deepcopy(self.record)] + [copy.deepcopy(t['after']) for t in self.transitions]
        self.packet.update(schema_version='paishu/skill-ownership-declarations-v2', baseline_records_sha256=source.sha(source.packed(self.before)))
        self.packet['license_review_successor'] = {'schema_version': 'paishu/ownership-license-review-successor-v1', 'current_records_sha256': source.sha(source.packed(self.current)), 'record_transitions': self.transitions, 'source_review_authority_sha256': 'a196d1b547c8dc972e471144675cda65961ee1b63c6d8f59c7f290629b657113', 'scope': 'Addy3-license-metadata-only', 'ownership_reviews_changed': False, 'third_party_rights_granted': False}
        self.sync_review()

    def tearDown(self):
        generator.PORTABLE_SKILLS, generator.INDEX = self.original_skills, self.original_index
        OwnershipTests.tearDown(self)

    def sync_review(self):
        self.review_path.write_text(json.dumps({'records': self.current}))
        self.packet['license_review_successor']['current_records_sha256'] = source.sha(source.packed(self.current))

    def test_v2_preserves_owner_and_historical_baseline(self):
        frozen = self.packet['baseline_records_sha256']
        result = self.load()
        self.assertEqual(set(result), {'example'})
        self.assertEqual(result['example']['rights_holder'], 'PAISHU')
        self.assertNotIn('license', result['example'])
        self.assertEqual(self.packet['baseline_records_sha256'], frozen)
        self.assertEqual(self.row['retained_license']['declaration'], 'PAISHU-Proprietary')

    def test_v2_actual_generator_path_keeps_thirdparty_unowned(self):
        self.load()
        rows = {r['name']: r for r in generator.build_records()}
        self.assertEqual(rows['example']['ownership_review_status'], 'reviewed_user_declaration')
        for name in ownership.LICENSE_SUCCESSOR_NAMES:
            self.assertEqual(rows[name]['license'], 'MIT')
            self.assertEqual(rows[name]['redistribution_status'], 'license-recorded-review-before-sharing')
            self.assertNotIn('rights_holder', rows[name])

    def test_v1_still_rejects_current_license_drift(self):
        self.packet['schema_version'] = 'paishu/skill-ownership-declarations-v1'
        del self.packet['license_review_successor']
        with self.assertRaisesRegex(ValueError, 'baseline_records_drift'): self.load()

    def test_missing_transition_rejected(self):
        self.transitions.pop()
        with self.assertRaisesRegex(ValueError, 'transition_count'): self.load()

    def test_duplicate_transition_rejected(self):
        self.transitions[1] = copy.deepcopy(self.transitions[0])
        with self.assertRaisesRegex(ValueError, 'name_or_owner'): self.load()

    def test_thirdparty_cannot_enter_owner_set(self):
        extra = copy.deepcopy(self.row)
        extra['name'] = self.transitions[0]['name']
        self.packet['ownership_reviews'].append(extra)
        with self.assertRaisesRegex(ValueError, 'name_or_owner'): self.load()

    def test_unrelated_record_drift_cannot_hide_in_current_digest(self):
        self.current[0]['active_route'] = 'different route'
        self.sync_review()
        with self.assertRaisesRegex(ValueError, 'historical_drift'): self.load()

    def test_extra_changed_column_rejected(self):
        self.transitions[0]['after']['source_review'] = 'wrong scope'
        self.current[1]['source_review'] = 'wrong scope'
        self.sync_review()
        with self.assertRaisesRegex(ValueError, 'successor_columns'): self.load()

    def test_declared_owner_license_conversion_rejected(self):
        self.row['retained_license']['declaration'] = 'MIT'
        with self.assertRaisesRegex(ValueError, 'license_conversion'): self.load()

    def test_whole_grant_rejected(self):
        self.packet['license_review_successor']['third_party_rights_granted'] = True
        with self.assertRaisesRegex(ValueError, 'successor_scope'): self.load()

    def test_authority_binding_mismatch_rejected(self):
        self.packet['license_review_successor']['source_review_authority_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'authority_binding'): self.load()

    def test_actual_license_byte_drift_rejected(self):
        (self.project / self.transitions[0]['license_file']['path']).write_text('different bytes')
        with self.assertRaisesRegex(ValueError, 'license_bytes'): self.load()

    def test_unsafe_license_path_rejected_before_read(self):
        self.transitions[0]['license_file']['path'] = '../outside/LICENSE'
        with self.assertRaisesRegex(ValueError, 'license_binding'): self.load()

    def test_current_digest_mismatch_rejected(self):
        self.packet['license_review_successor']['current_records_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'current_drift'): self.load()


if __name__ == '__main__': unittest.main()
