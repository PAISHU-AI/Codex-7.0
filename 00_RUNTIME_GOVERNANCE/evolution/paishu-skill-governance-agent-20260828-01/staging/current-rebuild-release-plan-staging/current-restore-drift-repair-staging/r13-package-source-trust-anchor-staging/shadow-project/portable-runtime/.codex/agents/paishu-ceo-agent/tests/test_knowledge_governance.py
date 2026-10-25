from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/knowledge_governance.py"
SPEC = importlib.util.spec_from_file_location("knowledge_governance", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class KnowledgeGovernanceTests(unittest.TestCase):
    def test_discover_roots_ignores_runtime_audit_mirrors(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw) / "project"
            real = project / "knowledge-retrieval"
            mirror = project / "00_RUNTIME_GOVERNANCE/audits/run/full-validator-mirror/knowledge-retrieval"
            real.mkdir(parents=True)
            mirror.mkdir(parents=True)
            marker = {
                "schema_version": MODULE.MARKER_SCHEMA,
                "id": "project-knowledge",
                "metadata_globs": ["**/metadata.yml"],
                "exclude_globs": [],
                "vector_projections": [],
            }
            import json
            (real / MODULE.MARKER_NAME).write_text(json.dumps(marker), encoding="utf-8")
            (mirror / MODULE.MARKER_NAME).write_text(json.dumps(marker), encoding="utf-8")

            roots, findings = MODULE.discover_roots(project.resolve())

        self.assertEqual(["project-knowledge"], [root["id"] for root in roots])
        self.assertEqual([], findings)

    def test_publish_manifest_uses_service_external_id_and_normalized_content_hash(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw) / "project"
            root_path = project / "knowledge-retrieval"
            publish_root = root_path / "10_GOVERNANCE/vector-publish"
            source_asset = root_path / "06_RESEARCH/source-asset"
            publish_root.mkdir(parents=True)
            source_asset.mkdir(parents=True)
            (source_asset / "metadata.yml").write_text("id: source-asset\n", encoding="utf-8")
            publish = publish_root / "01_approved.md"
            publish.write_text("approved body\n", encoding="utf-8")
            manifest = root_path / "10_GOVERNANCE/vector-publish-manifest.yml"
            manifest.write_text(
                "\n".join([
                    'manifest_version: "2.0"',
                    'purpose: "test"',
                    "included:",
                    '- file: "01_approved.md"',
                    '  source_asset: "06_RESEARCH/source-asset"',
                    f'  source_asset_sha256: "{MODULE.sha256_tree(source_asset)}"',
                    f'  publish_sha256: "{MODULE.sha256_file(publish)}"',
                    '  title: "Approved"',
                    '  status: "active"',
                ]) + "\n",
                encoding="utf-8",
            )

            source_hashes, findings, count = MODULE.audit_manifest(
                {"id": "root", "root": root_path.resolve()},
                {
                    "id": "paishu-global-v4-siliconflow-qwen3-text06b",
                    "publish_root": "10_GOVERNANCE/vector-publish",
                    "manifest": "10_GOVERNANCE/vector-publish-manifest.yml",
                },
                project.resolve(),
            )

        self.assertEqual(count, 1)
        self.assertEqual(findings, [])
        self.assertEqual(
            source_hashes,
            {
                "10_GOVERNANCE/vector-publish/01_approved.md": hashlib.sha256(
                    "approved body".encode("utf-8")
                ).hexdigest()
            },
        )

    def test_unresolved_dashboard_states_can_prove_disabled_unknown_extras(self) -> None:
        documents = [
            {
                "source_uri": "file:///tmp/project/10_GOVERNANCE/vector-publish/source.md",
                "enabled": True,
            },
            {
                "source_uri": "legacy://opaque-document-id",
                "enabled": False,
            },
        ]

        states = MODULE.unresolved_dashboard_states(
            documents,
            {
                "10_GOVERNANCE/vector-publish/source.md",
                "legacy/extra.md",
            },
        )

        self.assertEqual([False], states)

    def test_unresolved_dashboard_states_preserve_enabled_unknown_extras(self) -> None:
        documents = [
            {
                "source_uri": "file:///tmp/project/10_GOVERNANCE/vector-publish/source.md",
                "enabled": True,
            },
            {
                "source_uri": "legacy://opaque-document-id",
                "enabled": True,
            },
        ]

        states = MODULE.unresolved_dashboard_states(
            documents,
            {
                "10_GOVERNANCE/vector-publish/source.md",
                "legacy/extra.md",
            },
        )

        self.assertEqual([True], states)

    def test_external_id_state_accepts_multiple_suffix_matches_only_when_state_agrees(self) -> None:
        external_id = "legacy/shared.md"
        documents = [
            {"source_uri": "file:///tmp/a/legacy/shared.md", "enabled": False},
            {"source_uri": "file:///tmp/b/legacy/shared.md", "enabled": False},
        ]

        self.assertIs(MODULE.external_id_state(external_id, documents), False)

        documents.append({"source_uri": "file:///tmp/c/legacy/shared.md", "enabled": True})
        self.assertIsNone(MODULE.external_id_state(external_id, documents))


if __name__ == "__main__":
    unittest.main()
