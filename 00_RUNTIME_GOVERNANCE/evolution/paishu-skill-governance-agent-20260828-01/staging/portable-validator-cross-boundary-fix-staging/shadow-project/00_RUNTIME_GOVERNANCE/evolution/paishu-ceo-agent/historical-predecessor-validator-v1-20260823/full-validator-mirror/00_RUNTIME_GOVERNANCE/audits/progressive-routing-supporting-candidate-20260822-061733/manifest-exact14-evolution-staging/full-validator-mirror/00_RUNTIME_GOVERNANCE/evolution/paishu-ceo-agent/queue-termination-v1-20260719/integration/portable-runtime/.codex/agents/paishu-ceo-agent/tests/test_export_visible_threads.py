from __future__ import annotations

import importlib.util
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/export_visible_threads.py"
SPEC = importlib.util.spec_from_file_location("export_visible_threads", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)

CEO_ID = "019f747f-64eb-7631-bc75-760f24c17a09"


def sample_thread(agent_role: str = MODULE.AGENT_ROLE) -> dict:
    return {
        "id": CEO_ID,
        "agentRole": agent_role,
        "name": "CEO thread",
        "createdAt": 1,
        "updatedAt": 2,
        "turns": [
            {
                "id": "019f747f-64eb-7631-bc75-760f24c17a10",
                "items": [
                    {
                        "type": "userMessage",
                        "content": [
                            {"type": "text", "text": "audit runtime"},
                            {"type": "localImage", "path": "/private/image.png"},
                        ],
                    },
                    {"type": "reasoning", "summary": ["private"]},
                    {"type": "agentMessage", "phase": "commentary", "text": "checking"},
                    {"type": "agentMessage", "phase": "final_answer", "text": "complete"},
                ],
            }
        ],
    }


def approval(output: Path, ids: list[str] | None = None) -> dict:
    return {
        "schema_version": MODULE.APPROVAL_SCHEMA,
        "approved": True,
        "action_class": "A4",
        "source_methods": MODULE.SOURCE_METHODS,
        "output_realpath": str(output),
        "thread_ids": ids or [CEO_ID],
        "plan_digest": "sha256:" + "a" * 64,
        "data_leaves_device": False,
    }


