from __future__ import annotations

from contextlib import contextmanager
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/knowledge_governance.py"
SPEC = importlib.util.spec_from_file_location("knowledge_governance", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


TEST_TOKEN = "r23-fixed-test-token"


class _KnowledgeHandler(BaseHTTPRequestHandler):
    def log_message(self, *_args) -> None:
        return

    def _reply(self, status: int, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._reply(200, b'{"status":"ok"}')
        elif self.path == "/protected":
            if self.headers.get("X-PAISHU-KB-Token") == TEST_TOKEN:
                self._reply(200, b'{"authorized":true}')
            else:
                self._reply(401, b'{"detail":"unauthorized"}')
        elif self.path == "/v1/collections":
            self._reply(200, b'{"collections":[{"slug":"paishu-global-v4-siliconflow-qwen3-text06b"}]}')
        elif self.path == "/v1/dashboard":
            self._reply(200, b'{"enabled_documents":91,"documents":[]}')
        elif self.path.startswith("/v1/documents/manifest"):
            self._reply(200, b'{"collection_slug":"paishu-global-v4-siliconflow-qwen3-text06b","content_hashes":{}}')
        elif self.path == "/error":
            self._reply(502, b"")
        elif self.path == "/invalid":
            self._reply(200, b"not-json")
        elif self.path == "/redirect-external":
            self.send_response(302)
            self.send_header("Location", "http://example.com/")
            self.end_headers()
        elif self.path == "/redirect-userinfo":
            self.send_response(302)
            self.send_header("Location", "http://user:pass@example.com/")
            self.end_headers()
        else:
            self._reply(404, b'{"detail":"not found"}')


class _PoisonProxyHandler(BaseHTTPRequestHandler):
    hits = 0

    def log_message(self, *_args) -> None:
        return

    def do_GET(self) -> None:
        type(self).hits += 1
        self.send_response(502)
        self.send_header("Content-Length", "0")
        self.end_headers()


@contextmanager
def _server(handler):
    service = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=service.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{service.server_port}"
    finally:
        service.shutdown()
        service.server_close()
        thread.join(timeout=3)


@contextmanager
def _poison_proxy(proxy: str, *, lowercase: bool = False, poison_no_proxy: bool = False):
    names = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "all_proxy", "no_proxy")
    before = {name: os.environ.get(name) for name in names}
    try:
        for name in names:
            os.environ.pop(name, None)
        selected = ("http_proxy", "https_proxy", "all_proxy") if lowercase else ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")
        for name in selected:
            os.environ[name] = proxy
        os.environ["NO_PROXY"] = "invalid.example" if poison_no_proxy else ""
        os.environ["no_proxy"] = os.environ["NO_PROXY"]
        yield
    finally:
        for name, value in before.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


class KnowledgeGovernanceTests(unittest.TestCase):
    def test_markdown_metadata_stops_at_first_frontmatter_block(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "knowledge.md"
            path.write_text(
                "---\nid: KB-NEW\nsource_ref: source/current.md\n---\n\n"
                "# Body\n\n---\nid: LEGACY-ID\nsource_ref: /missing/legacy.pdf\n---\n",
                encoding="utf-8",
            )
            scalars, lists = MODULE.top_level_yaml(path)

        self.assertEqual("KB-NEW", scalars["id"])
        self.assertEqual("source/current.md", scalars["source_ref"])
        self.assertEqual({}, lists)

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

    def _explicit_audit_fixture(self, raw: str) -> tuple[Path, dict, dict, Path, Path]:
        project = Path(raw) / "project"
        root_path = project / "knowledge-retrieval"
        document = root_path / "10_知识文档_KB/approved.md"
        document.parent.mkdir(parents=True)
        document.write_text("approved body\n", encoding="utf-8")
        manifest = root_path / "10_GOVERNANCE/vector-publish-current-manifest.json"
        manifest.parent.mkdir(parents=True)
        payload = {
            "schema_version": "paishu/vector-audit-manifest-v1",
            "collection": "paishu-global-v4-siliconflow-qwen3-text06b",
            "owner": "PAISHU",
            "access_tier": "internal",
            "document_count": 1,
            "documents": [{
                "external_id": "KB-APPROVED.md",
                "knowledge_id": "KB-APPROVED",
                "canonical_document": "10_知识文档_KB/approved.md",
                "sha256": MODULE.sha256_file(document),
                "status": "active",
                "access_tier": "internal",
            }],
        }
        manifest.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        root = {"id": "root", "root": root_path.resolve()}
        projection = {
            "id": "paishu-global-v4-siliconflow-qwen3-text06b",
            "collection": "paishu-global-v4-siliconflow-qwen3-text06b",
            "publish_root": "10_GOVERNANCE/vector-publish",
            "manifest": "10_GOVERNANCE/vector-publish-manifest.yml",
            "audit_manifest": "10_GOVERNANCE/vector-publish-current-manifest.json",
            "owner": "PAISHU",
            "access_tier": "internal",
        }
        return project, root, projection, manifest, document

    def test_explicit_audit_manifest_uses_stable_external_id_and_raw_hash(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project, root, projection, _, document = self._explicit_audit_fixture(raw)
            source_hashes, findings, count = MODULE.audit_manifest(root, projection, project)
            expected_hash = MODULE.sha256_file(document)[7:]
        self.assertEqual(1, count)
        self.assertEqual([], findings)
        self.assertEqual({"KB-APPROVED.md": expected_hash}, source_hashes)

    def test_explicit_audit_manifest_rejects_duplicate_external_id(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project, root, projection, manifest, _ = self._explicit_audit_fixture(raw)
            payload = json.loads(manifest.read_text(encoding="utf-8"))
            payload["documents"].append({**payload["documents"][0], "knowledge_id": "KB-SECOND"})
            payload["document_count"] = 2
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            _, findings, _ = MODULE.audit_manifest(root, projection, project)
        self.assertIn("KG-AUDIT-MANIFEST-DUPLICATE", {row["code"] for row in findings})

    def test_explicit_audit_manifest_rejects_canonical_path_escape(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project, root, projection, manifest, _ = self._explicit_audit_fixture(raw)
            payload = json.loads(manifest.read_text(encoding="utf-8"))
            payload["documents"][0]["canonical_document"] = "../outside.md"
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            _, findings, _ = MODULE.audit_manifest(root, projection, project)
        self.assertIn("KG-AUDIT-DOCUMENT-PATH-INVALID", {row["code"] for row in findings})

    def test_explicit_audit_manifest_rejects_symlink_and_missing_document(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project, root, projection, manifest, document = self._explicit_audit_fixture(raw)
            target = document.with_name("target.md")
            document.rename(target)
            document.symlink_to(target)
            _, symlink_findings, _ = MODULE.audit_manifest(root, projection, project)
            document.unlink()
            _, missing_findings, _ = MODULE.audit_manifest(root, projection, project)
        self.assertIn("KG-AUDIT-DOCUMENT-MISSING", {row["code"] for row in symlink_findings})
        self.assertIn("KG-AUDIT-DOCUMENT-MISSING", {row["code"] for row in missing_findings})

    def test_explicit_audit_manifest_rejects_raw_sha_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project, root, projection, _, document = self._explicit_audit_fixture(raw)
            document.write_text("changed\n", encoding="utf-8")
            _, findings, _ = MODULE.audit_manifest(root, projection, project)
        self.assertIn("KG-AUDIT-DOCUMENT-HASH-MISMATCH", {row["code"] for row in findings})

    def test_marker_without_audit_manifest_preserves_legacy_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw) / "project"
            root_path = project / "knowledge-retrieval"
            root_path.mkdir(parents=True)
            marker = {
                "schema_version": MODULE.MARKER_SCHEMA,
                "id": "project-knowledge",
                "metadata_globs": ["**/metadata.yml"],
                "exclude_globs": [],
                "vector_projections": [{
                    "id": "paishu-global-v4-siliconflow-qwen3-text06b",
                    "collection": "paishu-global-v4-siliconflow-qwen3-text06b",
                    "publish_root": "10_GOVERNANCE/vector-publish",
                    "manifest": "10_GOVERNANCE/vector-publish-manifest.yml",
                }],
            }
            path = root_path / MODULE.MARKER_NAME
            path.write_text(json.dumps(marker), encoding="utf-8")
            normalized = MODULE.validate_marker(path, project.resolve())
        self.assertIsNone(normalized["vector_projections"][0]["audit_manifest"])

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

    def test_request_json_bypasses_http_proxy_for_loopback(self) -> None:
        with _server(_KnowledgeHandler) as service, _server(_PoisonProxyHandler) as proxy:
            _PoisonProxyHandler.hits = 0
            with _poison_proxy(proxy):
                self.assertEqual("ok", MODULE.request_json(service, "/health", None, 2)["status"])
            self.assertEqual(0, _PoisonProxyHandler.hits)

    def test_request_json_bypasses_lowercase_proxy_for_loopback(self) -> None:
        with _server(_KnowledgeHandler) as service, _server(_PoisonProxyHandler) as proxy:
            _PoisonProxyHandler.hits = 0
            with _poison_proxy(proxy, lowercase=True):
                self.assertEqual("ok", MODULE.request_json(service, "/health", None, 2)["status"])
            self.assertEqual(0, _PoisonProxyHandler.hits)

    def test_request_json_ignores_poisoned_no_proxy_for_loopback(self) -> None:
        with _server(_KnowledgeHandler) as service, _server(_PoisonProxyHandler) as proxy:
            _PoisonProxyHandler.hits = 0
            with _poison_proxy(proxy, poison_no_proxy=True):
                self.assertEqual("ok", MODULE.request_json(service, "/health", None, 2)["status"])
            self.assertEqual(0, _PoisonProxyHandler.hits)

    def test_request_json_supports_localhost_loopback(self) -> None:
        with _server(_KnowledgeHandler) as service:
            localhost = service.replace("127.0.0.1", "localhost")
            self.assertEqual("ok", MODULE.request_json(localhost, "/health", None, 2)["status"])

    def test_request_json_sends_token_without_emitting_it(self) -> None:
        with _server(_KnowledgeHandler) as service:
            self.assertTrue(MODULE.request_json(service, "/protected", TEST_TOKEN, 2)["authorized"])

    def test_request_json_preserves_http_error_status(self) -> None:
        with _server(_KnowledgeHandler) as service:
            with self.assertRaisesRegex(MODULE.GovernanceError, "HTTP 502"):
                MODULE.request_json(service, "/error", None, 2)

    def test_request_json_rejects_redirect_to_non_loopback(self) -> None:
        with _server(_KnowledgeHandler) as service, _server(_PoisonProxyHandler) as proxy:
            _PoisonProxyHandler.hits = 0
            with _poison_proxy(proxy):
                with self.assertRaisesRegex(MODULE.GovernanceError, "loopback"):
                    MODULE.request_json(service, "/redirect-external", None, 2)
            self.assertEqual(0, _PoisonProxyHandler.hits)

    def test_request_json_rejects_redirect_with_userinfo(self) -> None:
        with _server(_KnowledgeHandler) as service, _server(_PoisonProxyHandler) as proxy:
            _PoisonProxyHandler.hits = 0
            with _poison_proxy(proxy):
                with self.assertRaisesRegex(MODULE.GovernanceError, "loopback"):
                    MODULE.request_json(service, "/redirect-userinfo", None, 2)
            self.assertEqual(0, _PoisonProxyHandler.hits)

    def test_live_snapshot_reads_exact_four_routes(self) -> None:
        with _server(_KnowledgeHandler) as service, tempfile.TemporaryDirectory() as raw:
            env_file = Path(raw) / ".env"
            env_file.write_text("KNOWLEDGE_SERVICE_API_TOKEN=" + TEST_TOKEN + "\n", encoding="utf-8")
            snapshot = MODULE.live_snapshot(service, "paishu-global-v4-siliconflow-qwen3-text06b", env_file, 2)
        self.assertEqual(["collections", "dashboard", "health", "manifests"], sorted(snapshot))

    def test_live_snapshot_preserves_91_record_and_collection_shape(self) -> None:
        with _server(_KnowledgeHandler) as service:
            dashboard = MODULE.request_json(service, "/v1/dashboard", TEST_TOKEN, 2)
            collections = MODULE.request_json(service, "/v1/collections", TEST_TOKEN, 2)
        self.assertEqual(91, dashboard["enabled_documents"])
        self.assertEqual("paishu-global-v4-siliconflow-qwen3-text06b", collections["collections"][0]["slug"])

    def test_loopback_suffix_hostname_is_rejected(self) -> None:
        with self.assertRaisesRegex(MODULE.GovernanceError, "loopback"):
            MODULE.loopback_service_url("http://127.0.0.1.evil.example:8765")

    def test_invalid_json_remains_redacted(self) -> None:
        with _server(_KnowledgeHandler) as service:
            with self.assertRaisesRegex(MODULE.GovernanceError, "unavailable"):
                MODULE.request_json(service, "/invalid", None, 2)


class KnowledgeScanPruning(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve()
  self.real=self.root/'knowledge';self.real.mkdir();self.excluded=self.root/'00_RUNTIME_GOVERNANCE/evolution';self.excluded.mkdir(parents=True)
  marker={'schema_version':MODULE.MARKER_SCHEMA,'id':'real','metadata_globs':['**/metadata.yml'],'exclude_globs':[],'vector_projections':[]}
  (self.real/MODULE.MARKER_NAME).write_text(json.dumps(marker));(self.excluded/MODULE.MARKER_NAME).write_text(json.dumps(marker))
 def guard(self):
  original=os.scandir;blocked=self.excluded
  def scan(path):
   if Path(path)==blocked:raise AssertionError('excluded directory enumerated')
   return original(path)
  return patch('os.scandir',side_effect=scan)
 def test_root_discovery_prunes_before_io(self):
  with self.guard():roots,findings=MODULE.discover_roots(self.root)
  self.assertEqual(['real'],[r['id'] for r in roots]);self.assertEqual([],findings)
 def test_unregistered_metadata_prunes_before_io(self):
  other=self.root/'unregistered';other.mkdir();(other/'metadata.yml').write_text('id: other');(self.excluded/'metadata.yml').write_text('id: excluded')
  with self.guard():findings=MODULE.find_unregistered_candidates(self.root,[{'root':self.real}])
  self.assertEqual(['unregistered'],findings[0]['evidence']['candidate_parents'])
 def test_symlink_directory_not_traversed(self):
  (self.root/'alias').symlink_to(self.real,target_is_directory=True)
  roots,findings=MODULE.discover_roots(self.root)
  self.assertEqual(['real'],[r['id'] for r in roots]);self.assertEqual([],findings)
 def test_permission_failure_not_success(self):
  original=os.scandir
  def scan(path):
   if Path(path)==self.real:raise PermissionError('fixture denied')
   return original(path)
  with patch('os.scandir',side_effect=scan), self.assertRaises(OSError):MODULE.discover_roots(self.root)


if __name__ == "__main__":
    unittest.main()
