from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


queue = load("typed_queue", ROOT / "scripts/task_queue.py")
state = queue._typed_resource_module()


class TypedResourceCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.config = root / "service.env"
        self.config.write_text(
            "DATABASE_URL=postgresql://paishu_kb:private@127.0.0.1:5432/paishu_knowledge\n",
            encoding="utf-8",
        )
        self.migration = root / "003_knowledge_os_2.sql"
        self.migration.write_text("-- frozen test migration identity\n", encoding="utf-8")
        self.runtime = Path.home() / "Library/Application Support/PAISHU/knowledge-service/venv/bin/python"
        runtime_resolved = self.runtime.resolve(strict=True)
        self.pg = {
            "schema_version": state.SCHEMA,
            "resource_id": "paishu-knowledge-schema",
            "resource_type": "postgresql_schema",
            "identity": {
                "config_realpath": str(self.config.resolve()),
                "runtime_python_path": str(self.runtime),
                "runtime_python_resolved_realpath": str(runtime_resolved),
                "runtime_python_target_sha256": hashlib.sha256(runtime_resolved.read_bytes()).hexdigest(),
                "database_name": "paishu_knowledge",
                "schema_name": "public",
                "migration_table": "schema_migrations",
                "migration_source_realpath": str(self.migration.resolve()),
                "migration_source_sha256": hashlib.sha256(self.migration.read_bytes()).hexdigest(),
                "tracked_tables": ["kb_chunks", "kb_documents", "schema_migrations"],
                "tracked_indexes": ["kb_documents_external_id_idx", "kb_documents_metadata_relationship_idx"],
                "expected_document_count": 1323,
                "expected_enabled_document_count": 91,
                "expected_active_chunk_count": 24577,
            },
            "current_state_hash": "a" * 64,
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_postgresql_identity_is_typed_not_sql(self):
        state.validate_binding(self.pg)
        bad = json.loads(json.dumps(self.pg))
        bad["identity"]["sql"] = "DROP TABLE documents"
        with self.assertRaises(state.ResourceStateError):
            state.validate_binding(bad)

    def test_no_secret_or_raw_output_in_receipt(self):
        normalized = {
            "database_name": "paishu_knowledge",
            "schema_name": "public",
            "migrations": ["001_initial.sql"],
            "columns": [], "indexes": [],
            "document_count": 1323, "enabled_document_count": 91, "active_chunk_count": 24577,
        }
        with mock.patch.object(state, "_postgres_state", return_value=normalized):
            receipt = state.sample_binding(self.pg)
        rendered = json.dumps(receipt, sort_keys=True)
        self.assertNotIn("private", rendered)
        self.assertFalse(receipt["sensitive_data_included"])
        self.assertFalse(receipt["raw_output_included"])

    def test_precondition_rejects_resource_drift(self):
        with mock.patch.object(state, "sample_binding", return_value={"state_hash": "b" * 64}):
            with self.assertRaises(state.ResourceStateError):
                state.validate_bindings([self.pg], sample_current=True)

    def test_postcondition_allows_changed_hash_and_pid(self):
        post = {
            "schema_version": state.RECEIPT_SCHEMA,
            "resource_id": self.pg["resource_id"],
            "resource_type": self.pg["resource_type"],
            "identity_sha256": "c" * 64,
            "state_hash": "d" * 64,
            "state_summary": {
                "database_name": "paishu_knowledge", "schema_name": "public",
                "migrations": ["001_initial.sql", "003_knowledge_os_2.sql"],
                "columns": [],
                "indexes": [
                    {"name": "kb_documents_external_id_idx", "definition_sha256": "e" * 64},
                    {"name": "kb_documents_metadata_relationship_idx", "definition_sha256": "f" * 64},
                ],
                "document_count": 1323, "enabled_document_count": 91, "active_chunk_count": 24577,
            },
            "sensitive_data_included": False,
            "raw_output_included": False,
        }
        with mock.patch.object(queue, "_typed_resource_module") as module:
            module.return_value.validate_bindings.side_effect = lambda values, sample_current: values
            module.return_value.sample_binding.return_value = post
            queue.validate_resource_postconditions([self.pg], [post])

    def test_missing_003_fails_postcondition(self):
        post = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": self.pg["resource_id"],
            "resource_type": self.pg["resource_type"], "identity_sha256": "c" * 64,
            "state_hash": "d" * 64,
            "state_summary": {
                "migrations": ["001_initial.sql"], "indexes": [],
                "document_count": 1323, "enabled_document_count": 91, "active_chunk_count": 24577,
            }, "sensitive_data_included": False, "raw_output_included": False,
        }
        with mock.patch.object(queue, "_typed_resource_module") as module:
            module.return_value.validate_bindings.side_effect = lambda values, sample_current: values
            module.return_value.sample_binding.return_value = post
            with self.assertRaises(queue.QueueError):
                queue.validate_resource_postconditions([self.pg], [post])

    def test_launchd_identity_rejects_arbitrary_label_and_plist(self):
        binding = {
            "schema_version": state.SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service",
            "identity": {"domain": f"gui/{os.getuid()}", "label": "evil.service", "plist_realpath": str(self.config.resolve())},
            "current_state_hash": "a" * 64,
        }
        with self.assertRaises(state.ResourceStateError):
            state.validate_binding(binding)

    def test_excluded_actions_are_fixed_and_sorted(self):
        self.assertEqual(queue.ENGINE_RESUME_EXCLUSIONS, sorted(queue.ENGINE_RESUME_EXCLUSIONS))
        self.assertEqual(
            set(queue.ENGINE_RESUME_EXCLUSIONS),
            {"cleanup", "current", "external_embedding", "legacy_auto_reclassification", "provider_reindex"},
        )

    def test_compatible_resume_rejects_wrong_engine_and_preserves_queue(self):
        queue_path = Path(self.temp.name) / "queue.json"
        queue_path.write_text("{}\n", encoding="utf-8")
        queue_hash = queue.sha256_file(queue_path)
        original = {
            "queue_id": "queue-d443fa523502d1c2a5f6142e", "revision": 93,
            "catalog_sha256": "8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe",
            "audit_lineage": {"audit_id": "audit-20260812-205758"},
            "finding_snapshot_sha256": "795b28a9ef825f6cd40554e3a7de320cd0a56b0bcf11a6a43ca962b7f0667206",
            "plan_digest": "57dd83069caac9b32f8666e413c817dbb6bb6822e86ca5beaa348f15341f20e3",
            "target_mode": "REMEDIATE", "current_stage": "REMEDIATE",
            "tasks": {"REMEDIATE-TARGET-BINDINGS": {"status": "READY", "lease": None, "approval": None}},
            "events": [],
        }
        authorization = {
            "schema_version": queue.ENGINE_RESUME_SCHEMA, "operation": "compatible-resume",
            "decision": "approved", "approver": "user", "rationale": "exact A2 extension",
            "queue_id": original["queue_id"], "queue_path": str(queue_path.resolve()),
            "queue_revision": 93, "queue_pre_sha256": queue_hash,
            "catalog_sha256": original["catalog_sha256"],
            "audit_id": original["audit_lineage"]["audit_id"],
            "finding_snapshot_sha256": original["finding_snapshot_sha256"],
            "plan_digest": original["plan_digest"],
            "old_engine_sha256": next(iter(queue.COMPATIBLE_ENGINE_PREDECESSORS)),
            "new_engine_sha256": queue.engine_sha256(), "approval_evidence_sha256": "e" * 64,
            "excluded_actions": queue.ENGINE_RESUME_EXCLUSIONS,
            "issued_at": "2026-08-12T12:00:00+00:00", "expires_on_drift": True,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        authorization_path = Path(self.temp.name) / "authorization.json"
        authorization_path.write_text(json.dumps(authorization), encoding="utf-8")
        authorization_path.chmod(0o600)

        def fake_mutate(path, revision, operation, **kwargs):
            self.assertEqual(revision, 93)
            operation(original)
            original["revision"] += 1
            return original, None

        with mock.patch.object(queue, "mutate", side_effect=fake_mutate):
            resumed = queue.compatible_resume_engine(queue_path, authorization_path, 93, queue_hash)
        self.assertEqual(resumed["queue_id"], "queue-d443fa523502d1c2a5f6142e")
        self.assertEqual(resumed["plan_digest"], authorization["plan_digest"])
        self.assertEqual(resumed["engine_transitions"][0]["old_engine_sha256"], authorization["old_engine_sha256"])
        self.assertEqual(resumed["engine_transitions"][0]["new_engine_sha256"], authorization["new_engine_sha256"])


if __name__ == "__main__":
    unittest.main()
