from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import plan_markdown_first_refresh_batches as planner


class BatchPlannerTests(unittest.TestCase):
    """Real candidate/validation/landing parsing with a synthetic W0 baseline."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / "knowledge"
        self.root.mkdir()
        self.mapping_path = self.base / "mapping.json"
        (self.root / ".paishu-knowledge-root.json").write_text(json.dumps({
            "schema_version": "paishu/local-knowledge-root-v1", "id": "fixture",
            "metadata_globs": ["**/metadata.yml"], "exclude_globs": [], "vector_projections": [],
        }), encoding="utf-8")
        self.mapping = {"schema_version": planner.SCHEMA, "business_date": "2026-09-17",
                        "mutation_authority": False, "ledger_digest": "sha256:" + "0" * 64,
                        "excluded_pilot_assets": sorted(planner.PILOTS), "assets": []}
        for i in range(88):
            name = f"02_SOP/fixture-{i:02d}"
            target = f"60-AI能力层/65-AI工作流与智能体协作/fixture-{i:02d}"
            asset = self.root / name
            (asset / "kb").mkdir(parents=True)
            (asset / "source").mkdir()
            (asset / "source/evidence.txt").write_text("Source " + str(i), encoding="utf-8")
            (asset / "kb/one.md").write_text("# Source body\n\nBody " + str(i), encoding="utf-8")
            (asset / "metadata.yml").write_text(
                f"id: fixture-{i}\nowner: Owner\ngenre: sop\naccess_tier: internal\nsource_ref: source/evidence.txt\n",
                encoding="utf-8")
            doc = {"legacy_kb_path": "kb/one.md",
                   "legacy_kb_sha256": planner.candidate.sha256_file(asset / "kb/one.md"),
                   "title": f"Document {i}", "final_knowledge_id": f"KB-65-FIXTURE-{i:02d}",
                   "final_filename": f"fixture-{i:02d}__20260917.md",
                   "target_document_path": target + f"/10_知识文档_KB/fixture-{i:02d}__20260917.md",
                   "jd_area": "60-69", "jd_category": "65", "jd_entry": None,
                   "knowledge_types": ["action"], "tags": ["fixture"],
                   "review_due_at": "2026-09-17", "disposition": "migrate"}
            self.mapping["assets"].append({"legacy_path": name,
                "legacy_tree_sha256": planner.candidate.legacy_tree_digest(asset, {asset}),
                "target_asset_path": target, "complexity": "A" if i < 6 else "B" if i == 6 else "C",
                "disposition": "migrate", "merge_target": None,
                "jd_area": "60-69", "jd_category": "65", "jd_entry": None, "documents": [doc]})
        for name in planner.PILOTS:
            asset = self.root / name
            asset.mkdir(parents=True)
            (asset / "metadata.yml").write_text("id: pilot\n", encoding="utf-8")
        self.persist()
        self.ledger_patch = mock.patch.object(planner.ledger, "build_ledger", side_effect=self.fixture_ledger)
        self.ledger_patch.start()

    def tearDown(self):
        self.ledger_patch.stop()
        self.temp.cleanup()

    def persist(self):
        self.mapping["summary"] = planner.mapping_summary(self.mapping["assets"])
        self.mapping_path.write_text(json.dumps(self.mapping, ensure_ascii=False), encoding="utf-8")

    def fixture_ledger(self, root, business_date):
        assets = []
        roots = {p.parent for p in root.rglob("metadata.yml")}
        for mapped in self.mapping["assets"]:
            source = root / mapped["legacy_path"]
            files, _, _ = planner.ledger.asset_files(source, roots)
            assets.append({"asset_path": mapped["legacy_path"], "files": files,
                "asset_tree_sha256": planner.ledger.tree_hash(files),
                "complexity": {"class": {"A": "A_simple", "B": "B_standard", "C": "C_exception"}[mapped["complexity"]]},
                "counts": {"source_files": sum(r["role"] == "source" for r in files)}})
        assets += [{"asset_path": name} for name in planner.PILOTS]
        return {"schema_version": planner.ledger.SCHEMA, "business_date": business_date,
                "mutation_authority": False, "ledger_digest": "sha256:" + "1" * 64,
                "summary": dict(planner.BASELINE),
                "baseline": {"baseline_match": True, "baseline_drift": []}, "assets": assets}

    def run_build(self, output="batches", **kwargs):
        return planner.build(self.root, self.mapping_path, self.base / output, "2026-09-17",
                             accept_mapping=True, **kwargs)

    def test_grouping_one_five_multiple_and_filtering(self):
        for classes, size, sizes in [(('A',), 5, [5, 1]), (('B',), 1, [1]),
                                      (('A', 'B'), 5, [5, 2]), (('A',), 1, [1] * 6)]:
            with self.subTest(classes=classes, size=size):
                plan = planner.plan(self.root, self.mapping, "2026-09-17", classes, size)
                self.assertEqual([len(b['assets']) for b in plan['batches']], sizes)
                names = [a['legacy_asset'] for b in plan['batches'] for a in b['assets']]
                self.assertEqual(names, sorted(names))

    def test_c_requires_exact_explicit_allowlist(self):
        c_path = self.mapping['assets'][7]['legacy_path']
        plan = planner.plan(self.root, self.mapping, '2026-09-17', ('C',), 5,
                            frozenset({c_path}))
        selected = [a['legacy_asset'] for batch in plan['batches'] for a in batch['assets']]
        self.assertEqual(selected, [c_path])
        self.assertEqual(plan['include_legacy'], [c_path])
        with self.assertRaisesRegex(planner.PlanError, 'explicit include-legacy'):
            planner.plan(self.root, self.mapping, '2026-09-17', ('C',), 5)
        with self.assertRaisesRegex(planner.PlanError, 'unknown, non-C or non-migrate'):
            planner.plan(self.root, self.mapping, '2026-09-17', ('C',), 5,
                         frozenset({'02_SOP/not-present'}))

    def test_build_ids_digests_validation_determinism_and_no_root_write(self):
        before = planner.landing.tree_digest(self.root)
        first = self.run_build("first")
        second = self.run_build("second")
        self.assertEqual(first, second)
        self.assertEqual(planner.landing.tree_digest(self.base / "first"),
                         planner.landing.tree_digest(self.base / "second"))
        self.assertEqual(before, planner.landing.tree_digest(self.root))
        self.assertTrue(first['ledger_binding']['digest_changed'])
        self.assertEqual(first['ledger_binding']['mapping_ledger_digest'], self.mapping['ledger_digest'])
        for batch in first['batches']:
            folder = self.base / 'first' / batch['directory']
            spec = json.loads((folder / 'landing-spec.json').read_text())
            self.assertEqual(spec['expected_ledger_digest'], 'sha256:' + '1' * 64)
            self.assertEqual(spec['expected_candidate_tree_sha256'], planner.landing.tree_digest(folder / 'candidate'))
            self.assertEqual(spec['expected_candidate_file_count'], len(planner.landing.file_rows(folder / 'candidate')))
            self.assertTrue(json.loads((folder / 'receipt.json').read_text())['validation']['ok'])
            planner.landing.read_spec_snapshot(folder / 'landing-spec.json', spec['authorization_id'])
            for target in spec['targets']:
                for old, new in target['id_map'].items():
                    self.assertEqual(old, 'KB-CANDIDATE-' + new[3:])
            for file in folder.rglob('*'):
                if file.is_file():
                    self.assertNotIn(str(self.base), file.read_text())

    def test_mapping_validation(self):
        mutations = [lambda m: m.update(schema_version='wrong'),
                     lambda m: m.update(mutation_authority=True),
                     lambda m: m.update(business_date='2026-09-18'),
                     lambda m: m['assets'].pop(),
                     lambda m: m['summary'].update(documents=0),
                     lambda m: m['assets'][1].update(legacy_path=m['assets'][0]['legacy_path']),
                     lambda m: m.update(excluded_pilot_assets=[]),
                     lambda m: m['assets'][1]['documents'][0].update(final_knowledge_id=m['assets'][0]['documents'][0]['final_knowledge_id']),
                     lambda m: m['assets'][0]['documents'][0].update(target_document_path='elsewhere/x.md')]
        for mutate in mutations:
            data = copy.deepcopy(self.mapping)
            mutate(data)
            with self.subTest(mutate=mutate), self.assertRaises((planner.PlanError, planner.candidate.CandidateError)):
                planner.validate_mapping(data, '2026-09-17')

    def test_mapping_document_hash_drift_refused(self):
        self.mapping['assets'][0]['documents'][0]['legacy_kb_sha256'] = 'sha256:' + '9' * 64
        self.persist()
        with self.assertRaisesRegex(planner.PlanError, 'document digest'):
            self.run_build()
        self.assertFalse((self.base / 'batches').exists())

    def test_tree_drift_refused(self):
        (self.root / self.mapping['assets'][0]['legacy_path'] / 'kb/one.md').write_text('changed')
        with self.assertRaisesRegex(planner.PlanError, 'tree drift'):
            self.run_build()
        self.assertFalse((self.base / 'batches').exists())

    def test_baseline_and_asset_set_mismatch_refused(self):
        current = self.fixture_ledger(self.root, '2026-09-17')
        for change in ('baseline', 'set'):
            bad = copy.deepcopy(current)
            if change == 'baseline':
                bad['summary']['source_files'] = 259
            else:
                bad['assets'].pop()
            with mock.patch.object(planner.ledger, 'build_ledger', return_value=bad):
                with self.assertRaises(planner.PlanError):
                    self.run_build()

    def test_existing_target_and_existing_final_id_refused(self):
        path = self.root / self.mapping['assets'][0]['target_asset_path']
        path.mkdir(parents=True)
        with self.assertRaisesRegex(planner.PlanError, 'target already exists'):
            self.run_build()
        with mock.patch.object(planner, 'existing_ids', return_value={'KB-65-FIXTURE-06'}):
            with self.assertRaisesRegex(planner.PlanError, 'ID collision'):
                self.run_build(classes=('B',))

    def test_nonmigrate_excluded_merge_target_refused(self):
        self.mapping['assets'][0]['disposition'] = 'merge'
        self.mapping['assets'][1]['disposition'] = 'source_only'
        self.persist()
        plan = planner.plan(self.root, self.mapping, '2026-09-17')
        selected = [a['legacy_asset'] for b in plan['batches'] for a in b['assets']]
        self.assertEqual(len(selected), 5)
        self.assertNotIn(self.mapping['assets'][0]['legacy_path'], selected)
        self.assertNotIn(self.mapping['assets'][1]['legacy_path'], selected)
        self.mapping['assets'][2]['merge_target'] = 'other'
        self.persist()
        with self.assertRaisesRegex(planner.PlanError, 'merge targets'):
            self.run_build()

    def test_missing_or_unsupported_documents(self):
        self.mapping['assets'][0]['documents'] = []
        self.persist()
        with self.assertRaisesRegex(planner.PlanError, 'no documents'):
            self.run_build()

    def test_document_subset_nonmarkdown_and_uppercase_extension(self):
        mapped = self.mapping['assets'][0]
        asset = self.root / mapped['legacy_path']
        original = asset / 'kb/one.md'
        renamed = asset / 'kb/one.MD'
        original.rename(renamed)
        mapped['documents'][0]['legacy_kb_path'] = 'kb/one.MD'
        mapped['legacy_tree_sha256'] = planner.candidate.legacy_tree_digest(asset, {asset})
        self.persist()
        self.assertEqual(planner.plan(self.root, self.mapping, '2026-09-17')['asset_count'], 7)
        (asset / 'kb/unmapped.txt').write_text('unsupported')
        mapped['legacy_tree_sha256'] = planner.candidate.legacy_tree_digest(asset, {asset})
        self.persist()
        with self.assertRaisesRegex(planner.PlanError, 'missing or unsupported documents'):
            self.run_build()

    def test_shared_nested_targets_and_nonmigrate_document_refused(self):
        for target in (self.mapping['assets'][0]['target_asset_path'],
                       self.mapping['assets'][0]['target_asset_path'] + '/nested'):
            second = self.mapping['assets'][1]
            second['target_asset_path'] = target
            second['documents'][0]['target_document_path'] = target + '/10_知识文档_KB/' + second['documents'][0]['final_filename']
            self.persist()
            with self.assertRaisesRegex(planner.PlanError, 'nested/shared'):
                self.run_build()
        self.mapping['assets'][0]['documents'][0]['disposition'] = 'source_only'
        self.persist()
        with self.assertRaisesRegex(planner.PlanError, 'non-migrate document'):
            self.run_build()

    def assert_legacy_overlap_refused(self, target):
        mapped = self.mapping['assets'][0]
        mapped['target_asset_path'] = target
        mapped['documents'][0]['target_document_path'] = (
            target + '/10_知识文档_KB/' + mapped['documents'][0]['final_filename'])
        self.persist()
        before = planner.landing.tree_digest(self.root)
        with mock.patch.object(planner.candidate, 'build') as build:
            with self.assertRaisesRegex(planner.PlanError, 'target overlaps a legacy asset'):
                self.run_build()
            build.assert_not_called()
        self.assertFalse((self.base / 'batches').exists())
        self.assertEqual(list(self.base.glob('.batches.planning-*')), [])
        self.assertEqual(before, planner.landing.tree_digest(self.root))

    def test_target_inside_own_legacy_root_refused(self):
        self.assert_legacy_overlap_refused(self.mapping['assets'][0]['legacy_path'] + '/new-target')

    def test_target_inside_unselected_legacy_root_refused(self):
        self.assertEqual(self.mapping['assets'][87]['complexity'], 'C')
        self.assert_legacy_overlap_refused(self.mapping['assets'][87]['legacy_path'] + '/new-target')

    def test_target_inside_pilot_legacy_root_refused(self):
        self.assert_legacy_overlap_refused(sorted(planner.PILOTS)[0] + '/new-target')

    def test_target_containing_legacy_roots_refused(self):
        self.assert_legacy_overlap_refused('02_SOP')

    def test_no_source_fallback_only_when_source_absent(self):
        mapped = self.mapping['assets'][6]
        source = self.root / mapped['legacy_path']
        (source / 'source/evidence.txt').unlink()
        (source / 'metadata.yml').write_text('id: fixture-6\nowner: Owner\nsource_ref: kb/one.md\n')
        mapped['legacy_tree_sha256'] = planner.candidate.legacy_tree_digest(source, {source})
        self.persist()
        plan = planner.plan(self.root, self.mapping, '2026-09-17')
        flags = {a['legacy_asset']: a['allow_legacy_kb_as_source'] for b in plan['batches'] for a in b['assets']}
        self.assertTrue(flags[mapped['legacy_path']])
        self.assertFalse(flags[self.mapping['assets'][0]['legacy_path']])

    def test_mapping_change_during_build_refused_and_cleaned(self):
        original = planner.candidate.build
        def mutate_mapping(*args):
            result = original(*args)
            self.mapping_path.write_text(self.mapping_path.read_text() + ' ')
            return result
        with mock.patch.object(planner.candidate, 'build', side_effect=mutate_mapping):
            with self.assertRaises(planner.candidate.CandidateError):
                self.run_build(classes=('B',))
        self.assertFalse((self.base / 'batches').exists())
        self.assertEqual(list(self.base.glob('.batches.planning-*')), [])

    def test_current_ledger_change_during_build_refused(self):
        original = planner.candidate.build
        current = self.fixture_ledger(self.root, '2026-09-17')
        def change_digest(*args):
            result = original(*args)
            current['ledger_digest'] = 'sha256:' + '2' * 64
            return result
        with mock.patch.object(planner.ledger, 'build_ledger', side_effect=lambda *args: copy.deepcopy(current)):
            with mock.patch.object(planner.candidate, 'build', side_effect=change_digest):
                with self.assertRaisesRegex(planner.PlanError, 'changed during'):
                    self.run_build(classes=('B',))
        self.assertFalse((self.base / 'batches').exists())

    def test_invalid_class_batch_size_and_candidate_validation_failure(self):
        for classes, size in [(('D',), 5), (('A', 'A'), 5), ((), 5), (('A',), 0), (('A',), 6)]:
            with self.assertRaises(planner.PlanError):
                planner.plan(self.root, self.mapping, '2026-09-17', classes, size)
        with mock.patch.object(planner.candidate, 'validate_candidate', side_effect=planner.candidate.CandidateError('validation failed')):
            with self.assertRaisesRegex(planner.candidate.CandidateError, 'validation failed'):
                self.run_build(classes=('B',))
        self.assertFalse((self.base / 'batches').exists())
        self.assertEqual(list(self.base.glob('.batches.planning-*')), [])

    def test_output_existing_overlap_symlink_traversal(self):
        (self.base / 'exists').mkdir()
        link = self.base / 'linked'
        link.symlink_to(self.base / 'absent')
        for out in (self.base / 'exists', self.root / 'inside', link, self.base / 'a/../escape'):
            with self.subTest(out=out), self.assertRaises((planner.PlanError, planner.candidate.CandidateError)):
                planner.build(self.root, self.mapping_path, out, '2026-09-17', accept_mapping=True)
        other = self.base / 'other'
        other.mkdir()
        (other / '.paishu-knowledge-root.json').write_text('{}')
        with self.assertRaisesRegex(planner.PlanError, 'registered knowledge root'):
            planner.output_path(other / 'out', self.root)

    def test_builder_failure_cleanup(self):
        before = planner.landing.tree_digest(self.root)
        real_build = planner.candidate.build
        calls = []
        def fail_second(*args):
            calls.append(args)
            if len(calls) == 2:
                raise planner.candidate.CandidateError('injected failure')
            return real_build(*args)
        with mock.patch.object(planner.candidate, 'build', side_effect=fail_second):
            with self.assertRaisesRegex(planner.candidate.CandidateError, 'injected'):
                self.run_build()
        self.assertFalse((self.base / 'batches').exists())
        self.assertEqual(list(self.base.glob('.batches.planning-*')), [])
        self.assertEqual(before, planner.landing.tree_digest(self.root))

    def test_cli_defaults_to_no_write_summary(self):
        args = ['--root', str(self.root), '--mapping', str(self.mapping_path), '--output',
                str(self.base / 'plan-only'), '--business-date', '2026-09-17']
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(io.StringIO()):
            self.assertEqual(planner.main(args), 2)
        self.assertFalse(json.loads(output.getvalue())['writes_performed'])
        self.assertFalse((self.base / 'plan-only').exists())
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(planner.main(args + ['--accept-mapping']), 0)
        self.assertTrue((self.base / 'plan-only/manifest.json').is_file())


if __name__ == '__main__':
    unittest.main()
