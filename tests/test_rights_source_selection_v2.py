"""Negative controls for the Quark Live runtime-state source boundary."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import rights_source_selection_v2 as source_v2


class QuarkRuntimeBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(dir="/private/tmp")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = self.root / "quarkclouddrive/codex"
        (self.state / "search").mkdir(parents=True)
        (self.state / "storage").mkdir()
        (self.state / "config.json").write_bytes(b"private operational bytes")
        (self.state / "search/result.jsonl").write_bytes(b"private search bytes")

    def test_operational_bodies_are_not_read(self) -> None:
        original = source_v2.v1.read

        def guarded(path: Path, root: Path) -> bytes:
            if "codex" in path.parts:
                raise AssertionError("operational body was read")
            return original(path, root)

        with patch.object(source_v2.v1, "read", side_effect=guarded):
            rows, runtime_count = source_v2.live_source_inventory(self.root)
        self.assertEqual(runtime_count, 5)
        self.assertEqual([row["path"] for row in rows], ["quarkclouddrive"])

    def test_unexpected_executable_fails_closed(self) -> None:
        (self.state / "storage/extra.cjs").write_text("code")
        with self.assertRaisesRegex(ValueError, "rights_quark_state_entry"):
            source_v2.live_source_inventory(self.root)

    def test_symlink_fails_closed(self) -> None:
        (self.state / "search/link.jsonl").symlink_to(self.state / "config.json")
        with self.assertRaisesRegex(ValueError, "rights_quark_state_symlink"):
            source_v2.live_source_inventory(self.root)


if __name__ == "__main__":
    unittest.main()
