from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/execute_v4_ingest_allowlist.py"
SPEC = importlib.util.spec_from_file_location("execute_v4_ingest_allowlist", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class ExecuteV4IngestAllowlistTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.project = Path(self.temp.name) / "project"
        self.root = self.project / "knowledge-retrieval"
        self.publish = self.root / "10_GOVERNANCE/vector-publish"
        self.publish.mkdir(parents=True)
        self.source = self.publish / "approved.md"
        self.source.write_text("approved source body", encoding="utf-8")
        self.write_marker()
        self.write_manifest()
        self.env_file = Path(self.temp.name) / ".env"
        self.env_file.write_text(
            "\n".join([
                "DATABASE_URL=postgresql:///paishu_knowledge",
                "KNOWLEDGE_SERVICE_API_TOKEN=test-token",
                f"KNOWLEDGE_DEFAULT_COLLECTION={MODULE.V4_COLLECTION}",
                "EMBEDDING_PROVIDER=siliconflow",
                "EMBEDDING_MODEL=Qwen/Qwen3-Embedding-0.6B",
                "EMBEDDING_DIMENSIONS=768",
                "EMBEDDING_API_URL=https://api.siliconflow.cn/v1/embeddings",
            ]) + "\n",
            encoding="utf-8",
        )
        self.env_file.chmod(0o600)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_marker(self) -> None:
        marker = {
            "schema_version": "paishu/local-knowledge-root-v1",
            "id": "test-root",
            "exclude_globs": ["10_GOVERNANCE/vector-publish/**"],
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

    def write_manifest(self) -> None:
        digest = "sha256:" + hashlib.sha256(self.source.read_bytes()).hexdigest()
        rows = [
            'manifest_version: "2.0"',
            'purpose: "test"',
            "included:",
            '- file: "approved.md"',
            f'  publish_sha256: "{digest}"',
            '  title: "Approved Source"',
            '  status: "review"',
            '  retrieval_policy: "active-default-retrieval"',
            '  source_id: "approved-source"',
        ]
        (self.root / "10_GOVERNANCE/vector-publish-manifest.yml").write_text("\n".join(rows) + "\n", encoding="utf-8")

    def args(self, **overrides):
        class Args:
            pass
        args = Args()
        args.project_root = self.project
        args.env_file = self.env_file
        args.backup_dir = Path(self.temp.name) / "backups"
        args.service_url = "http://127.0.0.1:8765"
        preflight = MODULE.load_preflight_module().build_preflight(self.project)
        args.expected_allowlist_digest = preflight["allowlist_digest"]
        args.expected_marker_sha256 = preflight["marker_sha256"]
        args.expected_manifest_sha256 = preflight["manifest_sha256"]
        args.expected_entry_count = 1
        args.apply = False
        args.allow_remote_provider = False
        args.receipt = None
        for key, value in overrides.items():
            setattr(args, key, value)
        return args

    def test_dry_run_does_not_call_service_or_backup(self) -> None:
        with mock.patch.object(MODULE, "request_json") as request_json, mock.patch.object(MODULE, "create_validated_backup") as backup:
            result = MODULE.execute(self.args())
        self.assertFalse(result["applied"])
        self.assertEqual(result["entry_count"], 1)
        request_json.assert_not_called()
        backup.assert_not_called()

    def test_apply_requires_remote_provider_flag(self) -> None:
        with self.assertRaisesRegex(MODULE.IngestApplyError, "allow-remote-provider"):
            MODULE.execute(self.args(apply=True))

    def test_apply_upserts_only_allowlisted_document(self) -> None:
        calls = []
        service_manifest: dict[str, str] = {}

        def fake_request(method, service_url, path, *, token=None, payload=None, timeout=240):
            calls.append((method, path, payload))
            if path == "/health":
                return {"default_collection": MODULE.V4_COLLECTION}
            if path.startswith("/v1/documents/manifest"):
                return {"content_hashes": dict(service_manifest)}
            if path == "/v1/documents/upsert":
                self.assertEqual(payload["external_id"], "10_GOVERNANCE/vector-publish/approved.md")
                self.assertEqual(payload["title"], "Approved Source")
                self.assertEqual(payload["status"], "review")
                self.assertEqual(payload["metadata"]["source_id"], "approved-source")
                self.assertNotIn(str(self.project), json.dumps(payload["metadata"], sort_keys=True))
                service_manifest[payload["external_id"]] = hashlib.sha256(payload["content"].encode("utf-8")).hexdigest()
                return {
                    "document_id": "00000000-0000-0000-0000-000000000001",
                    "revision": 1,
                    "chunk_count": 1,
                    "content_changed": True,
                }
            raise AssertionError(path)

        with mock.patch.object(MODULE, "request_json", side_effect=fake_request), mock.patch.object(MODULE, "create_validated_backup", return_value=Path(self.temp.name) / "backup.dump"):
            with mock.patch.object(MODULE, "sha256_file", side_effect=lambda p: "sha256:backup" if str(p).endswith("backup.dump") else MODULE.hashlib.sha256(Path(p).read_bytes()).hexdigest().join(("sha256:", ""))):
                result = MODULE.execute(self.args(apply=True, allow_remote_provider=True))
        self.assertTrue(result["applied"])
        self.assertEqual(result["entry_count"], 1)
        self.assertEqual(result["upserted_or_refreshed"], 1)
        self.assertEqual(sum(1 for method, path, _ in calls if path == "/v1/documents/upsert"), 1)


if __name__ == "__main__":
    unittest.main()
