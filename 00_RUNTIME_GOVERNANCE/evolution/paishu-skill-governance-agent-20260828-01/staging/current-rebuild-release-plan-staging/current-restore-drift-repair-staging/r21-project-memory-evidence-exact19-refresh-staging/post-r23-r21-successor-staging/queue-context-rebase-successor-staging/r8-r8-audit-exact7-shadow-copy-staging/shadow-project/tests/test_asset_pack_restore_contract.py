#!/usr/bin/env python3
"""Regression tests for read-only asset-pack restore surfaces."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
BUILDER_PATH = ROOT / "scripts/build_asset_pack.py"
AUDITOR = ROOT / "scripts/audit_asset_pack_restore_contract.py"
SPEC = importlib.util.spec_from_file_location("build_asset_pack", BUILDER_PATH)
assert SPEC and SPEC.loader
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)


class AssetPackRestoreContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def make_delivery(self, profile: str) -> tuple[Path, Path]:
        delivery = self.root / profile
        payload = delivery / f"{profile}-payload"
        for relative in (
            "portable-runtime/.codex/skills",
            "portable-runtime/.codex/memories",
            "portable-runtime/.agents/skills",
        ):
            (payload / relative).mkdir(parents=True, exist_ok=True)
        if profile == "personal":
            (payload / "portable-runtime/.codex/agents").mkdir(parents=True)
        (payload / "PACKAGE_PROFILE.json").write_text(
            json.dumps(
                {
                    "profile": profile,
                    "restore_contract": "read-only-preview-exact-portable-to-live-a4",
                }
            ),
            encoding="utf-8",
        )
        BUILDER.write_guarded_restore_script(
            payload / "scripts/restore_on_new_mac.sh",
            include_personal_agents=profile == "personal",
        )
        return delivery, payload

    def audit(self, profile: str, delivery: Path) -> tuple[int, dict[str, object]]:
        result = subprocess.run(
            ["python3", str(AUDITOR), "--profile", profile, "--delivery-dir", str(delivery)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.stderr, "")
        return result.returncode, json.loads(result.stdout)

    def test_accepts_guarded_personal_and_colleague_restore(self) -> None:
        for profile in ("personal", "colleague"):
            with self.subTest(profile=profile):
                delivery, _ = self.make_delivery(profile)
                code, result = self.audit(profile, delivery)
                self.assertEqual(code, 0)
                self.assertTrue(result["ok"])
                self.assertTrue(result["checks"]["apply_rejected"])
                self.assertTrue(result["checks"]["payload_unchanged"])

    def test_rejects_mutating_restore_surface(self) -> None:
        delivery, payload = self.make_delivery("colleague")
        script = payload / "scripts/restore_on_new_mac.sh"
        script.write_text(script.read_text(encoding="utf-8") + "\nrsync --delete source target\n", encoding="utf-8")
        code, result = self.audit("colleague", delivery)
        self.assertEqual(code, 1)
        self.assertIn("restore-script-contract", result["errors"])

    def test_rejects_missing_restore_metadata_contract(self) -> None:
        delivery, payload = self.make_delivery("colleague")
        (payload / "PACKAGE_PROFILE.json").write_text('{"profile":"colleague"}\n', encoding="utf-8")
        code, result = self.audit("colleague", delivery)
        self.assertEqual(code, 1)
        self.assertIn("restore-metadata-contract", result["errors"])


if __name__ == "__main__":
    unittest.main()
