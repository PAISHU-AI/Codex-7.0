"""Bounded fixtures only: never inspect or mutate the real knowledge root."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import build_knowledge_refresh_ledger as ledger


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name).resolve()
        self.root = self.project / "knowledge-retrieval"
        self.root.mkdir()
        self.config = {
            "schema_version": "paishu/local-knowledge-root-v1",
            "id": "fixture",
            "metadata_globs": [
                "**/metadata.yml",
                "**/metadata.yaml",
                "**/10_知识文档_KB/**/*.md",
            ],
            "exclude_globs": ["excluded/**"],
            "vector_projections": [],
        }
        self.marker()

    def put(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def marker(self):
        self.put(self.root / ".paishu-knowledge-root.json", json.dumps(self.config))

    def asset(self, name="06_RESEARCH/example", source=1, kb=1, extra=""):
        path = self.root / name
        self.put(
            path / "metadata.yml",
            "id: test-id\ntitle: Fixture\nstatus: active\nsource_ref: source/s0.txt\n"
            + extra,
        )
        for i in range(source):
            self.put(path / "source" / f"s{i}.txt", f"source {i}\n")
        for i in range(kb):
            self.put(path / "kb" / f"k{i}.md", f"knowledge {i}\n")
        return path

    def build(self):
        return ledger.build_ledger(self.root, "2026-09-17")

    def cli(self, *args):
        return subprocess.run(
            [
                sys.executable,
                "-B",
                str(Path(ledger.__file__).resolve()),
                "--root",
                str(self.root),
                "--format",
                "json",
                "--business-date",
                "2026-09-17",
                *args,
            ],
            capture_output=True,
            text=True,
            cwd=self.project,
        )

    def vector(self, rows):
        self.config["vector_projections"] = [
            {
                "id": "fixture-vector",
                "manifest": "projection.yml",
                "publish_root": "publish",
            }
        ]
        self.marker()
        text = "manifest_version: '2.0'\nincluded:\n"
        for asset, filename, content, digest in rows:
            self.put(self.root / "publish" / filename, content)
            actual = "sha256:" + hashlib.sha256(content.encode()).hexdigest()
            text += f'- file: {json.dumps(filename)}\n  source_asset: {json.dumps(asset)}\n  status: active\n  retrieval_policy: active-default-retrieval\n  publish_sha256: {json.dumps(digest or actual)}\n  source_asset_sha256: "sha256:{"0" * 64}"\n'
        self.put(self.root / "projection.yml", text)

    def test_deterministic_json_markdown_and_no_default_writes(self):
        self.asset()
        before = sorted(str(p) for p in self.project.rglob("*"))
        a, b = self.build(), self.build()
        self.assertEqual(ledger.cjson(a), ledger.cjson(b))
        self.assertEqual(ledger.markdown(a), ledger.markdown(b))
        self.assertEqual(before, sorted(str(p) for p in self.project.rglob("*")))
        self.assertFalse(a["mutation_authority"])

    def test_every_file_hash_tree_and_ds_store(self):
        asset = self.asset()
        self.put(asset / "README.md", "README")
        self.put(asset / "governance.md", "Governance")
        self.put(asset / "data" / "sidecar.json", "{}")
        self.put(asset / "source" / ".DS_Store", "ignored")
        row = self.build()["assets"][0]
        self.assertEqual(len(row["files"]), 6)
        for f in row["files"]:
            raw = (asset / f["relative_path"]).read_bytes()
            self.assertEqual(f["byte_size"], len(raw))
            self.assertEqual(f["sha256"], "sha256:" + hashlib.sha256(raw).hexdigest())
        serialized = (
            json.dumps(
                row["files"],
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            )
            + "\n"
        )
        self.assertEqual(
            row["asset_tree_sha256"],
            "sha256:" + hashlib.sha256(serialized.encode()).hexdigest(),
        )
        self.assertIn("source/.DS_Store", row["ignored_ds_store"])
        old = row["asset_tree_sha256"]
        self.put(asset / "data" / "sidecar.json", '{"changed":true}')
        self.assertNotEqual(old, self.build()["assets"][0]["asset_tree_sha256"])

    def test_governance_directory_is_governance_not_sidecar(self):
        asset = self.asset()
        self.put(asset / "governance" / "INDEX.md", "governance")
        row = self.build()["assets"][0]
        governance = next(
            item for item in row["files"] if item["relative_path"] == "governance/INDEX.md"
        )
        self.assertEqual(governance["role"], "governance")
        self.assertNotIn("governance/", row["sidecars"]["directories"])

    def test_symlinks_are_not_followed(self):
        a = self.asset(extra="related_ids: []\n")
        outside = self.put(self.project / "outside" / "private.txt", "SECRET")
        (a / "source" / "link.txt").symlink_to(outside)
        (a / "kb" / "linked").symlink_to(outside.parent, target_is_directory=True)
        row = self.build()["assets"][0]
        self.assertEqual(row["counts"]["source_files"], 1)
        self.assertEqual(row["counts"]["kb_files"], 1)
        self.assertEqual(
            set(row["symlink_findings"]), {"source/link.txt", "kb/linked/"}
        )
        self.assertEqual(row["complexity"]["class"], "C_exception")
        dep = ledger.edges(self.root, a, "source/link.txt")[0]
        self.assertEqual(dep["reason"], "symlink_not_followed")
        alias = self.project / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ledger.LedgerError):
            ledger.validate_root(alias)

    def test_walk_fails_closed_on_inventory_io_error(self):
        def denied(root, followlinks=False, onerror=None):
            self.assertFalse(followlinks)
            self.assertIsNotNone(onerror)
            onerror(PermissionError(13, "permission denied", str(root / "blocked")))

        with patch.object(ledger.os, "walk", side_effect=denied):
            with self.assertRaisesRegex(ledger.LedgerError, "cannot inventory path"):
                ledger.walk(self.root)

    def test_output_path_refusals_and_atomic_write(self):
        self.asset()
        self.assertEqual(
            self.cli("--output", str(self.root / "bad.json")).returncode, 1
        )
        self.assertFalse((self.root / "bad.json").exists())
        dangling = self.project / "dangling"
        dangling.symlink_to(self.project / "absent")
        with self.assertRaises(ledger.LedgerError):
            ledger.output_path(dangling, self.root)
        parent = self.project / "alias"
        parent.symlink_to(self.project, target_is_directory=True)
        with self.assertRaises(ledger.LedgerError):
            ledger.output_path(parent / "file.json", self.root)
        result = self.cli("--output", "ledger.json")
        self.assertEqual(result.returncode, 3)
        self.assertEqual(
            json.loads((self.project / "ledger.json").read_text())["summary"]["assets"],
            1,
        )
        self.assertEqual(list(self.project.glob(".ledger.json.*")), [])

    def test_marker_exclusions_and_new_contract(self):
        self.asset()
        self.asset("excluded/hidden")
        self.asset("new/10_知识文档_KB/hidden")
        self.put(self.root / "new/10_知识文档_KB/article.md", "---\nid: new\n---")
        self.assertEqual(self.build()["summary"]["assets"], 1)

    def test_classification_flags_and_frozen_standard_override(self):
        self.assertEqual(ledger.classify("arbitrary", 2, 2, [])[0], "A_simple")
        self.assertEqual(
            ledger.classify(
                "02_SOP/client-materials-intake", 3, 4, ["sidecar_carrier"]
            )[0],
            "B_standard",
        )
        self.assertEqual(
            ledger.classify(
                "02_SOP/client-materials-intake", 3, 4, ["unsupported_yaml"]
            )[0],
            "C_exception",
        )
        a = self.asset(source=0)
        self.put(a / "kb/LICENSE", "License")
        row = self.build()["assets"][0]
        self.assertTrue(row["missing_source"])
        self.assertIn("kb/LICENSE", row["non_markdown_kb_files"])
        self.assertEqual(row["complexity"]["class"], "C_exception")

    def test_vector_bidirectional_mapping_and_actual_hash(self):
        self.asset("research/one")
        self.asset("research/two")
        self.vector(
            [
                ("research/one", "99_publish.md", "known", None),
                ("absent/asset", "01_bad.md", "bytes", "sha256:" + "f" * 64),
            ]
        )
        result = self.build()
        self.assertEqual(
            result["vector_reconciliation"]["asset_without_manifest_rows"],
            ["research/two"],
        )
        self.assertEqual(
            result["vector_reconciliation"]["manifest_rows_without_asset"][0][
                "source_asset"
            ],
            "absent/asset",
        )
        row = result["assets"][0]["vector_publish_rows"][0]
        self.assertTrue(row["publish_hash_matches_manifest"])
        self.assertEqual(row["retrieval_policy"], "active-default-retrieval")
        self.assertIn(
            "publish_hash_mismatch", {e["kind"] for e in result["integrity_failures"]}
        )
        self.assertEqual(self.cli().returncode, 1)

    def test_vector_path_traversal_and_parent_symlink_refused(self):
        self.asset()
        self.vector([("06_RESEARCH/example", "file.md", "known", None)])
        self.config["vector_projections"][0]["manifest"] = "../outside.yml"
        self.marker()
        with self.assertRaises(ledger.LedgerError):
            self.build()
        self.config["vector_projections"][0]["manifest"] = "projection.yml"
        self.config["vector_projections"][0]["publish_root"] = "linked"
        self.marker()
        (self.root / "linked").symlink_to(
            self.root / "publish", target_is_directory=True
        )
        with self.assertRaises(ledger.LedgerError):
            self.build()

    def test_jd_semantics_ignore_old_directory_and_publish_numbers(self):
        a = ledger.jd("01_FAQ", None, "Unspecified")
        b = ledger.jd("91", None, "Unspecified")
        self.assertEqual(a, b)
        self.assertEqual(a["mapping_confidence"], "manual_review")
        known = ledger.jd("01_FAQ", "technical-contract", "数据契约")
        self.assertEqual(known["jd_category"], "91")
        ambiguous = ledger.jd("99", "technical-contract", "知识库架构")
        self.assertEqual(ambiguous["mapping_confidence"], "manual_review")
        self.assertEqual(
            known["rule_references"], self.build()["planning_references"][::-1]
        )

    def test_dependency_edges_original_strings_relationships_and_batch(self):
        a = self.asset("one/asset")
        self.asset("two/asset")
        ref = "source/s0.txt; kb/k0.md; ../../two/asset/source/s0.txt; absent.md; https://example.com"
        edges = ledger.edges(self.root, a, ref)
        self.assertEqual(
            [e["resolution_state"] for e in edges],
            [
                "same_asset_source",
                "same_asset_kb_self_reference",
                "cross_asset",
                "missing",
                "external_unresolved",
            ],
        )
        self.assertTrue(all(e["original_reference"] == ref for e in edges))
        proposals = ledger.proposal("one/asset", "C_exception", edges)
        self.assertIsNone(proposals["proposed_knowledge_id"])
        self.assertIsNone(proposals["proposed_record_id"])
        self.assertEqual(len(proposals["typed_relationship_proposals"]), 2)
        self.assertEqual(proposals, ledger.proposal("one/asset", "C_exception", edges))

    def test_business_date_digest_and_usage_exit_code(self):
        self.asset()
        result = self.build()
        digest = result.pop("ledger_digest")
        self.assertEqual(
            digest,
            "sha256:" + hashlib.sha256(ledger.cjson(result).encode()).hexdigest(),
        )
        self.assertEqual(result["business_date"], "2026-09-17")
        self.assertEqual(self.cli("--business-date", "2026-99-99").returncode, 2)
        self.assertEqual(self.cli("--business-date", "20260917").returncode, 2)

    def test_nfc_nfd_names_hash_identically_and_utf8_order(self):
        a = self.asset()
        self.put(a / "source" / "e\u0301.txt", "same bytes")
        self.put(a / "source" / "中.txt", "Chinese")
        first = self.build()["assets"][0]
        normalized = [r["relative_path"] for r in first["files"]]
        self.assertEqual(normalized, sorted(normalized, key=lambda v: v.encode()))
        (a / "source" / "e\u0301.txt").rename(a / "source" / "é.txt")
        second = self.build()["assets"][0]
        self.assertEqual(first["asset_tree_sha256"], second["asset_tree_sha256"])

    def test_yaml_nested_maps_indentless_lists_and_urls(self):
        text = "id: example\nsource_ref:\n- source/a.md\n- https://example.com\nrights:\n  quoted: 'it''s literal & safe'\n  nested:\n    enabled: true\n"
        data, status = ledger.parse_yaml_subset(text, "metadata")
        self.assertEqual(status["parse_status"], "supported")
        self.assertEqual(data["source_ref"][1], "https://example.com")
        self.assertEqual(data["rights"]["nested"]["enabled"], True)

    def test_yaml_flat_flow_lists_unicode_mapping_rows_and_typed_fields(self):
        data, status = ledger.parse_yaml_subset(
            "tags: [plain, '中文', \"comma, inside\"]\nexternal:\n  - 飞书: 原文\n",
            "metadata",
        )
        self.assertEqual(status["parse_status"], "supported")
        self.assertEqual(data["tags"], ["plain", "中文", "comma, inside"])
        self.assertEqual(data["external"], [{"飞书": "原文"}])
        data, status = ledger.parse_yaml_subset("title: [not, scalar]\n", "metadata")
        self.assertEqual(status["parse_status"], "unsupported")
        self.assertNotIn("title", data)

    def test_yaml_list_item_nested_mapping_fails_closed(self):
        data, status = ledger.parse_yaml_subset(
            "rights:\n  - license:\n      name: CC-BY\n", "metadata"
        )
        self.assertEqual(status["parse_status"], "unsupported")
        self.assertNotIn("rights", data)
        self.assertEqual(
            status["unsupported_yaml_constructs"][0],
            {
                "line": 2,
                "field": "rights",
                "construct": "unsupported_list_item_nested_mapping",
            },
        )

    def test_unsupported_yaml_has_field_file_and_line_and_fails_closed(self):
        self.asset(extra="title: |\n  do not silently accept\n")
        result = self.build()
        asset = result["assets"][0]
        self.assertEqual(asset["metadata_parse"]["parse_status"], "unsupported")
        warning = asset["metadata_parse"]["unsupported_yaml_constructs"][0]
        self.assertEqual(warning["file"], "06_RESEARCH/example/metadata.yml")
        self.assertEqual(warning["line"], 5)
        self.assertEqual(warning["field"], "title")
        self.assertIsNone(asset["metadata"]["title"])
        self.assertEqual(asset["complexity"]["class"], "C_exception")
        self.assertEqual(self.cli().returncode, 1)

    def test_fixed_active_consumer_scope_exclusions_and_exact_boundaries(self):
        self.asset("06_RESEARCH/example")
        term = "knowledge-retrieval/06_RESEARCH/example"
        self.put(
            self.project / "scripts/use.py",
            f"'{term}'\n'{term}-other'\n'{term}/source/s0.txt'\n",
        )
        self.put(self.project / "docs/knowledge/current.md", term)
        self.put(self.project / "services/service.ts", term)
        self.put(
            self.project / "portable-runtime/.codex/skills/my-skill/SKILL.md", term
        )
        for p in [
            "other.md",
            "tests/test.py",
            "docs/memory/note.md",
            "scripts/vendor/x.py",
            "scripts/history/x.md",
            "scripts/audit-records/x.md",
            "scripts/tests/x.py",
        ]:
            self.put(self.project / p, term)
        self.put(self.project / "scripts/binary.md", "\x00" + term)
        result = self.build()
        refs = result["assets"][0]["active_consumer_references"]["matches"]
        paths = {x["consumer_file"] for x in refs}
        self.assertEqual(
            paths,
            {
                "scripts/use.py",
                "docs/knowledge/current.md",
                "services/service.ts",
                "portable-runtime/.codex/skills/my-skill/SKILL.md",
            },
        )
        self.assertNotIn(
            2, {x["line"] for x in refs if x["consumer_file"] == "scripts/use.py"}
        )
        self.assertEqual(
            result["active_consumer_scan"]["scan_scope"], list(ledger.SCAN_ROOTS)
        )

    def test_baseline_drift_produces_ledger_and_exit_three(self):
        self.asset()
        result = self.cli()
        self.assertEqual(result.returncode, 3, result.stderr)
        data = json.loads(result.stdout)
        self.assertFalse(data["baseline"]["baseline_match"])
        self.assertEqual(data["baseline"]["baseline_drift"][0]["actual"], 1)
        with patch.object(ledger, "BASELINE", data["summary"]):
            self.assertTrue(self.build()["baseline"]["baseline_match"])


if __name__ == "__main__":
    unittest.main()
