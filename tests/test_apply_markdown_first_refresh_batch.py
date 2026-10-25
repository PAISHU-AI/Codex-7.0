from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from scripts import apply_markdown_first_refresh_batch as landing
from scripts import build_markdown_first_refresh_candidate as builder

DAY = "2026-10-03"
AUTH = "fixture-batch-authorization"
FROZEN_PILOT = {
    "scripts/apply_markdown_first_refresh_pilot.py": "f1cd53516669b71b6f3f8e464285694cced66f24632076ed94c01332a4847a84",
    "tests/test_apply_markdown_first_refresh_pilot.py": "060b713799d422a9df865c3b27d3722ead1c6bef8170fd81bc9eb363d7e7270d",
}


class BatchLandingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir="/private/tmp")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.fixture(3)

    def fixture(self, count, *, document_counts=None, extra_sources=0):
        self.work = self.base / ("fixture-" + str(len(list(self.base.iterdir()))))
        self.work.mkdir()
        self.root = self.work / "knowledge-retrieval"
        self.root.mkdir()
        self.candidates = self.work / "candidates"
        marker = {"schema_version": "paishu/local-knowledge-root-v1", "id": "test",
                  "metadata_globs": ["**/metadata.yml"], "exclude_globs": [], "vector_projections": []}
        (self.root / ".paishu-knowledge-root.json").write_text(json.dumps(marker), encoding="utf-8")
        self.rows = []
        candidate_spec = {"schema_version": builder.SPEC_SCHEMA, "mutation_authority": False,
                          "batch_id": "BATCH-FIXTURE", "assets": []}
        roots = set()
        for index in range(count):
            legacy, target = f"02_SOP/asset-{index}", f"50-方法论/51-方法/asset-{index}"
            ids = {f"KB-CANDIDATE-51-ASSET-{index}-DOC-{doc}": f"KB-51-ASSET-{index}-DOC-{doc}"
                   for doc in range((document_counts or [1] * count)[index])}
            self.rows.append((legacy, target, ids))
            asset = self.root / legacy
            roots.add(asset)
            (asset / "source").mkdir(parents=True)
            (asset / "source" / "source.md").write_text("original source " + str(index), encoding="utf-8")
            for number in range(extra_sources):
                (asset / "source" / f"data-{number}.bin").write_bytes(bytes([0, 255, index, number]))
            (asset / "kb").mkdir()
            documents = []
            for number, old in enumerate(ids):
                name = f"doc{number}.md"
                (asset / "kb" / name).write_text(f"# {old}\n\nExact ({old}) token.\n", encoding="utf-8")
                documents.append({"legacy_kb": "kb/" + name, "knowledge_id": old,
                                  "title": f"Doc {index}/{number}", "filename": f"文档{index}{number}__20261003.md",
                                  "genre": "sop", "knowledge_types": ["action"], "tags": [f"tag{index}{number}"],
                                  "review_due_at": DAY})
            (asset / "metadata.yml").write_text(
                "id: a\nowner: Owner\naccess_tier: internal\nsource_ref: source/source.md\n", encoding="utf-8")
            candidate_spec["assets"].append({
                "legacy_asset": legacy, "expected_asset_tree_sha256": "pending",
                "target_relative_path": target, "jd_area": "50-59", "jd_category": "51", "jd_entry": None,
                "mapping_status": "proposed_pending_owner", "allow_legacy_kb_as_source": False,
                "documents": documents,
            })
        for row in candidate_spec["assets"]:
            row["expected_asset_tree_sha256"] = builder.legacy_tree_digest(self.root / row["legacy_asset"], roots)
        candidate_spec_path = self.work / "candidate-spec.json"
        candidate_spec_path.write_text(json.dumps(candidate_spec, ensure_ascii=False), encoding="utf-8")
        builder.build(self.root, candidate_spec_path, self.candidates, DAY)
        self.spec = {
            "schema_version": landing.SPEC_SCHEMA, "authorization_class": "A2", "authorization_id": AUTH,
            "scope": landing.SCOPE, "business_date": DAY, "batch_id": "BATCH-FIXTURE",
            "expected_ledger_digest": landing.ledger_digest(self.root, DAY),
            "expected_candidate_tree_sha256": landing.tree_digest(self.candidates),
            "expected_candidate_file_count": len(landing.file_rows(self.candidates)),
            "targets": [{"legacy_asset": legacy, "expected_legacy_tree_sha256": builder.legacy_tree_digest(self.root / legacy, roots),
                         "candidate_relative_path": target, "target_relative_path": target, "id_map": ids}
                        for legacy, target, ids in self.rows],
        }
        self.spec_path = self.work / "landing-spec.json"
        self.write_spec()

    def write_spec(self):
        self.spec_path.write_text(json.dumps(self.spec, ensure_ascii=False), encoding="utf-8")

    def rebind_candidates(self):
        self.spec["expected_candidate_tree_sha256"] = landing.tree_digest(self.candidates)
        self.spec["expected_candidate_file_count"] = len(landing.file_rows(self.candidates))
        self.write_spec()

    def cli(self, *tail):
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
            code = landing.main(["--root", str(self.root), "--candidate-root", str(self.candidates),
                                 "--spec", str(self.spec_path), "--authorization-id", AUTH, *tail])
        return code, json.loads(out.getvalue()) if out.getvalue() else None

    def apply(self):
        return landing.apply(self.root, self.candidates, self.spec_path, AUTH)

    def state(self):
        return landing.root_state(self.root)

    def assert_no_staging(self):
        self.assertEqual(list(self.work.glob(".landing-*")), [])

    def test_one_and_five_target_success_variable_counts_and_source_parity(self):
        for count, document_counts, extra_sources in ((1, [1], 0), (5, [1, 2, 3, 1, 2], 2)):
            with self.subTest(target_count=count):
                self.fixture(count, document_counts=document_counts, extra_sources=extra_sources)
                before = self.state()
                candidate_hash = landing.tree_digest(self.candidates)
                result = self.apply()
                self.assertEqual(result["schema_version"], landing.RECEIPT_SCHEMA)
                self.assertEqual(result["target_count"], count)
                self.assertEqual(result["counts"]["assets"], count)
                self.assertEqual(result["counts"]["candidate_files"], self.spec["expected_candidate_file_count"])
                self.assertNotEqual(result["counts"]["candidate_files"], 27)
                self.assertEqual(result["counts"]["knowledge_documents"], sum(document_counts))
                self.assertEqual(result["counts"]["sources"], count * (1 + extra_sources))
                self.assertEqual(result["counts"]["indexes"], 4 * count)
                self.assertEqual(result["business_date"], DAY)
                self.assertTrue(result["registered_root_validation"]["ok"])
                self.assertEqual(result["prestates"]["root_files"], before["files"])
                after = self.state()
                self.assertEqual({k: after["files"].get(k) for k in before["files"]}, before["files"])
                self.assertEqual(landing.tree_digest(self.candidates), candidate_hash)
                for _, target, ids in self.rows:
                    source_before = landing.file_rows(self.candidates / target / landing.validator.SOURCE_DIR)
                    source_after = landing.file_rows(self.root / target / landing.validator.SOURCE_DIR)
                    self.assertEqual(source_before, source_after)
                    docs = list((self.root / target / landing.validator.KNOWLEDGE_DIR).glob("*.md"))
                    text = "\n".join(doc.read_text(encoding="utf-8") for doc in docs)
                    self.assertNotIn("KB-CANDIDATE-", text)
                    for old, new in ids.items():
                        self.assertIn(f"Exact ({new}) token.", text)
                    for doc in docs:
                        front = landing.validator.parse_frontmatter(doc)
                        self.assertEqual((front["status"], front["freshness_status"], front["last_verified_at"]),
                                         ("review", "pending_review", "null"))
                    gov = (self.root / target / landing.validator.GOVERNANCE_DIR / "GOVERNANCE.md").read_text()
                    self.assertIn("accepted_for_landing", gov)
                self.assertFalse(result["current_selection_changed"])
                self.assertFalse(result["vector_changed"])
                self.assertEqual(result["tool_vector_provider_runtime_writes"], "not_called")
                self.assert_no_staging()

    def test_deterministic_receipts_for_equivalent_fixtures(self):
        self.fixture(5, document_counts=[1, 1, 2, 2, 1], extra_sources=1)
        first = self.apply()
        self.fixture(5, document_counts=[1, 1, 2, 2, 1], extra_sources=1)
        self.assertEqual(first, self.apply())

    def test_rerun_and_existing_target_refused_without_changes(self):
        self.apply()
        before = self.state()
        self.assertEqual(self.cli("--apply")[0], 1)
        self.assertEqual(self.state(), before)
        self.fixture(1)
        target = self.root / self.rows[0][1]
        target.mkdir(parents=True)
        (target / "user.txt").write_text("keep")
        before = self.state()
        self.assertEqual(self.cli("--apply")[0], 1)
        self.assertEqual(self.state(), before)

    def test_missing_apply_and_invalid_specs_are_nonmutating(self):
        before = self.state()
        self.assertEqual(self.cli()[0], 2)
        self.assertEqual(self.cli("--apply", "--authorization-id", "other")[0], 1)
        mutations = [lambda spec: spec.update(unknown=True), lambda spec: spec.update(targets=[]),
                     lambda spec: spec.update(targets=spec["targets"] * 2),
                     lambda spec: spec.update(expected_candidate_file_count=True),
                     lambda spec: spec.update(business_date="2026-02-31"),
                     lambda spec: spec.update(business_date="20261003"),
                     lambda spec: spec.update(batch_id=""), lambda spec: spec.update(scope="other")]
        original = json.loads(json.dumps(self.spec))
        for mutate in mutations:
            self.spec = json.loads(json.dumps(original))
            mutate(self.spec)
            self.write_spec()
            self.assertEqual(self.cli("--apply")[0], 1)
        self.assertEqual(self.state(), before)
        self.assert_no_staging()

    def test_candidate_legacy_ledger_and_count_drift(self):
        cases = ("candidate", "legacy", "ledger", "count")
        for case in cases:
            with self.subTest(case=case):
                self.fixture(1)
                if case == "candidate":
                    (self.candidates / "RECEIPT.json").write_text("changed")
                elif case == "legacy":
                    (self.root / self.rows[0][0] / "kb/doc0.md").write_text("changed")
                elif case == "ledger":
                    self.spec["expected_ledger_digest"] = "sha256:" + "0" * 64
                    self.write_spec()
                else:
                    self.spec["expected_candidate_file_count"] += 1
                    self.write_spec()
                before = self.state()
                code, receipt = self.cli("--apply")
                self.assertEqual(code, 3)
                self.assertEqual(receipt["rollback_status"], "not_started")
                self.assertEqual(self.state(), before)

    def test_spec_drift_before_move_exit_three(self):
        before = self.state()
        with mock.patch.object(landing.candidate, "read_frozen", side_effect=landing.candidate.PrehashDrift("spec changed")):
            code, result = self.cli("--apply")
        self.assertEqual(code, 3)
        self.assertEqual(result["rollback_status"], "not_started")
        self.assertEqual(self.state(), before)
        self.assert_no_staging()

    def test_duplicate_nested_traversal_and_overlap_paths_refused(self):
        for value in ("../escape", "/absolute", "x//y", "x/./y", self.rows[0][1], self.rows[0][1] + "/nested",
                      self.rows[0][0] + "/nested"):
            with self.subTest(path=value):
                self.fixture(3)
                self.spec["targets"][1]["target_relative_path"] = value
                self.write_spec()
                before = self.state()
                self.assertEqual(self.cli("--apply")[0], 1)
                self.assertEqual(self.state(), before)
        inside = self.root / "inside"
        inside.mkdir()
        with self.assertRaises(landing.LandingError):
            landing.apply(self.root, inside, self.spec_path, AUTH)
        with self.assertRaises(landing.LandingError):
            landing.apply(self.root, self.root.parent, self.spec_path, AUTH)

    def test_symlinks_refused(self):
        outside = self.work / "outside"
        outside.mkdir()
        os.symlink(outside, self.candidates / "link")
        self.assertEqual(self.cli("--apply")[0], 1)
        self.fixture(1)
        os.symlink(outside, self.root / self.rows[0][1].split("/")[0])
        self.assertEqual(self.cli("--apply")[0], 3)
        self.assertEqual(list(outside.iterdir()), [])
        linked_spec = self.work / "linked.json"
        os.symlink(self.spec_path, linked_spec)
        with self.assertRaises(landing.LandingError):
            landing.apply(self.root, self.candidates, linked_spec, AUTH)

    def test_current_selection_refused_in_root_or_candidate(self):
        for location in ("root", "candidate"):
            self.fixture(1)
            base = self.root if location == "root" else self.candidates
            (base / "CURRENT_SELECTION.md").write_text("not authorized")
            before = self.state()
            self.assertEqual(self.cli("--apply")[0], 1)
            self.assertEqual(self.state(), before)

    def test_vector_provider_runtime_targets_refused(self):
        for target in ("vector-publish/asset", "provider/asset", ".codex/asset", "runtime/asset",
                       "CURRENT_SELECTION.md"):
            self.spec["targets"][0]["target_relative_path"] = target
            self.write_spec()
            before = self.state()
            self.assertEqual(self.cli("--apply")[0], 1)
            self.assertEqual(self.state(), before)
        config = {"vector_projections": [{"manifest": "projection.yml", "publish_root": "custom-publish"}]}
        for target in ("custom-publish/nested", "custom-publish", "projection.yml/nested"):
            with self.assertRaises(landing.LandingError):
                landing.require_landing_target(self.root, target, config)

    def test_candidate_mutation_during_staging_is_exit_three(self):
        real = landing.copy_asset
        before = self.state()
        mutated = False
        def mutate_after_copy(*args, **kwargs):
            nonlocal mutated
            result = real(*args, **kwargs)
            if not mutated:
                mutated = True
                (self.candidates / "RECEIPT.json").write_text("concurrent candidate change")
            return result
        with mock.patch.object(landing, "copy_asset", side_effect=mutate_after_copy):
            code, receipt = self.cli("--apply")
        self.assertEqual(code, 3)
        self.assertEqual(receipt["rollback_status"], "not_started")
        self.assertEqual(self.state(), before)
        self.assert_no_staging()

    def test_incomplete_extra_and_nonexact_id_maps_refused(self):
        self.fixture(1, document_counts=[2])
        self.spec["targets"][0]["id_map"].pop(next(iter(self.spec["targets"][0]["id_map"])))
        self.write_spec()
        self.assertEqual(self.cli("--apply")[0], 1)
        self.fixture(1)
        self.spec["targets"][0]["id_map"]["KB-CANDIDATE-EXTRA"] = "KB-EXTRA"
        self.write_spec()
        self.assertEqual(self.cli("--apply")[0], 1)
        self.fixture(1)
        doc = next((self.candidates / self.rows[0][1] / landing.validator.KNOWLEDGE_DIR).glob("*.md"))
        old = next(iter(self.rows[0][2]))
        doc.write_text(doc.read_text().replace(f"Exact ({old})", f"Exact ({old}-SUFFIX)"))
        self.rebind_candidates()
        self.assertEqual(self.cli("--apply")[0], 1)
        self.assert_no_staging()

    def test_review_pending_null_required(self):
        for old, new in (('status: "review"', 'status: "current"'),
                         ('freshness_status: "pending_review"', 'freshness_status: "current"'),
                         ("last_verified_at: null", "last_verified_at: 2026-10-03")):
            self.fixture(1)
            doc = next((self.candidates / self.rows[0][1] / landing.validator.KNOWLEDGE_DIR).glob("*.md"))
            original = doc.read_text()
            self.assertIn(old, original)
            doc.write_text(original.replace(old, new))
            self.rebind_candidates()
            self.assertEqual(self.cli("--apply")[0], 1)

    def test_entire_candidate_and_registered_root_are_validated(self):
        (self.candidates / "unexpected" / landing.validator.SOURCE_DIR).mkdir(parents=True)
        self.rebind_candidates()
        self.assertEqual(self.cli("--apply")[0], 1)
        self.fixture(1)
        (self.root / "invalid" / landing.validator.SOURCE_DIR).mkdir(parents=True)
        before = self.state()
        self.assertEqual(self.cli("--apply")[0], 1)
        self.assertEqual(self.state(), before)

    def test_second_and_last_move_failure_restore_exact_root(self):
        for fail_at in (2, 5):
            self.fixture(5)
            before = self.state()
            real, calls = landing.rename_exclusive, []
            def fail(src_fd, src, dst_fd, dst):
                calls.append(dst)
                if len(calls) == fail_at:
                    raise OSError("injected move failure")
                return real(src_fd, src, dst_fd, dst)
            with mock.patch.object(landing, "rename_exclusive", side_effect=fail):
                code, receipt = self.cli("--apply")
            self.assertEqual(code, 1)
            self.assertEqual(receipt["rollback_status"], "complete")
            self.assertEqual(receipt["remaining_landed_targets"], [])
            self.assertEqual(len(receipt["moved_targets"]), fail_at - 1)
            self.assertEqual(len(calls), 2 * fail_at - 1)
            self.assertEqual(receipt["target_count"], 5)
            self.assertEqual(self.state(), before)
            self.assert_no_staging()

    def test_postvalidation_and_delta_failure_roll_back(self):
        for failure in ("validation", "delta"):
            self.fixture(3)
            before = self.state()
            real = landing.validate_assets
            count = 0
            def fail_post(root, *args, **kwargs):
                nonlocal count
                if root == self.root:
                    count += 1
                    if count == 2:
                        raise landing.LandingError("registered root validation injected")
                return real(root, *args, **kwargs)
            patch = (mock.patch.object(landing, "validate_assets", side_effect=fail_post) if failure == "validation"
                     else mock.patch.object(landing, "check_delta", side_effect=landing.LandingError("delta injected")))
            with patch:
                code, receipt = self.cli("--apply")
            self.assertEqual(code, 1)
            self.assertEqual(receipt["rollback_status"], "complete")
            self.assertEqual(len(receipt["moved_targets"]), 3)
            self.assertIn("injected", receipt["primary_error"])
            self.assertEqual(self.state(), before)
            self.assert_no_staging()

    def test_leaf_race_preserves_concurrent_user_content_and_recovery(self):
        real = landing.rename_exclusive
        first = self.root / self.rows[0][1]
        sentinel = b"concurrent user\x00\xff"
        def race(src_fd, src, dst_fd, dst):
            os.mkdir(dst, dir_fd=dst_fd)
            fd = os.open(dst, os.O_RDONLY | landing.O_DIRECTORY | landing.O_NOFOLLOW, dir_fd=dst_fd)
            try:
                file_fd = os.open("user.bin", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd)
                with os.fdopen(file_fd, "wb") as stream:
                    stream.write(sentinel)
            finally:
                os.close(fd)
            return real(src_fd, src, dst_fd, dst)
        with mock.patch.object(landing, "rename_exclusive", side_effect=race) as mocked:
            code, receipt = self.cli("--apply")
        mocked.assert_called_once()
        self.assertEqual(code, 1)
        self.assertEqual((first / "user.bin").read_bytes(), sentinel)
        self.assertEqual({p.name for p in first.iterdir()}, {"user.bin"})
        self.assertEqual(receipt["primary_error"], "exclusive target appeared")
        self.assertEqual(receipt["moved_targets"], [])
        self.assertEqual(receipt["rollback_status"], "partial_preserved")
        self.assertTrue(Path(receipt["recovery_staging"]).is_dir())

    def test_ancestor_symlink_race_cannot_escape(self):
        real = landing.rename_exclusive
        outside = self.work / "outside"
        outside.mkdir()
        calls = 0
        def race(src_fd, src, dst_fd, dst):
            nonlocal calls
            calls += 1
            if calls == 1:
                parent = (self.root / self.rows[0][1]).parent
                os.rmdir(parent)
                os.symlink(outside, parent)
            return real(src_fd, src, dst_fd, dst)
        with mock.patch.object(landing, "rename_exclusive", side_effect=race):
            code, receipt = self.cli("--apply")
        self.assertEqual(code, 1)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertEqual(receipt["rollback_status"], "partial_preserved")

    def test_rollback_conflict_keeps_changed_landed_tree(self):
        for replace in (False, True):
            self.fixture(3)
            real, calls = landing.rename_exclusive, []
            first = self.root / self.rows[0][1]
            def conflict(src_fd, src, dst_fd, dst):
                calls.append(dst)
                if len(calls) == 2:
                    if replace:
                        shutil.rmtree(first)
                        first.mkdir()
                    (first / "user.txt").write_text("keep")
                    raise OSError("stop after concurrent write")
                return real(src_fd, src, dst_fd, dst)
            with mock.patch.object(landing, "rename_exclusive", side_effect=conflict):
                code, receipt = self.cli("--apply")
            self.assertEqual(code, 1)
            self.assertEqual(receipt["rollback_status"], "partial_preserved")
            self.assertEqual(receipt["remaining_landed_targets"], [self.rows[0][1]])
            self.assertEqual((first / "user.txt").read_text(), "keep")
            self.assertTrue(Path(receipt["recovery_staging"]).is_dir())
            self.assertEqual(receipt["schema_version"], landing.FAILURE_SCHEMA)

    def test_rollback_uses_held_stage_fds_when_path_reopen_would_fail(self):
        real, stage_opens = landing.os.open, 0
        def fail_open(path, flags, *args, **kwargs):
            nonlocal stage_opens
            if isinstance(path, Path) and path.name.startswith(".landing-") and flags & landing.O_DIRECTORY:
                stage_opens += 1
                if stage_opens == 2:
                    raise OSError("rollback stage open injected")
            return real(path, flags, *args, **kwargs)
        with mock.patch.object(landing.os, "open", side_effect=fail_open), mock.patch.object(
            landing, "check_delta", side_effect=landing.LandingError("postcheck injected")
        ):
            code, receipt = self.cli("--apply")
        self.assertEqual(code, 1)
        self.assertEqual(receipt["remaining_landed_targets"], [])
        self.assertEqual(receipt["rollback_status"], "complete")
        self.assertEqual(stage_opens, 1)
        self.assert_no_staging()

    def test_frozen_pilot_source_and_tests_unchanged(self):
        root = Path(__file__).resolve().parent.parent
        for relative, expected in FROZEN_PILOT.items():
            self.assertEqual(hashlib.sha256((root / relative).read_bytes()).hexdigest(), expected)

    def test_ignored_filename_special_entry_and_empty_dir_in_landed_tree_survive_rollback(self):
        for kind in ("ignored", "fifo", "symlink", "empty"):
            with self.subTest(kind=kind):
                self.fixture(3)
                real, calls = landing.rename_exclusive, 0
                first = self.root / self.rows[0][1]
                user = first / (".DS_Store" if kind == "ignored" else "user-entry")
                def inject(src_fd, src, dst_fd, dst):
                    nonlocal calls
                    calls += 1
                    if calls == 2:
                        if kind == "ignored":
                            user.write_bytes(b"Finder user bytes\x00\xff")
                        elif kind == "fifo":
                            os.mkfifo(user)
                        elif kind == "symlink":
                            os.symlink("user-link-target", user)
                        else:
                            user.mkdir()
                        raise OSError("later move failed after concurrent special entry")
                    return real(src_fd, src, dst_fd, dst)
                with mock.patch.object(landing, "rename_exclusive", side_effect=inject):
                    code, receipt = self.cli("--apply")
                self.assertEqual(code, 1)
                self.assertEqual(receipt["rollback_status"], "partial_preserved")
                self.assertEqual(receipt["remaining_landed_targets"], [self.rows[0][1]])
                self.assertTrue(os.path.lexists(user))
                if kind == "ignored":
                    self.assertEqual(user.read_bytes(), b"Finder user bytes\x00\xff")
                self.assertTrue(Path(receipt["recovery_staging"]).is_dir())
                self.assertIn("complete landed ownership tree changed", " ".join(receipt["rollback_errors"]))

    def test_unknown_empty_dir_and_user_file_preserved_before_every_stage_cleanup_path(self):
        for branch in ("premutation", "success", "rollback"):
            with self.subTest(branch=branch):
                self.fixture(3)
                real_cleanup = landing.StageOwnership.cleanup
                actual_stage = []
                def inject(owner, moved):
                    actual_stage.append(owner.path)
                    (owner.path / "user-empty").mkdir()
                    (owner.path / "user.txt").write_bytes(b"keep stage user bytes")
                    return real_cleanup(owner, moved)
                trigger = (
                    mock.patch.object(landing.candidate, "read_frozen", side_effect=landing.candidate.PrehashDrift("primary spec drift"))
                    if branch == "premutation" else
                    mock.patch.object(landing, "check_delta", side_effect=landing.LandingError("primary delta failure"))
                    if branch == "rollback" else mock.patch.object(landing, "SCOPE", landing.SCOPE)
                )
                with mock.patch.object(landing.StageOwnership, "cleanup", inject), trigger:
                    code, receipt = self.cli("--apply")
                self.assertEqual(code, 3 if branch == "premutation" else 1)
                self.assertEqual(len(actual_stage), 1)
                stage = Path(receipt["recovery_staging"])
                self.assertEqual(stage, actual_stage[0])
                self.assertEqual((stage / "user.txt").read_bytes(), b"keep stage user bytes")
                self.assertTrue((stage / "user-empty").is_dir())
                self.assertEqual(receipt["rollback_status"], "partial_preserved")
                self.assertEqual(receipt["cleanup_status"], "refused_or_failed")
                self.assertEqual(receipt["batch_id"], self.spec["batch_id"])
                self.assertFalse(receipt["ok"])

    def test_stage_directory_identity_replacement_preserved_on_every_cleanup_path(self):
        for branch in ("premutation", "success", "rollback"):
            with self.subTest(branch=branch):
                self.fixture(3)
                real_cleanup = landing.StageOwnership.cleanup
                original, relocated = [], self.work / "relocated-stage"
                def replace(owner, moved):
                    original.append(owner.path)
                    owner.path.rename(relocated)
                    owner.path.mkdir()
                    (owner.path / "replacement-user.txt").write_text("preserve replacement")
                    return real_cleanup(owner, moved)
                trigger = (
                    mock.patch.object(landing.candidate, "read_frozen", side_effect=landing.candidate.PrehashDrift("primary candidate drift"))
                    if branch == "premutation" else
                    mock.patch.object(landing, "check_delta", side_effect=landing.LandingError("primary delta failure"))
                    if branch == "rollback" else mock.patch.object(landing, "SCOPE", landing.SCOPE)
                )
                with mock.patch.object(landing.StageOwnership, "cleanup", replace), trigger:
                    code, receipt = self.cli("--apply")
                self.assertEqual(code, 3 if branch == "premutation" else 1)
                self.assertEqual(len(original), 1)
                self.assertEqual((original[0] / "replacement-user.txt").read_text(), "preserve replacement")
                self.assertEqual(Path(receipt["recovery_staging"]), relocated)
                self.assertEqual(receipt["recovery_evidence"]["stage"]["staging_path"], str(original[0]))
                self.assertEqual(receipt["recovery_evidence"]["stage"]["held_stage_location"], str(relocated))
                self.assertTrue(relocated.is_dir())
                self.assertEqual(receipt["rollback_status"], "partial_preserved")

    def test_premutation_cleanup_failure_keeps_original_drift_exit_and_recovery_path(self):
        with mock.patch.object(landing.candidate, "read_frozen", side_effect=landing.candidate.PrehashDrift("primary spec drift")), \
             mock.patch.object(landing.StageOwnership, "cleanup", side_effect=OSError("cleanup denied")):
            code, receipt = self.cli("--apply")
        self.assertEqual(code, 3)
        self.assertEqual(receipt["primary_exit_code"], 3)
        self.assertEqual(receipt["primary_error"], "primary spec drift")
        self.assertIn("cleanup denied", " ".join(receipt["rollback_errors"]))
        self.assertTrue(Path(receipt["recovery_staging"]).is_dir())
        self.assertEqual(receipt["batch_id"], self.spec["batch_id"])
        self.assertFalse(receipt["mutation_authority_consumed"])

    def test_staging_validation_error_cleanup_failure_preserves_primary_and_recovery(self):
        real = landing.validate_assets
        def fail_stage(root, *args, **kwargs):
            if root.name.startswith(".landing-"):
                raise landing.LandingError("primary staged validation failed")
            return real(root, *args, **kwargs)
        with mock.patch.object(landing, "validate_assets", side_effect=fail_stage), \
             mock.patch.object(landing.StageOwnership, "cleanup", side_effect=OSError("cleanup denied")):
            code, receipt = self.cli("--apply")
        self.assertEqual(code, 1)
        self.assertEqual(receipt["primary_error"], "primary staged validation failed")
        self.assertIn("cleanup denied", " ".join(receipt["rollback_errors"]))
        self.assertTrue(Path(receipt["recovery_staging"]).is_dir())
        self.assertEqual(receipt["batch_id"], self.spec["batch_id"])

    def test_live_target_ancestor_moved_outside_root_is_recovered_through_held_fds(self):
        for replacement in (False, True):
            with self.subTest(replacement=replacement):
                self.fixture(3)
                real, calls = landing.rename_exclusive, 0
                parent = (self.root / self.rows[0][1]).parent
                outside = self.work / "relocated-live-parent"
                def relocate(src_fd, src, dst_fd, dst):
                    nonlocal calls
                    calls += 1
                    if calls == 1:
                        parent.rename(outside)
                        if replacement:
                            parent.mkdir()
                            (parent / "user-replacement.txt").write_text("keep user")
                    return real(src_fd, src, dst_fd, dst)
                with mock.patch.object(landing, "rename_exclusive", side_effect=relocate):
                    code, receipt = self.cli("--apply")
                self.assertEqual(code, 1)
                self.assertEqual(calls, 2)
                self.assertFalse((outside / "asset-0").exists())
                self.assertEqual(receipt["remaining_landed_targets"], [])
                evidence = receipt["recovery_evidence"]["targets"][0]
                self.assertTrue(evidence["restored_to_stage"])
                self.assertTrue(Path(evidence["actual_location"]).is_dir())
                if replacement:
                    self.assertEqual((parent / "user-replacement.txt").read_text(), "keep user")

    def test_unresolved_outside_ancestor_recovery_reports_actual_location_and_identity(self):
        real, calls = landing.rename_exclusive, 0
        parent = (self.root / self.rows[0][1]).parent
        outside = self.work / "relocated-live-parent"
        def relocate_and_block_recovery(src_fd, src, dst_fd, dst):
            nonlocal calls
            calls += 1
            if calls == 1:
                parent.rename(outside)
                parent.mkdir()
                (parent / "user-replacement.txt").write_text("keep user")
            elif calls == 2:
                raise OSError("rollback move blocked")
            return real(src_fd, src, dst_fd, dst)
        with mock.patch.object(landing, "rename_exclusive", side_effect=relocate_and_block_recovery):
            code, receipt = self.cli("--apply")
        self.assertEqual(code, 1)
        self.assertEqual(receipt["remaining_landed_targets"], [self.rows[0][1]])
        evidence = receipt["recovery_evidence"]["targets"][0]
        actual = outside / "asset-0"
        self.assertEqual(evidence["actual_location"], str(actual))
        self.assertEqual(evidence["landed_identity"], list(landing.ident(actual.stat())))
        self.assertEqual(evidence["held_parent_identity"], list(landing.ident(outside.stat())))
        self.assertFalse(evidence["restored_to_stage"])
        self.assertTrue(evidence["expected_complete_inventory"])
        self.assertEqual((parent / "user-replacement.txt").read_text(), "keep user")
        self.assertTrue(actual.is_dir())

    def test_inplace_content_mutation_after_initial_inventory_is_not_unlinked(self):
        real_cleanup = landing.StageOwnership.cleanup
        real_inventory = landing.complete_inventory
        altered = {}
        def cleanup_with_late_content_change(owner, moved):
            def mutate_after_inventory(fd):
                inventory = real_inventory(fd)
                if fd == owner.fd and not altered:
                    marker = owner.path / ".paishu-knowledge-root.json"
                    before = marker.stat()
                    changed_bytes = b"X" * before.st_size
                    # Same inode, mode, size and nlink: only byte revalidation finds it.
                    with marker.open("r+b") as stream:
                        stream.write(changed_bytes)
                    after = marker.stat()
                    self.assertEqual((before.st_dev, before.st_ino, before.st_mode, before.st_size, before.st_nlink),
                                     (after.st_dev, after.st_ino, after.st_mode, after.st_size, after.st_nlink))
                    altered.update(path=marker, bytes=changed_bytes, identity=landing.ident(before))
                return inventory
            with mock.patch.object(landing, "complete_inventory", side_effect=mutate_after_inventory):
                return real_cleanup(owner, moved)
        with mock.patch.object(landing.StageOwnership, "cleanup", cleanup_with_late_content_change):
            code, receipt = self.cli("--apply")
        self.assertEqual(code, 1)
        self.assertEqual(receipt["rollback_status"], "partial_preserved")
        self.assertEqual(receipt["cleanup_status"], "refused_or_failed")
        self.assertIn("file content changed; unlink refused", receipt["primary_error"])
        self.assertEqual(altered["path"].read_bytes(), altered["bytes"])
        self.assertEqual(landing.ident(altered["path"].stat()), altered["identity"])
        self.assertEqual(Path(receipt["recovery_staging"]), altered["path"].parent)
        self.assertIn(".paishu-knowledge-root.json", receipt["recovery_evidence"]["stage"]["observed_complete_inventory"])


if __name__ == "__main__":
    unittest.main()
