#!/usr/bin/env python3
"""Regression checks for skill source-review license and attribution evidence."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "generate_skill_source_review.py"
SPEC = importlib.util.spec_from_file_location("generate_skill_source_review", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SkillSourceReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.skills = self.root / "portable-runtime/.codex/skills"
        self.out = self.root / "00_RUNTIME_GOVERNANCE/manifests"
        self.index = self.skills / "yonghu-preferences/user-skills/installed-professional-skills-index.md"
        self.index.parent.mkdir(parents=True)
        self.index.write_text(
            "## Legacy Compatibility Group: Engineering\n\n| Folder | Skill |\n|---|---|\n| `adapted-skill` | `adapted-skill` |\n",
            encoding="utf-8",
        )
        MODULE.PROJECT = self.root
        MODULE.OUT = self.out
        MODULE.PORTABLE_SKILLS = self.skills
        MODULE.INDEX = self.index

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def _write_skill(self, with_license: bool = True) -> Path:
        skill = self.skills / "adapted-skill"
        (skill / "references").mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\nname: adapted-skill\ndescription: Test adapted skill.\n---\n",
            encoding="utf-8",
        )
        (skill / "references/source-attribution.md").write_text("# Source Attribution\n", encoding="utf-8")
        if with_license:
            (skill / "LICENSE").write_text("Apache License\nVersion 2.0, January 2004\n", encoding="utf-8")
        return skill

    def test_detects_adjacent_apache_license_and_attribution(self) -> None:
        self._write_skill()
        record = MODULE.build_records()[0]
        self.assertEqual(record["license"], "Apache-2.0")
        self.assertEqual(record["redistribution_status"], "reviewed-license-and-attribution")
        self.assertTrue(record["license_evidence"].endswith("/LICENSE"))
        self.assertTrue(record["attribution_evidence"].endswith("/references/source-attribution.md"))

    def test_paishu_proprietary_allows_local_use_without_granting_redistribution(self) -> None:
        skill = self._write_skill(with_license=False)
        (skill / "SKILL.md").write_text(
            "---\nname: adapted-skill\ndescription: Test adapted skill.\n"
            "license: PAISHU-Proprietary\n---\n",
            encoding="utf-8",
        )
        (skill / "LICENSE").write_text("Copyright (c) 2026 PAISHU. All rights reserved.\n", encoding="utf-8")
        record = MODULE.build_records()[0]
        self.assertEqual(record["license"], "PAISHU-Proprietary")
        self.assertTrue(record["license_evidence"].endswith("/LICENSE"))
        self.assertTrue(record["local_use_ok"])
        self.assertEqual(record["redistribution_status"], "manual-review-required")

    def test_check_rejects_attribution_without_license(self) -> None:
        self._write_skill(with_license=False)
        records = MODULE.build_records()
        self.out.mkdir(parents=True)
        (self.out / "skill-source-review.json").write_text(
            json.dumps(MODULE.manifest_payload(records)), encoding="utf-8"
        )
        result = MODULE.check_manifest(records)
        self.assertFalse(result["ok"])
        self.assertIn("attribution-without-license", result["errors"])

    def test_check_rejects_stale_skill_set(self) -> None:
        self._write_skill()
        records = MODULE.build_records()
        self.out.mkdir(parents=True)
        stale = MODULE.manifest_payload([])
        (self.out / "skill-source-review.json").write_text(json.dumps(stale), encoding="utf-8")
        result = MODULE.check_manifest(records)
        self.assertFalse(result["ok"])
        self.assertIn("skill-name-set-mismatch", result["errors"])


if __name__ == "__main__":
    unittest.main()
