"""Evidence paths must stay within the project before file reads or hashing."""

from __future__ import annotations

import hashlib
import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location(
    "evidence_path_audit",
    Path(__file__).resolve().parents[1] / "scripts/audit_project_memory_evidence.py",
)
assert SPEC and SPEC.loader
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class EvidencePathBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.outside = self.root / "outside.txt"
        self.outside.write_text("external fixture", encoding="utf-8")
        self.project_patch = patch.object(AUDIT, "PROJECT", self.project)
        self.project_patch.start()
        self.addCleanup(self.project_patch.stop)

    def record(self, source: str, content: bytes = b"external fixture") -> dict:
        return {
            "id": "ev.fixture", "captured_at": "2026-09-30",
            "source": source,
            "source_hash": "sha256:" + hashlib.sha256(content).hexdigest(),
            "summary": "fixture", "linked_ids": [], "sensitivity": "normal",
        }

    def assert_rejected_before_hash(self, source: str) -> None:
        with patch.object(AUDIT, "sha256", side_effect=AssertionError("hash attempted")) as hashed:
            findings = AUDIT.audit_evidence([self.record(source)], set())
        hashed.assert_not_called()
        self.assertEqual(len(findings), 1, findings)
        self.assertEqual(findings[0]["severity"], "error")

    def test_parent_traversal_is_rejected_before_hash(self) -> None:
        self.assert_rejected_before_hash("../outside.txt")
        self.assertFalse(AUDIT.invalidation_evidence_exists("../outside.txt"))

    def test_absolute_paths_are_rejected_even_inside_project(self) -> None:
        inside = self.project / "inside.txt"
        inside.write_text("fixture", encoding="utf-8")
        for path in (inside, self.outside):
            with self.subTest(path=path):
                self.assert_rejected_before_hash(str(path))
                self.assertFalse(AUDIT.invalidation_evidence_exists(str(path)))

    def test_file_and_directory_symlink_escapes_are_rejected(self) -> None:
        (self.project / "file-link").symlink_to(self.outside)
        (self.project / "dir-link").symlink_to(self.root, target_is_directory=True)
        for source in ("file-link", "dir-link/outside.txt"):
            with self.subTest(source=source):
                self.assert_rejected_before_hash(source)
                self.assertFalse(AUDIT.invalidation_evidence_exists(source))

    def test_symlink_loop_fails_closed(self) -> None:
        (self.project / "loop").symlink_to("loop")
        self.assert_rejected_before_hash("loop")
        self.assertFalse(AUDIT.invalidation_evidence_exists("loop"))

    def test_legitimate_file_and_internal_symlink_validate_hash(self) -> None:
        (self.project / "inside.txt").write_text("inside", encoding="utf-8")
        (self.project / "internal-link").symlink_to("inside.txt")
        for source in ("inside.txt", "internal-link"):
            with self.subTest(source=source):
                self.assertEqual(AUDIT.audit_evidence([self.record(source, b"inside")], set()), [])
                self.assertTrue(AUDIT.invalidation_evidence_exists(source))
        findings = AUDIT.audit_evidence([self.record("inside.txt")], set())
        self.assertEqual(findings[0]["error"], "source hash mismatch")

    def test_invalidated_history_remains_unread(self) -> None:
        with patch.object(AUDIT, "project_evidence_path", side_effect=AssertionError("history resolved")):
            self.assertEqual(AUDIT.audit_evidence([self.record("../retired")], {"ev.fixture"}), [])

    def test_governed_retired_rename_preserves_exact_mapping(self) -> None:
        retired, replacement = next(iter(AUDIT.RETIRED_SOURCE_REPLACEMENTS.items()))
        target = self.project / replacement
        target.parent.mkdir(parents=True)
        target.write_text("replacement", encoding="utf-8")
        self.assertTrue(AUDIT.invalidation_evidence_exists(retired))
        self.assertFalse(AUDIT.invalidation_evidence_exists("docs/V5.0_BILINGUAL_USER_MANUAL.md"))

    def test_retired_rename_cannot_resolve_external_symlink(self) -> None:
        retired, replacement = next(iter(AUDIT.RETIRED_SOURCE_REPLACEMENTS.items()))
        target = self.project / replacement
        target.parent.mkdir(parents=True)
        target.symlink_to(self.outside)
        self.assertFalse(AUDIT.invalidation_evidence_exists(retired))

    def test_exact_gpt_image_retired_mappings_resolve(self) -> None:
        pairs = {
            "scripts/validate_gpt_image_2_skill_system.py": "scripts/validate_gpt_image_skill_system.py",
            "docs/governance/gpt-image-2-skill-system.md": "docs/governance/gpt-image-skill-system.md",
            "portable-runtime/.codex/skills/gpt-image-2-visual-engine/SKILL.md": "portable-runtime/.codex/skills/gpt-image-visual-engine/SKILL.md",
            "tests/test_gpt_image_2_skill_system.py": "tests/test_gpt_image_skill_system.py",
            "portable-runtime/.codex/skills/gpt-image-2-visual-engine/registry/image-generation-registry.json": "portable-runtime/.codex/skills/gpt-image-visual-engine/registry/image-generation-registry.json",
        }
        for retired, replacement in pairs.items():
            with self.subTest(retired=retired):
                self.assertEqual(AUDIT.RETIRED_SOURCE_REPLACEMENTS.get(retired), replacement)
                target = self.project / replacement
                self.assertFalse(AUDIT.invalidation_evidence_exists(retired))
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("replacement", encoding="utf-8")
                self.assertTrue(AUDIT.invalidation_evidence_exists(retired))
                target.unlink()
                target.symlink_to(self.outside)
                self.assertFalse(AUDIT.invalidation_evidence_exists(retired))

    def test_unregistered_gpt_image_retired_path_is_not_guessed(self) -> None:
        replacement = self.project / "portable-runtime/.codex/skills/gpt-image-visual-engine/unregistered.md"
        replacement.parent.mkdir(parents=True)
        replacement.write_text("fixture", encoding="utf-8")
        self.assertFalse(AUDIT.invalidation_evidence_exists(
            "portable-runtime/.codex/skills/gpt-image-2-visual-engine/unregistered.md"
        ))

    def test_exact_fidelity_retirement_proof_stays_bounded(self) -> None:
        retired = "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/FIDELITY_AUDIT.json"
        replacement = "docs/knowledge/evidence/knowledge-global-source-date-apply-rebuild-receipt__20260920.md"
        self.assertEqual(AUDIT.RETIRED_SOURCE_REPLACEMENTS.get(retired), replacement)
        self.assertFalse(AUDIT.invalidation_evidence_exists(retired))
        target = self.project / replacement
        target.parent.mkdir(parents=True)
        target.write_text("retirement receipt", encoding="utf-8")
        self.assertTrue(AUDIT.invalidation_evidence_exists(retired))
        self.assertFalse(AUDIT.invalidation_evidence_exists(
            "knowledge-retrieval/10_GOVERNANCE/another-catalog/FIDELITY_AUDIT.json"
        ))
        target.unlink()
        target.symlink_to(self.outside)
        self.assertFalse(AUDIT.invalidation_evidence_exists(retired))

    def test_current_sidecar_and_zip_members_resolve_inside_project(self) -> None:
        delivery = self.project / AUDIT.CURRENT_DELIVERY_DIR
        delivery.mkdir(parents=True)
        sidecar = f"{AUDIT.PACKAGE_NAME}.SHA256.txt"
        (delivery / sidecar).write_text("fixture", encoding="utf-8")
        member = f"{AUDIT.PACKAGE_NAME}/nested/receipt.md"
        with zipfile.ZipFile(delivery / f"{AUDIT.PACKAGE_NAME}.zip", "w") as archive:
            archive.writestr(member, "fixture")
        for source in (sidecar, member, f"输出/资产包/Current/{AUDIT.PACKAGE_NAME}.zip"):
            self.assertTrue(AUDIT.invalidation_evidence_exists(source), source)
        self.assertFalse(AUDIT.invalidation_evidence_exists(f"{AUDIT.PACKAGE_NAME}/nested/missing.md"))
        with patch.object(AUDIT.zipfile, "ZipFile", side_effect=AssertionError("archive opened")):
            self.assertFalse(AUDIT.invalidation_evidence_exists(f"{AUDIT.PACKAGE_NAME}/../outside.txt"))

    def test_current_fallbacks_cannot_read_external_delivery(self) -> None:
        external_delivery = self.root / "external-delivery"
        external_delivery.mkdir()
        delivery = self.project / AUDIT.CURRENT_DELIVERY_DIR
        delivery.parent.mkdir(parents=True)
        delivery.symlink_to(external_delivery, target_is_directory=True)
        sidecar = f"{AUDIT.PACKAGE_NAME}.SHA256.txt"
        (external_delivery / sidecar).write_text("fixture", encoding="utf-8")
        (external_delivery / f"{AUDIT.PACKAGE_NAME}.zip").write_text("fixture", encoding="utf-8")
        with patch.object(AUDIT.zipfile, "ZipFile", side_effect=AssertionError("archive opened")):
            for source in (sidecar, f"{AUDIT.PACKAGE_NAME}/nested/receipt.md"):
                self.assertFalse(AUDIT.invalidation_evidence_exists(source), source)


if __name__ == "__main__":
    unittest.main()
