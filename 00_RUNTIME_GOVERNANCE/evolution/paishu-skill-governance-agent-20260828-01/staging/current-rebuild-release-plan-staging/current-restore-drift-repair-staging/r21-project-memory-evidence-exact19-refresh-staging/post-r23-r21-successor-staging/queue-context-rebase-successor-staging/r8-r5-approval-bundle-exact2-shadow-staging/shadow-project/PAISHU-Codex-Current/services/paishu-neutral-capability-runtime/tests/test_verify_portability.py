from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INNER_ENV = "PAISHU_NEUTRAL_VERIFY_INNER"


def tree(root: Path) -> tuple[int, str]:
    hasher = hashlib.sha256()
    count = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise AssertionError(f"symlink forbidden: {path}")
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(root).as_posix().encode("utf-8")
        content = path.read_bytes()
        hasher.update(len(relative).to_bytes(8, "big"))
        hasher.update(relative)
        hasher.update(len(content).to_bytes(8, "big"))
        hasher.update(content)
        count += 1
    return count, hasher.hexdigest()


@unittest.skipIf(os.environ.get(INNER_ENV) == "1", "avoid recursive formal-verifier invocation")
class FormalVerifierPortabilityTests(unittest.TestCase):
    def test_exact_entrypoint_passes_in_isolated_formal_layout_without_writes(self) -> None:
        with tempfile.TemporaryDirectory(prefix="uals-formal-layout-") as raw:
            temp_root = Path(raw)
            service = temp_root / "formal-service"
            shutil.copytree(ROOT, service)
            before = tree(service)
            process = subprocess.run(
                [sys.executable, "-B", str(service / "verify.py")],
                cwd=service,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(service)},
                text=True,
                capture_output=True,
                check=False,
            )
            after = tree(service)
            self.assertEqual(process.returncode, 0, process.stderr)
            payload = json.loads(process.stdout)
            self.assertEqual(payload["status"], "pass")
            self.assertEqual(payload["root_mode"], "self-contained-formal-service")
            self.assertFalse(payload["external_evidence_read"])
            self.assertFalse(payload["writes_performed"])
            self.assertEqual(before, after)
            self.assertEqual(sorted(path.name for path in temp_root.iterdir()), ["formal-service"])


if __name__ == "__main__":
    unittest.main()
