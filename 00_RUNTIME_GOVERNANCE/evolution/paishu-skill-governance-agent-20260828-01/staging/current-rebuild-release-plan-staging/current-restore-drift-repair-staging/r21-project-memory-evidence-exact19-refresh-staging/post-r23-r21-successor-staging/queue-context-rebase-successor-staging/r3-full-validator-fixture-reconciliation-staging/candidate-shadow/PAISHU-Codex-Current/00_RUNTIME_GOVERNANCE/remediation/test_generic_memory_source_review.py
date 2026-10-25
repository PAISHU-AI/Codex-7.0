#!/usr/bin/env python3
"""Unit tests for generic_memory_source_review; fixture contents must not leak."""

from __future__ import annotations

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("generic_memory_source_review.py")
SPEC = importlib.util.spec_from_file_location("generic_memory_source_review", MODULE_PATH)
assert SPEC and SPEC.loader
REVIEW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REVIEW)


class GenericMemorySourceReviewTests(unittest.TestCase):
    def _write(self, root: Path, relative: str, content: bytes) -> None:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    def test_redacted_classification_and_exclusive_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            portable, live = base / "portable", base / "live"
            portable.mkdir(mode=0o700)
            live.mkdir(mode=0o700)
            portable_prose = b"PORTABLE-PRIVATE-PROSE-DO-NOT-PERSIST"
            live_prose = b"LIVE-PRIVATE-PROSE-DO-NOT-PERSIST"
            self._write(portable, "portable-only.md", portable_prose)
            self._write(live, "live-only.md", live_prose)
            self._write(portable, "shared.md", b"portable-version")
            self._write(live, "shared.md", b"live-version")
            self._write(portable, "skills/protected.md", b"portable-protected")
            self._write(live, "skills/protected.md", b"live-protected")
            self._write(portable, "secret.md", b'api_key=' + os.environ["PAISHU_API_KEY"].encode("utf-8"))
            self._write(portable, ".git/ignored", b"portable-git-entry")
            self._write(live, ".git/ignored", b"live-git-entry")

            document = REVIEW.review(str(portable.resolve()), str(live.resolve()))
            REVIEW.validate_document(
                document,
                {
                    "difference_count": 5,
                    "portable_only": 2,
                    "live_only": 1,
                    "same_path_conflict": 2,
                    "protected_categories": 1,
                },
            )
            encoded = json.dumps(document, ensure_ascii=True, sort_keys=True)
            for forbidden in (
                "PORTABLE-PRIVATE-PROSE-DO-NOT-PERSIST",
                "LIVE-PRIVATE-PROSE-DO-NOT-PERSIST",
                "portable-only.md",
                "live-only.md",
                "abcdefghijklmnopqrstuvwxyz123456",
            ):
                self.assertNotIn(forbidden, encoded)
            self.assertEqual(document["difference_summary"]["decisions"]["blocked_privacy"], 1)
            self.assertEqual(document["difference_summary"]["protected_categories"], 1)
            output = base / "review.json"
            digest = REVIEW.write_exclusive(document, str(output.resolve()))
            self.assertEqual(len(digest), 64)
            self.assertEqual(oct(output.stat().st_mode & 0o777), "0o600")
            with self.assertRaises(REVIEW.ReviewError):
                REVIEW.write_exclusive(document, str(output.resolve()))


if __name__ == "__main__":
    unittest.main()
