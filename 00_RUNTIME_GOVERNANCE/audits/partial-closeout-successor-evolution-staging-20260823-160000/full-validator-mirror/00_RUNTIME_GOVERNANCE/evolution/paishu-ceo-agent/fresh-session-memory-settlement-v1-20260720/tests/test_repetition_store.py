from __future__ import annotations

import importlib.util
import json
import os
import sqlite3
import stat
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/repetition_store.py"
SPEC = importlib.util.spec_from_file_location("repetition_store", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def fingerprint(index: int = 1, run_id: str = "run-20260718-a") -> dict:
    return {
        "schema_version": MODULE.FINGERPRINT_SCHEMA,
        "event_id": f"event-20260718-{index:03d}",
        "run_id": run_id,
        "observed_at": f"2026-07-18T0{index % 9}:00:00+00:00",
        "goal_class": "runtime-audit",
        "output_type": "audit-packet",
        "workflow_steps": ["inventory", "audit", "verify"],
        "owner_capabilities": ["ceo-evidence-readiness-audit", "ceo-runtime-asset-governance"],
        "validation_status": "pass",
        "failure_category": None,
        "source_ref_hash": "sha256:" + f"{index:064x}",
        "sensitive_data_included": False,
    }


class RepetitionStoreTests(unittest.TestCase):
    def test_accepts_redacted_fingerprint(self) -> None:
        result = MODULE.validate_fingerprint(fingerprint())
        self.assertFalse(result["sensitive_data_included"])

    def test_rejects_unknown_raw_text_field(self) -> None:
        value = fingerprint()
        value["conversation_text"] = "private"
        with self.assertRaisesRegex(MODULE.StoreError, "unsupported fields"):
            MODULE.validate_fingerprint(value)

    def test_rejects_sensitive_flag(self) -> None:
        value = fingerprint()
        value["sensitive_data_included"] = True
        with self.assertRaisesRegex(MODULE.StoreError, "exclude sensitive"):
            MODULE.validate_fingerprint(value)

    def test_rejects_email_like_goal_instead_of_slug(self) -> None:
        value = fingerprint()
        value["goal_class"] = "person@example.com"
        with self.assertRaisesRegex(MODULE.StoreError, "goal_class"):
            MODULE.validate_fingerprint(value)

    def test_rejects_non_utc_timestamp(self) -> None:
        value = fingerprint()
        value["observed_at"] = "2026-07-18T08:00:00+08:00"
        with self.assertRaisesRegex(MODULE.StoreError, "UTC"):
            MODULE.validate_fingerprint(value)

    def test_rejects_naive_timestamp(self) -> None:
        value = fingerprint()
        value["observed_at"] = "2026-07-18T08:00:00"
        with self.assertRaisesRegex(MODULE.StoreError, "UTC"):
            MODULE.validate_fingerprint(value)

    def test_rejects_source_text_instead_of_hash(self) -> None:
        value = fingerprint()
        value["source_ref_hash"] = "the whole conversation"
        with self.assertRaisesRegex(MODULE.StoreError, "SHA-256"):
            MODULE.validate_fingerprint(value)

    def test_rejects_duplicate_owner_capability(self) -> None:
        value = fingerprint()
        value["owner_capabilities"] = ["ceo-evidence-readiness-audit", "ceo-evidence-readiness-audit"]
        with self.assertRaisesRegex(MODULE.StoreError, "must be unique"):
            MODULE.validate_fingerprint(value)

    def test_signature_normalizes_owner_order(self) -> None:
        first = MODULE.validate_fingerprint(fingerprint())
        second_value = fingerprint(2)
        second_value["owner_capabilities"] = list(reversed(second_value["owner_capabilities"]))
        second = MODULE.validate_fingerprint(second_value)
        self.assertEqual(MODULE.signature(first), MODULE.signature(second))

    def test_signature_changes_with_workflow(self) -> None:
        first = MODULE.validate_fingerprint(fingerprint())
        second_value = fingerprint(2)
        second_value["workflow_steps"] = ["inventory", "repair", "verify"]
        second = MODULE.validate_fingerprint(second_value)
        self.assertNotEqual(MODULE.signature(first), MODULE.signature(second))

    def test_initializes_private_database(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            self.assertEqual(stat.S_IMODE(database.stat().st_mode), 0o600)
            connection = MODULE.connect_existing(database, query_only=True)
            connection.close()

    def test_refuses_existing_database_on_init(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            database.write_bytes(b"owner data")
            with self.assertRaisesRegex(MODULE.StoreError, "already exists"):
                MODULE.initialize_database(database)
            self.assertEqual(database.read_bytes(), b"owner data")

    def test_rejects_symlink_database(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "target.sqlite3"
            target.write_bytes(b"")
            link = Path(temp) / "link.sqlite3"
            link.symlink_to(target)
            with self.assertRaisesRegex(MODULE.StoreError, "symlink"):
                MODULE.clean_database_path(link, must_exist=True)

    def test_rejects_broad_database_permissions(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            os.chmod(database, 0o644)
            with self.assertRaisesRegex(MODULE.StoreError, "permissions"):
                MODULE.connect_existing(database)

    def test_rejects_database_under_raw_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            sessions = Path(temp) / ".codex" / "sessions"
            sessions.mkdir(parents=True)
            with self.assertRaisesRegex(MODULE.StoreError, "raw session"):
                MODULE.clean_database_path(sessions / "repeat.sqlite3", must_exist=False)

    def test_records_one_fingerprint(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            expected = MODULE.signature(MODULE.validate_fingerprint(fingerprint()))
            self.assertEqual(MODULE.record_fingerprint(database, fingerprint()), expected)

    def test_rejects_duplicate_event(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            MODULE.record_fingerprint(database, fingerprint())
            value = fingerprint(2)
            value["event_id"] = fingerprint()["event_id"]
            with self.assertRaisesRegex(MODULE.StoreError, "duplicate"):
                MODULE.record_fingerprint(database, value)

    def test_rejects_duplicate_source_reference(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            MODULE.record_fingerprint(database, fingerprint())
            value = fingerprint(2)
            value["source_ref_hash"] = fingerprint()["source_ref_hash"]
            with self.assertRaisesRegex(MODULE.StoreError, "duplicate"):
                MODULE.record_fingerprint(database, value)

    def test_candidate_requires_three_occurrences_and_two_runs(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            MODULE.record_fingerprint(database, fingerprint(1, "run-20260718-a"))
            MODULE.record_fingerprint(database, fingerprint(2, "run-20260718-a"))
            MODULE.record_fingerprint(database, fingerprint(3, "run-20260718-b"))
            result = MODULE.candidates(database)
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["occurrences"], 3)
            self.assertEqual(result[0]["independent_runs"], 2)
            self.assertFalse(result[0]["promotion_authorized"])

    def test_no_candidate_with_one_run(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            for index in range(1, 4):
                MODULE.record_fingerprint(database, fingerprint(index, "run-20260718-a"))
            self.assertEqual(MODULE.candidates(database), [])

    def test_no_candidate_below_occurrence_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            MODULE.record_fingerprint(database, fingerprint(1, "run-20260718-a"))
            MODULE.record_fingerprint(database, fingerprint(2, "run-20260718-b"))
            self.assertEqual(MODULE.candidates(database), [])

    def test_rejects_weakened_candidate_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            MODULE.initialize_database(database)
            with self.assertRaisesRegex(MODULE.StoreError, "minimum_occurrences"):
                MODULE.candidates(database, minimum_occurrences=2, minimum_runs=2)

    def test_rejects_invalid_database_schema(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "repetition.sqlite3"
            connection = sqlite3.connect(database)
            connection.execute("CREATE TABLE unrelated(value TEXT)")
            connection.close()
            os.chmod(database, 0o600)
            with self.assertRaisesRegex(MODULE.StoreError, "invalid repetition database"):
                MODULE.connect_existing(database)

    def test_allows_redacted_failure_category(self) -> None:
        value = fingerprint()
        value["validation_status"] = "fail"
        value["failure_category"] = "route-drift"
        self.assertEqual(MODULE.validate_fingerprint(value)["failure_category"], "route-drift")


if __name__ == "__main__":
    unittest.main()
