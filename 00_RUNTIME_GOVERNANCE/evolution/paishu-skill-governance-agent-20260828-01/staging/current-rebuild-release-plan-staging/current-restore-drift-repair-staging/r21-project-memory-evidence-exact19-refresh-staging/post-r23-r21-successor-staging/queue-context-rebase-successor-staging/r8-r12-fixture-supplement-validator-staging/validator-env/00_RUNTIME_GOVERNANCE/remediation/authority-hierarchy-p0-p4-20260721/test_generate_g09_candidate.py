#!/usr/bin/env python3
"""Regression tests for staged G09 evidence/graph candidate validation."""

from __future__ import annotations

import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("generate_g09_candidate.py")
SPEC = importlib.util.spec_from_file_location("g09_candidate", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
candidate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(candidate)


class CandidateValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.original_root = candidate.ROOT
        candidate.ROOT = self.root
        graph = self.root / "docs/knowledge/project-graph.json"
        graph.parent.mkdir(parents=True)
        graph.write_bytes(b"old graph bytes\n")
        self.staged_graph = b"new graph bytes\n"

    def tearDown(self) -> None:
        candidate.ROOT = self.original_root
        self.temporary.cleanup()

    def test_evidence_for_graph_uses_staged_graph_bytes(self) -> None:
        evidence = [{
            "id": "ev.graph",
            "source": "docs/knowledge/project-graph.json",
            "source_hash": "sha256:" + hashlib.sha256(self.staged_graph).hexdigest(),
        }]
        errors = candidate.validate_candidate(
            evidence,
            [],
            {"nodes": [], "edges": []},
            {"docs/knowledge/project-graph.json": self.staged_graph},
        )
        self.assertEqual(errors, (0, 0))

    def test_wrong_staged_graph_hash_fails_closed(self) -> None:
        evidence = [{
            "id": "ev.graph",
            "source": "docs/knowledge/project-graph.json",
            "source_hash": "sha256:" + "0" * 64,
        }]
        errors = candidate.validate_candidate(
            evidence,
            [],
            {"nodes": [], "edges": []},
            {"docs/knowledge/project-graph.json": self.staged_graph},
        )
        self.assertEqual(errors, (1, 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
