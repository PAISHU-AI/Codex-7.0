from __future__ import annotations

import json
import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock
from pathlib import Path

from scripts import build_markdown_first_refresh_candidate as candidate
from scripts import build_knowledge_refresh_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator


class CandidateBuilderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / "knowledge-retrieval"
        self.root.mkdir()
        (self.root / ".paishu-knowledge-root.json").write_text(json.dumps({"schema_version": "paishu/local-knowledge-root-v1", "id": "test", "metadata_globs": ["**/metadata.yml"], "exclude_globs": [], "vector_projections": []}), encoding="utf-8")

    def tearDown(self) -> None: self.temp.cleanup()

    def asset(self, name="02_SOP/example", *, source=True, extra_kb=False, self_ref=False):
        asset = self.root / name; (asset / "kb").mkdir(parents=True)
        if source:
            (asset / "source" / "nested").mkdir(parents=True); (asset / "source" / "nested" / "evidence.txt").write_bytes(b"source-bytes\x00\xff")
        (asset / "kb" / "one.md").write_text("# Legacy\n\nComplete legacy body.\n", encoding="utf-8")
        if extra_kb: (asset / "kb" / "bad.txt").write_text("no", encoding="utf-8")
        source_ref = "kb/one.md" if self_ref else "source/nested/evidence.txt"
        (asset / "metadata.yml").write_text(f"id: example\ntitle: Example\nowner: Owner\naccess_tier: internal\nlast_verified_at: '2020-01-01'\nlast_reviewed: '2020-01-02'\nsource_ref: {source_ref}\n", encoding="utf-8")
        return asset

    def spec_for(self, asset: Path, *, target="60-AI能力层/65-AI工作流与智能体协作/example", source_fallback=False, filename="示例__20260917.md"):
        digest = candidate.legacy_tree_digest(asset, {asset})
        return {"schema_version": candidate.SPEC_SCHEMA, "mutation_authority": False, "batch_id": "PILOT-20260917-01", "assets": [{"legacy_asset": asset.relative_to(self.root).as_posix(), "expected_asset_tree_sha256": digest, "target_relative_path": target, "jd_area": "60-69", "jd_category": "65", "jd_entry": None, "mapping_status": "proposed_pending_owner", "allow_legacy_kb_as_source": source_fallback, "documents": [{"legacy_kb": "kb/one.md", "knowledge_id": "KB-CANDIDATE-EXAMPLE", "title": "示例", "filename": filename, "genre": "sop", "knowledge_types": ["action"], "tags": ["示例"], "review_due_at": "2026-09-17"}]}]}

    def run_build(self, spec, output="candidate"):
        spec_path = self.base / "spec.json"; spec_path.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        return candidate.build(self.root, spec_path, self.base / output, "2026-09-17")

    def run_main(self, argv):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return candidate.main(argv)

    def test_byte_identical_source_and_validator_receipt(self):
        asset = self.asset(); receipt = self.run_build(self.spec_for(asset)); out = self.base / "candidate"
        copied = next((out / "60-AI能力层/65-AI工作流与智能体协作/example/00_知识源文件_SOURCE").rglob("evidence.txt"))
        self.assertEqual(copied.read_bytes(), (asset / "source/nested/evidence.txt").read_bytes())
        self.assertEqual(receipt["source_hashes"][0]["sha256"], candidate.sha256_file(copied))
        errors, _ = validator.validate_asset(out / "60-AI能力层/65-AI工作流与智能体协作/example", out, __import__("datetime").date(2026, 9, 17)); self.assertEqual(errors, [])

    def test_deterministic_and_multi_document_indexes(self):
        asset = self.asset(); spec = self.spec_for(asset); second = dict(spec["assets"][0]["documents"][0]); second.update({"legacy_kb": "kb/two.md", "knowledge_id": "KB-CANDIDATE-TWO", "filename": "第二__20260917.md", "title": "第二"}); (asset / "kb/two.md").write_text("Second", encoding="utf-8"); spec["assets"][0]["expected_asset_tree_sha256"] = candidate.legacy_tree_digest(asset, {asset}); spec["assets"][0]["documents"].append(second)
        first = self.run_build(spec, "one"); second_receipt = self.run_build(spec, "two")
        self.assertEqual(first, second_receipt)
        index = (self.base / "one/60-AI能力层/65-AI工作流与智能体协作/example/20_治理索引_GOVERNANCE/VERSION_INDEX.md").read_text(encoding="utf-8")
        self.assertEqual(index.count("| true |"), 2)

    def test_refusals_and_prehash_drift_without_output(self):
        asset = self.asset(); spec = self.spec_for(asset)
        spec_path = self.base / "spec.json"; spec_path.write_text(json.dumps(spec), encoding="utf-8")
        with self.assertRaises(candidate.CandidateError): candidate.build(self.root, spec_path, self.root / "inside", "2026-09-17")
        (self.base / "exists").mkdir()
        with self.assertRaises(candidate.CandidateError): candidate.build(self.root, spec_path, self.base / "exists", "2026-09-17")
        (asset / "source/nested/evidence.txt").write_bytes(b"changed")
        with self.assertRaises(candidate.PrehashDrift): candidate.build(self.root, spec_path, self.base / "drift", "2026-09-17")
        self.assertFalse((self.base / "drift").exists())

    def test_filename_cross_asset_and_nonmarkdown_rejected(self):
        asset = self.asset(extra_kb=True); spec = self.spec_for(asset)
        with self.assertRaises(candidate.CandidateError): self.run_build(spec)
        asset = self.asset("02_SOP/two"); spec = self.spec_for(asset, filename="示例__r02__20260917.md")
        with self.assertRaises(candidate.CandidateError): self.run_build(spec)
        spec = self.spec_for(asset); spec["assets"][0]["documents"][0]["legacy_kb"] = "../example/kb/one.md"
        with self.assertRaises(candidate.CandidateError): self.run_build(spec)

    def test_no_source_fallback_stale_evidence_and_self_reference(self):
        asset = self.asset(source=False, self_ref=True); spec = self.spec_for(asset)
        with self.assertRaises(candidate.CandidateError): self.run_build(spec)
        spec["assets"][0]["allow_legacy_kb_as_source"] = True; self.run_build(spec)
        target = self.base / "candidate/60-AI能力层/65-AI工作流与智能体协作/example"
        governance = (target / "20_治理索引_GOVERNANCE/GOVERNANCE.md").read_text(encoding="utf-8")
        document = next((target / "10_知识文档_KB").glob("*.md")).read_text(encoding="utf-8")
        self.assertIn("legacy_knowledge_artifact", governance); self.assertIn("proposed_typed_relationship", governance)
        self.assertIn('last_verified_at: "2020-01-01"', document)

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks unsupported")
    def test_symlink_refusal(self):
        asset = self.asset(); spec = self.spec_for(asset); link = self.base / "linked-output"; os.symlink(self.base / "missing", link)
        spec_path = self.base / "spec.json"; spec_path.write_text(json.dumps(spec), encoding="utf-8")
        with self.assertRaises(candidate.CandidateError): candidate.build(self.root, spec_path, link, "2026-09-17")
        linked_spec = self.base / "linked-spec.json"; os.symlink(spec_path, linked_spec)
        with self.assertRaises(candidate.CandidateError): candidate.build(self.root, linked_spec, self.base / "elsewhere", "2026-09-17")
        linked_root = self.base / "linked-root"; os.symlink(self.root, linked_root)
        with self.assertRaises(candidate.CandidateError): candidate.build(linked_root, spec_path, self.base / "another", "2026-09-17")

    def test_filename_escape_sentinels_and_cli_exit_codes(self):
        asset = self.asset(); sentinel = self.base / "victim__20260917.md"; sentinel.write_bytes(b"sentinel")
        for name in (str(sentinel), "../../victim__20260917.md", "a/b__20260917.md"):
            spec = self.spec_for(asset, filename=name)
            with self.assertRaises(candidate.CandidateError): self.run_build(spec, "bad-" + str(len(name)))
            self.assertEqual(sentinel.read_bytes(), b"sentinel")
        spec = self.spec_for(asset); spec_path = self.base / "cli.json"; spec_path.write_text(json.dumps(spec), encoding="utf-8")
        self.assertEqual(self.run_main(["--root", str(self.root), "--spec", str(spec_path), "--output", str(self.base / "cli-ok"), "--business-date", "2026-09-17"]), 0)
        (self.base / "cli-fail").mkdir()
        self.assertEqual(self.run_main(["--root", str(self.root), "--spec", str(spec_path), "--output", str(self.base / "cli-fail"), "--business-date", "2026-09-17"]), 1)
        self.assertEqual(self.run_main([]), 2)

    def test_multi_source_owner_and_metadata_reference_rules(self):
        asset = self.asset("02_SOP/source/example"); (asset / "source" / "two.txt").write_text("two", encoding="utf-8")
        (asset / "kb" / "two.md").write_text("Two", encoding="utf-8")
        (asset / "metadata.yml").write_text("id: example\nowner:\n  - Owner A\n  - Owner B\naccess_tier: internal\nsource_ref: source/two.txt\n", encoding="utf-8")
        spec = self.spec_for(asset); second = dict(spec["assets"][0]["documents"][0]); second.update({"legacy_kb": "kb/two.md", "knowledge_id": "KB-CANDIDATE-TWO", "filename": "第二__20260917.md", "title": "第二"}); spec["assets"][0]["documents"].append(second); spec["assets"][0]["expected_asset_tree_sha256"] = candidate.legacy_tree_digest(asset, {asset})
        self.run_build(spec); target = self.base / "candidate/60-AI能力层/65-AI工作流与智能体协作/example"
        doc = (target / "10_知识文档_KB/示例__20260917.md").read_text(encoding="utf-8")
        source_index = (target / "20_治理索引_GOVERNANCE/SOURCE_INDEX.md").read_text(encoding="utf-8")
        self.assertIn('owner: "Owner A, Owner B"', doc); self.assertIn("two.txt", doc); self.assertEqual(source_index.count("KB-CANDIDATE-EXAMPLE, KB-CANDIDATE-TWO"), 2)
        (asset / "metadata.yml").write_text("id: example\nsource_ref: ../other/source/x.txt\n", encoding="utf-8")
        spec["assets"][0]["expected_asset_tree_sha256"] = candidate.legacy_tree_digest(asset, {asset})
        with self.assertRaises(candidate.CandidateError): self.run_build(spec, "cross")
        (asset / "metadata.yml").write_text(f"id: example\nsource_ref: {self.root / '02_SOP/other/source/x.txt'}\n", encoding="utf-8")
        spec["assets"][0]["expected_asset_tree_sha256"] = candidate.legacy_tree_digest(asset, {asset})
        with self.assertRaises(candidate.CandidateError): self.run_build(spec, "absolute-cross")

    def test_drift_race_output_race_and_failure_cleanup(self):
        asset = self.asset(); spec = self.spec_for(asset); spec_path = self.base / "race.json"; spec_path.write_text(json.dumps(spec), encoding="utf-8")
        original_validate = candidate.validate_candidate
        def mutate_then_validate(temp, day):
            (asset / "source/nested/evidence.txt").write_bytes(b"race")
            return original_validate(temp, day)
        with mock.patch.object(candidate, "validate_candidate", side_effect=mutate_then_validate):
            self.assertEqual(self.run_main(["--root", str(self.root), "--spec", str(spec_path), "--output", str(self.base / "drift-race"), "--business-date", "2026-09-17"]), 3)
        self.assertFalse((self.base / "drift-race").exists())
        asset = self.asset("02_SOP/race"); spec = self.spec_for(asset); spec_path.write_text(json.dumps(spec), encoding="utf-8"); out = self.base / "concurrent"
        original_commit = candidate.atomic_commit_no_replace
        calls = []
        def concurrent(temp, output):
            calls.append((temp, output))
            output.mkdir(); (output / "user.txt").write_text("user", encoding="utf-8")
            return original_commit(temp, output)
        with mock.patch.object(candidate, "atomic_commit_no_replace", side_effect=concurrent):
            self.assertEqual(self.run_main(["--root", str(self.root), "--spec", str(spec_path), "--output", str(out), "--business-date", "2026-09-17"]), 1)
        self.assertEqual(len(calls), 1)
        self.assertEqual((out / "user.txt").read_text(encoding="utf-8"), "user")
        self.assertFalse(list(self.base.glob("concurrent.candidate-*")))

    def test_unknown_verification_and_source_kb_symlinks_are_refused(self):
        asset = self.asset(); (asset / "metadata.yml").write_text("id: example\nlast_verified_at: unknown\nsource_ref: source/nested/evidence.txt\n", encoding="utf-8")
        spec = self.spec_for(asset); spec["assets"][0]["expected_asset_tree_sha256"] = candidate.legacy_tree_digest(asset, {asset}); self.run_build(spec)
        doc = next((self.base / "candidate/60-AI能力层/65-AI工作流与智能体协作/example/10_知识文档_KB").glob("*.md")).read_text(encoding="utf-8")
        self.assertIn("last_verified_at: null", doc)
        asset = self.asset("02_SOP/linked"); spec = self.spec_for(asset); link = asset / "source" / "linked.txt"; os.symlink(asset / "kb" / "one.md", link)
        with self.assertRaises(candidate.CandidateError): self.run_build(spec, "linked-source")

    def test_dot_segment_output_is_rejected_before_temporary_or_root_write(self):
        asset = self.asset(); spec = self.spec_for(asset); outside = self.base / "outside"; outside.mkdir()
        before = {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        escaping = Path("outside") / ".." / "knowledge-retrieval" / "candidate"
        with self.assertRaises(candidate.CandidateError): self.run_build(spec, escaping)
        after = {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertFalse(list(self.root.glob("candidate.candidate-*")))

    def test_real_source_keeps_kb_self_reference_as_governance_only(self):
        asset = self.asset()
        (asset / "metadata.yml").write_text(
            "id: example\nsource_ref:\n  - source/nested/evidence.txt\n  - ./kb/one.md\n",
            encoding="utf-8",
        )
        spec = self.spec_for(asset)
        spec["assets"][0]["expected_asset_tree_sha256"] = candidate.legacy_tree_digest(asset, {asset})
        self.run_build(spec)
        target = self.base / "candidate/60-AI能力层/65-AI工作流与智能体协作/example"
        copied = sorted(path.relative_to(target / "00_知识源文件_SOURCE").as_posix() for path in (target / "00_知识源文件_SOURCE").rglob("*") if path.is_file())
        governance = (target / "20_治理索引_GOVERNANCE/GOVERNANCE.md").read_text(encoding="utf-8")
        self.assertEqual(copied, ["SRC-20260917-001/nested/evidence.txt"])
        self.assertIn("proposed_typed_relationship", governance)
        self.assertIn("./kb/one.md", governance)
        self.assertNotIn("legacy_knowledge_artifact", governance)

    def test_filename_business_date_mismatch_creates_no_output(self):
        asset = self.asset()
        spec = self.spec_for(asset, filename="示例__20260918.md")
        with self.assertRaises(candidate.CandidateError):
            self.run_build(spec, "wrong-business-date")
        self.assertFalse((self.base / "wrong-business-date").exists())
        self.assertFalse(list(self.base.glob("wrong-business-date.candidate-*")))


if __name__ == "__main__": unittest.main()
