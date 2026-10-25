from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/ingest_status_aware.py"
SPEC = importlib.util.spec_from_file_location("ingest_status_aware", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class MarkerBoundCollectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.project = Path(self.temp.name)
        self.knowledge = self.project / "knowledge-retrieval"
        self.publish = self.knowledge / "10_GOVERNANCE/vector-publish"
        self.publish.mkdir(parents=True)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_marker(self, projections: list[dict[str, object]]) -> None:
        (self.knowledge / ".paihang-knowledge-root.json").write_text(
            json.dumps({"vector_projections": projections}), encoding="utf-8"
        )

    @staticmethod
    def active(collection: str) -> dict[str, object]:
        return {
            "collection": collection,
            "status": "active",
            "sole_active_collection": True,
        }

    def test_resolves_exactly_one_marker_bound_active_collection(self) -> None:
        current = "paihang-global-v4-siliconflow-qwen3-text06b"
        self.write_marker([self.active(current)])
        self.assertEqual(MODULE.resolve_collection(self.publish, self.project, None), current)

    def test_rejects_explicit_collection_mismatch(self) -> None:
        self.write_marker([self.active("paihang-global-v4-siliconflow-qwen3-text06b")])
        with self.assertRaisesRegex(RuntimeError, "does not match"):
            MODULE.resolve_collection(self.publish, self.project, "some-other-active-name")

    def test_rejects_retired_collection_even_when_explicit(self) -> None:
        self.write_marker([self.active("paihang-global-v4-siliconflow-qwen3-text06b")])
        with self.assertRaisesRegex(RuntimeError, "retired vector collection"):
            MODULE.resolve_collection(self.publish, self.project, "paihang-global-v2")

    def test_rejects_retired_collection_in_marker(self) -> None:
        self.write_marker([self.active("paihang-global-v3-siliconflow-qwen3vl")])
        with self.assertRaisesRegex(RuntimeError, "retired vector collection"):
            MODULE.resolve_collection(self.publish, self.project, None)

    def test_rejects_multiple_sole_active_collections(self) -> None:
        self.write_marker([self.active("current-a"), self.active("current-b")])
        with self.assertRaisesRegex(RuntimeError, "exactly one"):
            MODULE.resolve_collection(self.publish, self.project, None)

    def test_rejects_missing_registered_marker(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "not inside a registered knowledge root"):
            MODULE.resolve_collection(self.publish, self.project, None)


if __name__ == "__main__":
    unittest.main()
