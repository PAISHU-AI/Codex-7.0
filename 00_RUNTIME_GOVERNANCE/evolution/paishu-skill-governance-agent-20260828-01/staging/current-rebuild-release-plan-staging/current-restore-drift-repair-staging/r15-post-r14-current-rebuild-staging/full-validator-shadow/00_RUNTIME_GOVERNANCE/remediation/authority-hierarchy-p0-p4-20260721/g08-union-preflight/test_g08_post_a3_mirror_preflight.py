#!/usr/bin/env python3
"""Regression coverage for the fresh G08 Portable-authority A4 preflight."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "generate_g08_post_a3_mirror_preflight.py"
UNION = HERE.parents[3] / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def receipt(path: Path, target: Path) -> None:
    value = {
        "schema_version": "paishu-ceo-agent/a3-exact-execution-receipt-v2",
        "finding_id": "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED",
        "outcome": "SUCCEEDED",
        "runtime_mutation": True,
        "target_count": 1,
        "scope": {"live": False, "current": False},
        "targets": [{"target_realpath": str(target), "post_sha256": sha256(target)}],
    }
    path.write_text(json.dumps(value), encoding="utf-8")
    os.chmod(path, 0o600)


class G08PostA3MirrorPreflightTests(unittest.TestCase):
    def invoke(self, root: Path, live: Path, portable: Path, receipt_path: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run([
            sys.executable, "-B", str(SCRIPT),
            "--union-script", str(UNION),
            "--live-root", str(live.resolve()),
            "--portable-root", str(portable.resolve()),
            "--a3-receipt", str(receipt_path.resolve()),
            "--allowlist-output", str((root / "allowlist.json").resolve()),
            "--plan-output", str((root / "plan.json").resolve()),
            "--audit-output", str((root / "audit.json").resolve()),
        ], capture_output=True, text=True, check=False)

    def test_reclassifies_a3_receipted_same_path_as_exact_a4(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            live, portable = root / "live", root / "portable"
            live.mkdir()
            portable.mkdir()
            (live / "MEMORY.md").write_text("old live\n", encoding="utf-8")
            (portable / "MEMORY.md").write_text("canonical union\n", encoding="utf-8")
            (portable / "portable-only.md").write_text("canonical only\n", encoding="utf-8")
            (live / "live-only.md").write_text("intake only\n", encoding="utf-8")
            receipt_path = root / "receipt.json"
            receipt(receipt_path, portable / "MEMORY.md")

            result = self.invoke(root, live, portable, receipt_path)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            plan = json.loads((root / "plan.json").read_text(encoding="utf-8"))
            audit = json.loads((root / "audit.json").read_text(encoding="utf-8"))
            writes = [row for row in plan["entries"] if row["operation"] == "atomic-copy-no-delete"]
            self.assertEqual(plan["mutation_contract"]["action_class"], "A4")
            self.assertEqual({row["relative_path"] for row in writes}, {"MEMORY.md", "portable-only.md"})
            self.assertEqual(audit["entry_counts"]["live_only_candidate_intake"], 1)
            self.assertFalse(audit["memory_mutation_performed"])
            self.assertNotIn("canonical union", (root / "audit.json").read_text(encoding="utf-8"))
            for name in ("allowlist.json", "plan.json", "audit.json"):
                self.assertEqual((root / name).stat().st_mode & 0o777, 0o600)

    def test_rejects_portable_drift_after_the_a3_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            live, portable = root / "live", root / "portable"
            live.mkdir()
            portable.mkdir()
            target = portable / "MEMORY.md"
            target.write_text("canonical union\n", encoding="utf-8")
            (live / "MEMORY.md").write_text("old live\n", encoding="utf-8")
            receipt_path = root / "receipt.json"
            receipt(receipt_path, target)
            target.write_text("drifted after receipt\n", encoding="utf-8")

            result = self.invoke(root, live, portable, receipt_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((root / "allowlist.json").exists())
            self.assertFalse((root / "plan.json").exists())
            self.assertFalse((root / "audit.json").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
