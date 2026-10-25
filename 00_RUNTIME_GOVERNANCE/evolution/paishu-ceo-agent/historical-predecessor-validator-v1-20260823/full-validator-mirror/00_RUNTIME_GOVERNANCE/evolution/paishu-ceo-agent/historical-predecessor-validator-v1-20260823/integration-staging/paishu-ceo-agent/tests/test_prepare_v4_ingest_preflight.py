from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/prepare_v4_ingest_preflight.py"
SPEC = importlib.util.spec_from_file_location("prepare_v4_ingest_preflight", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class PrepareV4IngestPreflightTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.project = Path(self.temp.name) / "project"
        self.root = self.project / "knowledge-retrieval"
        self.publish = self.root / "10_GOVERNANCE/vector-publish"
        self.publish.mkdir(parents=True)
        self.allowed = self.publish / "approved.md"
        self.allowed.write_text("SECRET-SOURCE-BODY-MUST-NOT-LEAK", encoding="utf-8")
        self.write_marker()
        self.write_manifest(["approved.md"])

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_marker(self) -> None:
        marker = {
            "schema_version": MODULE.MARKER_SCHEMA,
            "id": "test-knowledge-root",
            "metadata_globs": ["**/metadata.yml"],
            "exclude_globs": ["10_GOVERNANCE/vector-publish/**", "private/**"],
            "vector_projections": [{
                "id": MODULE.V4_COLLECTION,
                "collection": MODULE.V4_COLLECTION,
                "publish_root": "10_GOVERNANCE/vector-publish",
                "manifest": "10_GOVERNANCE/vector-publish-manifest.yml",
                "status": "active",
                "sole_active_collection": True,
            }],
        }
        (self.root / ".paishu-knowledge-root.json").write_text(json.dumps(marker), encoding="utf-8")

    def write_manifest(self, files: list[str]) -> None:
        rows = [
            'manifest_version: "2.0"',
            'purpose: "test"',
            "included:",
        ]
        for filename in files:
            path = self.publish / filename
            digest = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "sha256:" + "0" * 64
            rows.extend([f'- file: "{filename}"', f'  publish_sha256: "{digest}"'])
        (self.root / "10_GOVERNANCE/vector-publish-manifest.yml").write_text("\n".join(rows) + "\n", encoding="utf-8")

    def test_emits_only_redacted_source_bound_allowlist(self) -> None:
        result = MODULE.build_preflight(self.project)
        encoded = json.dumps(result, ensure_ascii=False, sort_keys=True)
        self.assertEqual(result["collection"], MODULE.V4_COLLECTION)
        self.assertEqual(result["entry_count"], 1)
        self.assertEqual(result["entries"][0]["relative_path"], "10_GOVERNANCE/vector-publish/approved.md")
        self.assertEqual(result["entries"][0]["mime_type"], "text/markdown")
        self.assertTrue(result["allowlist_digest"].startswith("sha256:"))
        self.assertNotIn("SECRET-SOURCE-BODY-MUST-NOT-LEAK", encoded)
        self.assertNotIn(str(self.project), encoded)

    def test_rejects_unlisted_requested_file_even_when_excluded(self) -> None:
        private = self.root / "private/unlisted.md"
        private.parent.mkdir()
        private.write_text("not in manifest", encoding="utf-8")
        with self.assertRaisesRegex(MODULE.PreflightError, "outside the publish manifest allowlist"):
            MODULE.build_preflight(self.project, requested_files=["private/unlisted.md"])

    def test_rejects_manifest_file_under_a_specific_marker_exclusion(self) -> None:
        hidden = self.publish / "private/hidden.md"
        hidden.parent.mkdir()
        hidden.write_text("excluded source", encoding="utf-8")
        self.write_manifest(["private/hidden.md"])
        marker_path = self.root / ".paishu-knowledge-root.json"
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
        marker["exclude_globs"].append("10_GOVERNANCE/vector-publish/private/**")
        marker_path.write_text(json.dumps(marker), encoding="utf-8")
        with self.assertRaisesRegex(MODULE.PreflightError, "excluded by marker policy"):
            MODULE.build_preflight(self.project)

    def test_rejects_empty_manifest(self) -> None:
        self.write_manifest([])
        with self.assertRaisesRegex(MODULE.PreflightError, "must not be empty"):
            MODULE.build_preflight(self.project)

    def test_rejects_missing_manifest_file(self) -> None:
        self.write_manifest(["missing.md"])
        with self.assertRaisesRegex(MODULE.PreflightError, "existing regular non-symlink file"):
            MODULE.build_preflight(self.project)

    def test_rejects_non_v4_projection(self) -> None:
        marker_path = self.root / ".paishu-knowledge-root.json"
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
        marker["vector_projections"][0]["collection"] = "paishu-global-v2"
        marker_path.write_text(json.dumps(marker), encoding="utf-8")
        with self.assertRaisesRegex(MODULE.PreflightError, "active sole v4 projection"):
            MODULE.build_preflight(self.project)


if __name__ == "__main__":
    unittest.main()
