#!/usr/bin/env python3
"""Regression checks for package freshness against the portable runtime."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SCRIPTS = PROJECT / "scripts"
SCRIPT = SCRIPTS / "audit_asset_pack_freshness.py"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from build_current_package import copy_item, write_archive, write_condensed_runtime_memory  # noqa: E402
from current_package_contract import (  # noqa: E402
    CONDENSED_MEMORY_RELATIVE_PATH,
    CURRENT_DELIVERY_DIR,
    GENERATED_PACKAGE_FILES,
    INCLUDED_PATHS,
    scrub_package_brand_tree,
)


class AssetPackFreshnessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.portable = self.root / "portable-runtime"
        self.package = self.root / "PAISHU-Codex-Current"
        for directory in (
            "00_RUNTIME_GOVERNANCE",
            "docs",
            "knowledge-retrieval",
            "scripts",
            "services",
            "skill_system/codex",
        ):
            (self.root / directory).mkdir(parents=True)
        for filename in ("AGENTS.md", "README.md", "RESTORE_ON_NEW_MAC.md", "START_HERE.md", ".ai_project.md"):
            (self.root / filename).write_text(f"source={filename}\n", encoding="utf-8")
        queue_root = self.root / "00_RUNTIME_GOVERNANCE/queues"
        (queue_root / "authorizations").mkdir(parents=True)
        (queue_root / "results/run").mkdir(parents=True)
        (queue_root / "queue-active.json").write_text('{"revision": 1}\n', encoding="utf-8")
        (queue_root / "queue-active.json.lock").write_text("lock\n", encoding="utf-8")
        (queue_root / "authorizations/a.json").write_text("{}\n", encoding="utf-8")
        (queue_root / "results/run/task.json").write_text("{}\n", encoding="utf-8")
        audit_root = self.root / "00_RUNTIME_GOVERNANCE/audits/audit-20260721"
        audit_root.mkdir(parents=True)
        (audit_root / "GLOBAL-AUDIT-REPORT.md").write_text("audit=1\n", encoding="utf-8")
        evolution_root = self.root / "00_RUNTIME_GOVERNANCE/evolution/transaction"
        evolution_root.mkdir(parents=True)
        (evolution_root / "receipt.json").write_text("{}\n", encoding="utf-8")
        manifest = self.root / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text('{"version": 1}\n', encoding="utf-8")
        for source in GENERATED_PACKAGE_FILES.values():
            (self.root / source).write_text(f"source={source}\n", encoding="utf-8")
        (self.root / "00_RUNTIME_GOVERNANCE/queues-notes.md").write_text("tracked\n", encoding="utf-8")
        (self.portable / ".codex/skills/example-skill").mkdir(parents=True)
        (self.portable / ".codex/skills/example-skill/SKILL.md").write_text(
            "---\nname: example-skill\ndescription: Test skill.\n---\n", encoding="utf-8"
        )
        self._build_package()

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def _build_package(self) -> None:
        # Each production build starts with a new isolated payload.
        # Repeated fixture builds must not reuse the previous generated note.
        if self.package.exists():
            shutil.rmtree(self.package)
        for relative in INCLUDED_PATHS:
            source = self.root / relative
            copy_item(source, self.package / relative, project_root=self.root)
        write_condensed_runtime_memory(self.package)
        for package_name, source in GENERATED_PACKAGE_FILES.items():
            copy_item(self.root / source, self.package / package_name, project_root=self.root)
        scrub_package_brand_tree(self.package)
        self._rewrite_archive()

    def _rewrite_archive(self) -> None:
        zip_path = self.root / f"{self.package.name}.zip"
        if zip_path.exists():
            zip_path.unlink()
        write_archive(self.package, zip_path)
        self._refresh_checksum()

    def _refresh_checksum(self) -> None:
        zip_path = self.root / f"{self.package.name}.zip"
        checksum = hashlib.sha256(zip_path.read_bytes()).hexdigest()
        (self.root / f"{self.package.name}.SHA256.txt").write_text(f"{checksum}  {zip_path.name}\n", encoding="utf-8")

    def _run_audit(self) -> dict[str, object]:
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--project-root", str(self.root), "--portable-runtime", "portable-runtime", "--package", self.package.name],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.stderr, "")
        payload = json.loads(result.stdout)
        payload["exit_code"] = result.returncode
        return payload

    def _move_to_zip_only_delivery(self) -> Path:
        delivery = self.root / CURRENT_DELIVERY_DIR
        delivery.mkdir(parents=True)
        for source in (
            self.root / f"{self.package.name}.zip",
            self.root / f"{self.package.name}.SHA256.txt",
        ):
            source.rename(delivery / source.name)
        shutil.rmtree(self.package)
        return delivery

    def test_accepts_a_package_that_matches_the_portable_runtime(self) -> None:
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["portable_to_package_dir"]["status"], "current")
        self.assertEqual(payload["portable_to_package_zip"]["status"], "current")
        self.assertEqual(payload["source_to_package_dir"]["status"], "current")
        self.assertEqual(payload["source_to_package_zip"]["status"], "current")
        self.assertTrue(payload["checksum"]["ok"])

    def test_accepts_package_scrubbed_retired_brand_tokens(self) -> None:
        source = self.portable / ".codex/skills/example-skill/LICENSE"
        source.write_text("Copyright 深澜 and SHENLAN and shenlan\n", encoding="utf-8")
        self._build_package()
        packaged = self.package / "portable-runtime/.codex/skills/example-skill/LICENSE"
        self.assertEqual(packaged.read_text(encoding="utf-8"), "Copyright PAIHANG and PAIHANG and PAIHANG\n")
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["portable_to_package_dir"]["status"], "current")
        self.assertEqual(payload["portable_to_package_zip"]["status"], "current")

    def test_accepts_zip_only_current_delivery_surface(self) -> None:
        self._move_to_zip_only_delivery()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["portable_to_package_dir"]["status"], "not_applicable_zip_only")
        self.assertEqual(payload["portable_to_package_zip"]["status"], "current")
        self.assertEqual(payload["source_to_package_dir"]["status"], "not_applicable_zip_only")
        self.assertEqual(payload["source_to_package_zip"]["status"], "current")
        self.assertTrue(payload["checksum"]["ok"])

    def test_rejects_a_package_when_portable_runtime_changes_after_build(self) -> None:
        (self.portable / ".codex/skills/example-skill/SKILL.md").write_text(
            "---\nname: example-skill\ndescription: Updated skill.\n---\n", encoding="utf-8"
        )
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["portable_to_package_dir"]["status"], "stale")
        self.assertEqual(payload["portable_to_package_zip"]["status"], "stale")

    def test_rejects_when_non_runtime_governance_changes_after_build(self) -> None:
        (self.root / ".ai_project.md").write_text("source=updated\n", encoding="utf-8")
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["portable_to_package_dir"]["status"], "current")
        self.assertEqual(payload["source_to_package_dir"]["status"], "stale")
        self.assertEqual(payload["source_to_package_zip"]["status"], "stale")

    def test_mutable_execution_records_are_not_packaged_and_mutations_are_ignored(self) -> None:
        mutable_roots = (
            "00_RUNTIME_GOVERNANCE/queues",
            "00_RUNTIME_GOVERNANCE/audits",
            "00_RUNTIME_GOVERNANCE/evolution",
        )
        for relative in mutable_roots:
            self.assertFalse((self.package / relative).exists(), relative)
        zip_path = self.root / f"{self.package.name}.zip"
        with zipfile.ZipFile(zip_path) as archive:
            for relative in mutable_roots:
                self.assertFalse(
                    any(
                        name.startswith(f"{self.package.name}/{relative}/")
                        for name in archive.namelist()
                    ),
                    relative,
                )
        source_queue = self.root / "00_RUNTIME_GOVERNANCE/queues"
        (source_queue / "queue-active.json").write_text('{"revision": 2}\n', encoding="utf-8")
        (source_queue / "results/run/second.json").write_text("{}\n", encoding="utf-8")
        (self.root / "00_RUNTIME_GOVERNANCE/audits/audit-20260721/receipt.json").write_text(
            "{}\n", encoding="utf-8"
        )
        (self.root / "00_RUNTIME_GOVERNANCE/evolution/transaction/receipt.json").write_text(
            '{"revision": 2}\n', encoding="utf-8"
        )
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 0)
        self.assertEqual(payload["source_to_package_dir"]["status"], "current")
        self.assertEqual(payload["source_to_package_zip"]["status"], "current")

    def test_rejects_queue_residue_in_package_directory(self) -> None:
        residue = self.package / "00_RUNTIME_GOVERNANCE/queues/injected.json"
        residue.parent.mkdir(parents=True)
        residue.write_text("{}\n", encoding="utf-8")
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertEqual(payload["source_to_package_dir"]["status"], "stale")
        self.assertIn("00_RUNTIME_GOVERNANCE/queues/injected.json", payload["source_to_package_dir"]["extra"])
        self.assertEqual(payload["source_to_package_zip"]["status"], "current")

    def test_rejects_queue_residue_in_zip_even_with_refreshed_checksum(self) -> None:
        zip_path = self.root / f"{self.package.name}.zip"
        with zipfile.ZipFile(zip_path, "a", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(
                f"{self.package.name}/00_RUNTIME_GOVERNANCE/queues/injected.json",
                "{}\n",
            )
        self._refresh_checksum()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertEqual(payload["source_to_package_dir"]["status"], "current")
        self.assertEqual(payload["source_to_package_zip"]["status"], "stale")
        self.assertIn("00_RUNTIME_GOVERNANCE/queues/injected.json", payload["source_to_package_zip"]["extra"])
        self.assertTrue(payload["checksum"]["ok"])

    def test_rejects_adjacent_governance_manifest_mutation(self) -> None:
        manifest = self.root / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
        manifest.write_text('{"version": 2}\n', encoding="utf-8")
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertEqual(payload["source_to_package_dir"]["status"], "stale")
        self.assertEqual(payload["source_to_package_zip"]["status"], "stale")

    def test_similar_queue_name_remains_freshness_controlled(self) -> None:
        (self.root / "00_RUNTIME_GOVERNANCE/queues-notes.md").write_text("changed\n", encoding="utf-8")
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertEqual(payload["source_to_package_dir"]["status"], "stale")
        self.assertEqual(payload["source_to_package_zip"]["status"], "stale")

    def test_rejects_unknown_empty_top_level_directory_in_package(self) -> None:
        (self.package / "UNKNOWN_ROOT").mkdir()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertIn("package_layout", payload["errors"])
        self.assertIn("unknown_top_level:UNKNOWN_ROOT", payload["package_layout"]["violations"])

    def test_rejects_unknown_or_second_root_in_zip(self) -> None:
        zip_path = self.root / f"{self.package.name}.zip"
        with zipfile.ZipFile(zip_path, "a", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(f"{self.package.name}/UNKNOWN_ROOT/", b"")
            archive.writestr("SECOND_PACKAGE/README.md", b"unexpected\n")
        self._refresh_checksum()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertIn("zip_layout", payload["errors"])
        violations = payload["zip_layout"]["violations"]
        self.assertTrue(any(value.startswith("unknown_top_level:") for value in violations))
        self.assertTrue(any(value.startswith("wrong_package_root:") for value in violations))

    def test_rejects_zip_traversal_and_duplicate_member(self) -> None:
        zip_path = self.root / f"{self.package.name}.zip"
        duplicate = f"{self.package.name}/README.md"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(zip_path, "a", zipfile.ZIP_DEFLATED) as archive:
                archive.writestr(f"{self.package.name}/../escape.txt", b"escape\n")
                archive.writestr(duplicate, b"duplicate\n")
        self._refresh_checksum()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        violations = payload["zip_layout"]["violations"]
        self.assertIn(f"unsafe_member:{self.package.name}/../escape.txt", violations)
        self.assertIn(f"duplicate_member:{duplicate}", violations)

    def test_rejects_condensed_memory_drift_in_directory_and_zip(self) -> None:
        note = self.package / CONDENSED_MEMORY_RELATIVE_PATH
        note.write_text("forged current memory\n", encoding="utf-8")
        self._rewrite_archive()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertIn(CONDENSED_MEMORY_RELATIVE_PATH, payload["source_to_package_dir"]["changed"])
        self.assertIn(CONDENSED_MEMORY_RELATIVE_PATH, payload["source_to_package_zip"]["changed"])

    def test_rejects_extra_package_memory_in_directory_and_zip(self) -> None:
        extra = self.package / "portable-runtime/.codex/memories/EXTRA.md"
        extra.write_text("extra\n", encoding="utf-8")
        self._rewrite_archive()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        relative = extra.relative_to(self.package).as_posix()
        self.assertIn(relative, payload["source_to_package_dir"]["extra"])
        self.assertIn(relative, payload["source_to_package_zip"]["extra"])

    def test_rejects_missing_condensed_memory_in_directory_and_zip(self) -> None:
        (self.package / CONDENSED_MEMORY_RELATIVE_PATH).unlink()
        self._rewrite_archive()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertIn(CONDENSED_MEMORY_RELATIVE_PATH, payload["source_to_package_dir"]["missing"])
        self.assertIn(CONDENSED_MEMORY_RELATIVE_PATH, payload["source_to_package_zip"]["missing"])

    def test_rejects_package_symlink_without_reading_its_target(self) -> None:
        outside = self.root / "outside-secret.txt"
        outside.write_text("must-not-be-inventoried\n", encoding="utf-8")
        link = self.package / "docs/external-link.txt"
        link.symlink_to(outside)
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertIn("package_layout", payload["errors"])
        self.assertIn("symlink:docs/external-link.txt", payload["package_layout"]["violations"])
        self.assertNotIn("docs/external-link.txt", payload["source_to_package_dir"]["extra"])

    def test_corrupt_zip_returns_structured_release_failure(self) -> None:
        zip_path = self.root / f"{self.package.name}.zip"
        zip_path.write_bytes(b"not-a-zip")
        self._refresh_checksum()
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertIn("invalid_zip", payload["errors"])
        self.assertEqual(payload["zip_layout"]["violations"], ["invalid_zip"])

    def test_invalid_checksum_encoding_returns_structured_release_failure(self) -> None:
        checksum_path = self.root / f"{self.package.name}.SHA256.txt"
        checksum_path.write_bytes(b"\xff\xfe\x00\x80")
        payload = self._run_audit()
        self.assertEqual(payload["exit_code"], 1)
        self.assertIn("checksum", payload["errors"])
        self.assertEqual(payload["checksum"]["reason"], "invalid_checksum_file")


if __name__ == "__main__":
    unittest.main()
