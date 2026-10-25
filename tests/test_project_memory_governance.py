#!/usr/bin/env python3
"""Regression checks for the canonical project-memory and KG validators."""

from __future__ import annotations

import json
import hashlib
import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
MEMORY_AUDIT = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs"
EVIDENCE_AUDIT_PATH = PROJECT / "scripts/audit_project_memory_evidence.py"
EVIDENCE_AUDIT_SPEC = importlib.util.spec_from_file_location(
    "audit_project_memory_evidence", EVIDENCE_AUDIT_PATH
)
assert EVIDENCE_AUDIT_SPEC and EVIDENCE_AUDIT_SPEC.loader
EVIDENCE_AUDIT = importlib.util.module_from_spec(EVIDENCE_AUDIT_SPEC)
EVIDENCE_AUDIT_SPEC.loader.exec_module(EVIDENCE_AUDIT)


class ProjectMemoryGovernanceTests(unittest.TestCase):
    @staticmethod
    def _run_audit(project: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["node", str(MEMORY_AUDIT), "--cwd", str(project), "--knowledge"],
            check=False,
            capture_output=True,
            text=True,
            env={**os.environ},
        )

    def test_portable_project_memory_audit_accepts_governed_invalidations(self) -> None:
        result = self._run_audit(PROJECT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["memoryEvidence"]["invalid"], [])
        self.assertEqual(payload["docsWithoutMetadata"], [])
        self.assertEqual(payload["docsMissingFromIndex"], [])
        self.assertEqual(payload["knowledgeGraph"]["invalid"], [])

    @staticmethod
    def _volatile_manifest_record() -> dict[str, object]:
        return {
            "id": "ev.test.volatile",
            "captured_at": "2026-07-20T08:00:00Z",
            "source": "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",
            "source_hash": "sha256:" + "0" * 64,
            "summary": "A generated projection must not become durable active evidence.",
            "linked_ids": ["runtime.manifest"],
            "sensitivity": "normal",
            "_line": 1,
        }

    def test_evidence_audit_rejects_active_volatile_manifest_source(self) -> None:
        record = self._volatile_manifest_record()
        findings = EVIDENCE_AUDIT.audit_evidence([record], set())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["severity"], "error")
        self.assertIn("volatile generated projection", findings[0]["error"])

    def test_evidence_audit_keeps_invalidated_volatile_manifest_as_history(self) -> None:
        record = self._volatile_manifest_record()
        findings = EVIDENCE_AUDIT.audit_evidence([record], {str(record["id"])})
        self.assertEqual(findings, [])

    def test_evidence_audit_rejects_non_sha256_active_source_hash(self) -> None:
        record = self._volatile_manifest_record()
        record["id"] = "ev.test.bad-hash"
        record["source"] = "AGENTS.md"
        record["source_hash"] = "unknown"
        findings = EVIDENCE_AUDIT.audit_evidence([record], set())
        self.assertEqual(len(findings), 1)
        self.assertIn("must be sha256", findings[0]["error"])

    def test_invalidation_evidence_resolves_migrated_current_delivery(self) -> None:
        self.assertTrue(
            EVIDENCE_AUDIT.invalidation_evidence_exists("PAISHU-Codex-Current.SHA256.txt")
        )
        self.assertTrue(
            EVIDENCE_AUDIT.invalidation_evidence_exists(
                "PAISHU-Codex-Current/Current.system-prompt-runtime.md"
            )
        )
        self.assertTrue(
            EVIDENCE_AUDIT.invalidation_evidence_exists(
                "输出/资产包/Current/PAISHU-Codex-Current.zip"
            )
        )
        self.assertFalse(
            EVIDENCE_AUDIT.invalidation_evidence_exists(
                "PAISHU-Codex-Current/does-not-exist.md"
            )
        )

    def test_invalidation_evidence_resolves_governed_v7_renames(self) -> None:
        for retired, replacement in EVIDENCE_AUDIT.RETIRED_SOURCE_REPLACEMENTS.items():
            self.assertFalse((PROJECT / retired).exists(), retired)
            self.assertTrue((PROJECT / replacement).is_file(), replacement)
            self.assertTrue(EVIDENCE_AUDIT.invalidation_evidence_exists(retired))

    def test_invalidation_evidence_does_not_guess_unregistered_rename(self) -> None:
        self.assertFalse(
            EVIDENCE_AUDIT.invalidation_evidence_exists(
                "docs/V5.0_BILINGUAL_USER_MANUAL.md"
            )
        )

    def test_project_memory_audit_rejects_stale_graph_evidence_hash(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            (project / ".ai_project.md").write_text("# Test project\n", encoding="utf-8")
            for directory in (
                "docs/architecture",
                "docs/features",
                "docs/api",
                "docs/database",
                "docs/desktop",
                "docs/deployment",
                "docs/decisions",
                "docs/maintenance/debug-reports",
                "docs/memory/evidence",
                "docs/knowledge",
            ):
                (project / directory).mkdir(parents=True, exist_ok=True)

            metadata = (
                "# Test\n\n## Read When\nTest.\n\n## Owner\nTest.\n\n"
                "## Update Trigger\nTest.\n\n## Validation\nTest.\n"
            )
            markdown_files = (
                "docs/project-structure.md",
                "docs/roadmap.md",
                "docs/memory/README.md",
                "docs/knowledge/graph-schema.md",
                "docs/knowledge/graph-index.md",
            )
            for relative in markdown_files:
                (project / relative).write_text(metadata, encoding="utf-8")

            (project / "docs/memory/retrieval-index.json").write_text(
                '{"entries": []}\n', encoding="utf-8"
            )
            (project / "docs/memory/evidence/index.jsonl").write_text("", encoding="utf-8")
            (project / "docs/memory/invalidations.jsonl").write_text("", encoding="utf-8")
            evidence = project / "evidence.txt"
            evidence.write_text("governed\n", encoding="utf-8")
            source_hash = "sha256:" + hashlib.sha256(evidence.read_bytes()).hexdigest()
            graph = {
                "schema_version": "1.1",
                "generated_at": "2026-07-17T00:00:00+08:00",
                "activation": "KG2",
                "nodes": [
                    {
                        "id": "config.test",
                        "type": "config",
                        "name": "Test configuration",
                        "summary": "Test configuration evidence.",
                        "evidence": ["evidence.txt"],
                        "status": "active",
                        "valid_from": "2026-07-17",
                        "valid_to": None,
                        "last_verified": "2026-07-17T00:00:00+08:00",
                        "source_hash": source_hash,
                    }
                ],
                "edges": [],
            }
            (project / "docs/knowledge/project-graph.json").write_text(
                json.dumps(graph), encoding="utf-8"
            )
            indexed = [
                *markdown_files,
                "docs/memory/retrieval-index.json",
                "docs/memory/evidence/index.jsonl",
                "docs/memory/invalidations.jsonl",
                "docs/knowledge/project-graph.json",
            ]
            (project / "docs/INDEX.md").write_text("\n".join(indexed) + "\n", encoding="utf-8")

            valid = self._run_audit(project)
            self.assertEqual(valid.returncode, 0, valid.stdout + valid.stderr)

            evidence.write_text("tampered\n", encoding="utf-8")
            invalid = self._run_audit(project)
            self.assertEqual(invalid.returncode, 1, invalid.stdout + invalid.stderr)
            payload = json.loads(invalid.stdout)
            self.assertIn(
                "node config.test source_hash mismatch for evidence.txt",
                payload["knowledgeGraph"]["invalid"],
            )


if __name__ == "__main__":
    unittest.main()