class ExportVisibleThreadsTests(unittest.TestCase):
    def test_accepts_exact_a4_approval(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "archive.json"
            MODULE.validate_approval(approval(output), output, [CEO_ID])

    def test_rejects_non_a4_approval(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "archive.json"
            value = approval(output)
            value["action_class"] = "A2"
            with self.assertRaisesRegex(MODULE.ExportError, "A4"):
                MODULE.validate_approval(value, output, [CEO_ID])

    def test_rejects_output_approval_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "archive.json"
            value = approval(output)
            value["output_realpath"] = str(Path(temp) / "other.json")
            with self.assertRaisesRegex(MODULE.ExportError, "output_realpath"):
                MODULE.validate_approval(value, output, [CEO_ID])

    def test_rejects_thread_order_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "archive.json"
            second = "019f747f-64eb-7631-bc75-760f24c17a11"
            with self.assertRaisesRegex(MODULE.ExportError, "thread_ids"):
                MODULE.validate_approval(approval(output, [CEO_ID, second]), output, [second, CEO_ID])

    def test_rejects_data_leaving_device(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "archive.json"
            value = approval(output)
            value["data_leaves_device"] = True
            with self.assertRaisesRegex(MODULE.ExportError, "leaving the device"):
                MODULE.validate_approval(value, output, [CEO_ID])

    def test_rejects_duplicate_thread_ids(self) -> None:
        with self.assertRaisesRegex(MODULE.ExportError, "unique"):
            MODULE.validate_thread_ids([CEO_ID, CEO_ID])

    def test_rejects_malformed_thread_id_without_crashing(self) -> None:
        with self.assertRaisesRegex(MODULE.ExportError, "invalid thread ID"):
            MODULE.validate_thread_ids([["not", "hashable"]])

    def test_redacts_supported_secret_shapes(self) -> None:
        # Assemble fixtures at runtime so package secret scanners do not treat the
        # deliberately fake values in this test source as stored credentials.
        text = (
            "api_" + "key=supersecretvalue "
            + "Bear" + "er abcdefghijklmnopqrst "
            + "s" + "k-abcdefghijklmnopqr"
        )
        redacted, count = MODULE.redact_text(text)
        self.assertGreaterEqual(count, 3)
        self.assertNotIn("supersecretvalue", redacted)
        self.assertNotIn("abcdefghijklmnopqrst", redacted)

    def test_rejects_nul_in_visible_text(self) -> None:
        with self.assertRaisesRegex(MODULE.ExportError, "NUL"):
            MODULE.redact_text("hello\x00world")

    def test_rejects_oversized_visible_text(self) -> None:
        with mock.patch.object(MODULE, "MAX_MESSAGE_CHARS", 4):
            with self.assertRaisesRegex(MODULE.ExportError, "maximum size"):
                MODULE.redact_text("12345")

    def test_extracts_only_visible_ceo_messages(self) -> None:
        result = MODULE.extract_visible_thread(sample_thread(), CEO_ID)
        self.assertEqual([message["role"] for message in result["messages"]], ["user", "agent", "agent"])
        self.assertEqual(result["omitted_nontext_input_count"], 1)
        self.assertEqual(result["omitted_nonvisible_item_count"], 1)
        serialized = json.dumps(result)
        self.assertNotIn("private/image", serialized)
        self.assertNotIn("private\"", serialized)

    def test_rejects_non_ceo_thread(self) -> None:
        with self.assertRaisesRegex(MODULE.ExportError, "outside paishu-ceo-agent"):
            MODULE.extract_visible_thread(sample_thread("worker"), CEO_ID)

    def test_accepts_ceo_thread(self) -> None:
        self.assertEqual(MODULE.extract_visible_thread(sample_thread(), CEO_ID)["thread_id"], CEO_ID)

    def test_rejects_unknown_item_type(self) -> None:
        thread = sample_thread()
        thread["turns"][0]["items"].append({"type": "futureVisibleMessage", "text": "unknown"})
        with self.assertRaisesRegex(MODULE.ExportError, "unknown thread item type"):
            MODULE.extract_visible_thread(thread, CEO_ID)

    def test_rejects_unknown_agent_phase(self) -> None:
        thread = sample_thread()
        thread["turns"][0]["items"][2]["phase"] = "private"
        with self.assertRaisesRegex(MODULE.ExportError, "unsupported agent message phase"):
            MODULE.extract_visible_thread(thread, CEO_ID)

    def test_filters_inventory_to_ceo_agent_role(self) -> None:
        ceo = sample_thread()
        worker = sample_thread("worker")
        worker["id"] = "019f747f-64eb-7631-bc75-760f24c17a12"
        self.assertEqual(MODULE.ceo_threads([worker, ceo]), [ceo])

    def test_inventory_excludes_preview_paths_and_content(self) -> None:
        thread = sample_thread()
        thread.update({"preview": "secret preview", "cwd": "/private/project", "path": "/raw/session"})
        inventory = MODULE.safe_inventory([thread])
        serialized = json.dumps(inventory)
        self.assertNotIn("preview", serialized)
        self.assertNotIn("cwd", serialized)
        self.assertNotIn("session", serialized)

    def test_thread_list_explicitly_includes_subagent_sources(self) -> None:
        client = object.__new__(MODULE.AppServerClient)
        captured: list[dict] = []

        def request(method: str, params: dict) -> dict:
            captured.append({"method": method, "params": params})
            return {"data": [], "nextCursor": None}

        client.request = request
        self.assertEqual(client.list_threads(False), [])
        self.assertEqual(captured[0]["method"], "thread/list")
        self.assertIn("subAgent", captured[0]["params"]["sourceKinds"])
        self.assertIn("subAgentThreadSpawn", captured[0]["params"]["sourceKinds"])
        self.assertNotEqual(captured[0]["params"]["sourceKinds"], [])

    def test_thread_list_marks_archive_scope(self) -> None:
        client = object.__new__(MODULE.AppServerClient)
        client.request = lambda method, params: {"data": [{"id": CEO_ID}], "nextCursor": None}
        result = client.list_threads(True)
        self.assertTrue(result[0]["_archive_scope"])

    def test_build_export_is_archive_only(self) -> None:
        thread = MODULE.extract_visible_thread(sample_thread(), CEO_ID)
        result = MODULE.build_export([thread], "sha256:" + "a" * 64)
        self.assertTrue(result["archive_only"])
        self.assertFalse(result["restorable_runtime_state"])
        self.assertFalse(result["raw_session_access"])

    def test_rejects_oversized_total_export(self) -> None:
        thread = MODULE.extract_visible_thread(sample_thread(), CEO_ID)
        with mock.patch.object(MODULE, "MAX_TOTAL_CHARS", 1):
            with self.assertRaisesRegex(MODULE.ExportError, "total text size"):
                MODULE.build_export([thread], "sha256:" + "a" * 64)

    def test_writes_new_file_mode_0600(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "archive.json"
            MODULE.write_new_private_json(output, {"ok": True})
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
            self.assertEqual(json.loads(output.read_text()), {"ok": True})

    def test_never_overwrites_existing_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "archive.json"
            output.write_text("owner data", encoding="utf-8")
            with self.assertRaises((FileExistsError, MODULE.ExportError)):
                MODULE.write_new_private_json(output, {"ok": True})
            self.assertEqual(output.read_text(encoding="utf-8"), "owner data")

    def test_rejects_relative_output(self) -> None:
        with self.assertRaisesRegex(MODULE.ExportError, "absolute"):
            MODULE.canonical_new_output(Path("archive.json"))

    def test_rejects_output_inside_raw_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            sessions = Path(temp) / ".codex" / "sessions"
            sessions.mkdir(parents=True)
            with self.assertRaisesRegex(MODULE.ExportError, "raw Codex session"):
                MODULE.canonical_new_output(sessions / "archive.json")


if __name__ == "__main__":
    unittest.main()
