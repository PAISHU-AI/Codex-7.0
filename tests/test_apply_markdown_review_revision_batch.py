"""Isolated transaction checks for review-version batches."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from scripts import apply_markdown_review_revision_batch as batch
from scripts import build_markdown_first_global_catalog as builder
from scripts import validate_markdown_first_knowledge_assets as validator

ASSET = "50-methods/51-rules/sample"
SOURCE = "00_知识源文件_SOURCE/SRC-20260917-001/source.txt"
IDS = ("KB-SAMPLE-001", "KB-SAMPLE-002")
OLD = {kid: f"10_知识文档_KB/{kid.lower()}__20260917.md" for kid in IDS}
NEW = {kid: f"10_知识文档_KB/{kid.lower()}__20260928.md" for kid in IDS}
ADDED_SOURCE = "00_知识源文件_SOURCE/SRC-20260924-001/current-standard.md"
ADDED_ID = "SRC-20260924-001-01"


def table(columns: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    return ("| " + " | ".join(columns) + " |\n| " + " | ".join("---" for _ in columns) + " |\n" +
            "".join("| " + " | ".join(row) + " |\n" for row in rows))


def document(kid: str, version: str, generated: str, supersedes: str) -> str:
    return (f"""---
schema_version: paishu/markdown-knowledge-document-v1
id: {kid}
knowledge_id: {kid}
title: Sample {kid}
version: {version}
status: review
freshness_status: pending_review
knowledge_types: [fact]
owner: PAISHU
access_tier: internal
source_ids: [SRC-20260917-001-01]
source_ref: {SOURCE}
source_date: null
generated_at: {generated}
updated_at: {generated}
last_verified_at: null
last_reviewed: null
review_due_at: 2026-09-17
effective_until: null
tags: [shared]
supersedes: {supersedes}
superseded_by: null
---

# Sample {kid}
""")


def fixture(tmp_path: Path, selected: tuple[str, ...] = IDS,
            registered_addition: bool = False) -> tuple[Path, dict]:
    root = tmp_path / "knowledge-retrieval"
    asset = root / ASSET
    source = asset / SOURCE
    source.parent.mkdir(parents=True)
    source.write_text("source evidence\n", encoding="utf-8")
    if registered_addition:
        added = asset / ADDED_SOURCE
        added.parent.mkdir(parents=True)
        added.write_text("current standard\n", encoding="utf-8")
    kb = asset / validator.KNOWLEDGE_DIR
    gov = asset / validator.GOVERNANCE_DIR
    kb.mkdir()
    gov.mkdir()
    (gov / "GOVERNANCE.md").write_text("# Governance\n", encoding="utf-8")
    for kid in IDS:
        (asset / OLD[kid]).write_text(document(kid, "1.0", "2026-09-17", "null"), encoding="utf-8")
    source_hash = "sha256:" + batch.sha(source.read_bytes())
    source_rows = [("SRC-20260917-001-01", SOURCE, source_hash, "null", "2026-09-17", "internal",
                    ", ".join(IDS), "registered")]
    if registered_addition:
        source_rows.append((ADDED_ID, ADDED_SOURCE,
                            "sha256:" + batch.sha((asset / ADDED_SOURCE).read_bytes()),
                            "null", "2026-09-24", "internal", IDS[1], "registered"))
    (gov / "SOURCE_INDEX.md").write_text("# Source Index\n\n" + table(
        validator.INDEX_COLUMNS["SOURCE_INDEX.md"], source_rows), encoding="utf-8")
    (gov / "KNOWLEDGE_INDEX.md").write_text("# Knowledge Index\n\n" + table(
        validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],
        [(kid, "Sample " + kid, ASSET, "1.0", OLD[kid], "review", "pending_review",
          "SRC-20260917-001-01", "null", "2026-09-17", "PAISHU") for kid in IDS]), encoding="utf-8")
    (gov / "VERSION_INDEX.md").write_text("# Version Index\n\n" + table(
        validator.INDEX_COLUMNS["VERSION_INDEX.md"],
        [(kid, "1.0", OLD[kid], "2026-09-17", "2026-09-17", "null", "null", "true")
         for kid in IDS]), encoding="utf-8")
    (gov / "TAG_INDEX.md").write_text("# Tag Index\n\n" + table(
        validator.INDEX_COLUMNS["TAG_INDEX.md"],
        [("shared", ", ".join(IDS), ", ".join(OLD[kid] for kid in IDS), "2026-09-17")]),
        encoding="utf-8")
    global_dir = root / batch.GLOBAL
    global_dir.mkdir(parents=True)
    builder.write_catalog(global_dir, builder.build_records(root, "2026-09-17"))
    marker = {"schema_version": "paishu/local-knowledge-root-v1",
              "metadata_globs": ["**/10_知识文档_KB/**/*.md"], "exclude_globs": ["10_GOVERNANCE/vector-publish/**"]}
    (root / batch.MARKER).write_text(json.dumps(marker, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for kid in selected:
        (asset / NEW[kid]).write_text(document(kid, "1.1", "2026-09-28", OLD[kid]), encoding="utf-8")
    paths = {batch.MARKER, *(batch.GLOBAL + "/" + name for name in batch.OUTPUTS), ASSET + "/" + SOURCE}
    if registered_addition:
        paths.add(ASSET + "/" + ADDED_SOURCE)
    for name in batch.INDEXES:
        paths.add(ASSET + "/" + validator.GOVERNANCE_DIR + "/" + name)
    for kid in selected:
        paths.add(ASSET + "/" + OLD[kid])
        paths.add(ASSET + "/" + NEW[kid])
    manifest = {"schema_version": batch.SCHEMA, "business_date": "2026-09-28",
                "items": [{"knowledge_id": kid, "asset_path": ASSET, "old_file": OLD[kid],
                           "new_file": NEW[kid]} for kid in selected],
                "sha256": {rel: "sha256:" + batch.sha((root / rel).read_bytes()) for rel in sorted(paths)}}
    return root, manifest


def with_registered_source_addition(root: Path, manifest: dict) -> dict:
    """Add one existing indexed source to the selected first document."""
    kid = IDS[0]
    source_rel = ADDED_SOURCE
    source_id = ADDED_ID
    doc_path = root / ASSET / NEW[kid]
    body = doc_path.read_text(encoding="utf-8")
    body = body.replace("source_ids: [SRC-20260917-001-01]",
                        f"source_ids: [SRC-20260917-001-01, {source_id}]")
    body = body.replace("source_ref: " + SOURCE, "source_ref: " + source_rel)
    doc_path.write_text(body, encoding="utf-8")
    manifest["items"][0]["source_additions"] = [source_id]
    for rel in (ASSET + "/" + NEW[kid],):
        manifest["sha256"][rel] = "sha256:" + batch.sha((root / rel).read_bytes())
    return manifest


class RevisionBatchTests(unittest.TestCase):
    def test_registered_source_addition_updates_only_selected_links(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root, manifest = fixture(Path(temp), (IDS[0],), registered_addition=True)
            manifest = with_registered_source_addition(root, manifest)
            source_path = root / ASSET / "00_知识源文件_SOURCE/SRC-20260924-001/current-standard.md"
            source_bytes = source_path.read_bytes()
            dry = batch.execute(root, manifest)
            self.assertEqual("dry_run", dry["mode"])
            batch.execute(root, manifest, apply=True)
            self.assertEqual(source_bytes, source_path.read_bytes())
            source_rows = validator.parse_markdown_table(
                root / ASSET / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md",
                validator.INDEX_COLUMNS["SOURCE_INDEX.md"])
            added = next(row for row in source_rows if row["source_id"] == "SRC-20260924-001-01")
            self.assertEqual(IDS[1] + ", " + IDS[0], added["linked_knowledge_ids"])
            catalog = json.loads((root / batch.GLOBAL / "catalog.json").read_text())
            current = next(row for row in catalog["documents"] if row["knowledge_id"] == IDS[0])
            self.assertEqual(["SRC-20260917-001-01", "SRC-20260924-001-01"],
                             current["source_ids"])
            self.assertEqual(ASSET + "/" + OLD[IDS[1]],
                             next(row for row in catalog["documents"]
                                  if row["knowledge_id"] == IDS[1])["document_path"])

    def test_unlisted_source_addition_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root, manifest = fixture(Path(temp), (IDS[0],), registered_addition=True)
            manifest = with_registered_source_addition(root, manifest)
            del manifest["items"][0]["source_additions"]
            with self.assertRaisesRegex(batch.BatchError, "source additions mismatch"):
                batch.execute(root, manifest, apply=True)

    def test_source_ref_change_without_addition_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root, manifest = fixture(Path(temp), (IDS[0],))
            doc = root / ASSET / NEW[IDS[0]]
            doc.write_text(doc.read_text().replace("source_ref: " + SOURCE,
                                                   "source_ref: 00_知识源文件_SOURCE/other.md"))
            manifest["sha256"][ASSET + "/" + NEW[IDS[0]]] = "sha256:" + batch.sha(doc.read_bytes())
            with self.assertRaisesRegex(batch.BatchError, "source_ref drift"):
                batch.execute(root, manifest, apply=True)

    def test_multi_target_same_asset_dry_run_and_apply(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root, manifest = fixture(Path(temp))
            before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            dry = batch.execute(root, manifest)
            self.assertEqual(dry["mode"], "dry_run")
            self.assertEqual(dry["knowledge_ids"], sorted(IDS))
            self.assertEqual({p: p.read_bytes() for p in before}, before)
            applied = batch.execute(root, manifest, apply=True)
            self.assertEqual(applied["mode"], "applied")
            self.assertEqual((root / ASSET / SOURCE).read_bytes(), before[root / ASSET / SOURCE])
            catalog = json.loads((root / batch.GLOBAL / "catalog.json").read_text())
            self.assertEqual({row["knowledge_id"]: row["document_path"] for row in catalog["documents"]},
                             {kid: ASSET + "/" + NEW[kid] for kid in IDS})
            marker = json.loads((root / batch.MARKER).read_text())
            self.assertEqual(marker["exclude_globs"][-2:], [ASSET + "/" + OLD[kid] for kid in IDS])
            errors, _ = validator.validate_asset(root / ASSET, root, validator.date(2026, 9, 28))
            self.assertEqual(errors, [])

    def test_single_target_preserves_other_document(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root, manifest = fixture(Path(temp), (IDS[0],))
            before = (root / ASSET / OLD[IDS[1]]).read_bytes()
            batch.execute(root, manifest, apply=True)
            catalog = json.loads((root / batch.GLOBAL / "catalog.json").read_text())
            docs = {row["knowledge_id"]: row["document_path"] for row in catalog["documents"]}
            self.assertEqual(docs, {IDS[0]: ASSET + "/" + NEW[IDS[0]], IDS[1]: ASSET + "/" + OLD[IDS[1]]})
            self.assertEqual((root / ASSET / OLD[IDS[1]]).read_bytes(), before)

    def test_hash_drift_refused_without_writes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root, manifest = fixture(Path(temp))
            marker = root / batch.MARKER
            marker.write_bytes(marker.read_bytes() + b" ")
            with self.assertRaisesRegex(batch.BatchError, "pre-hash drift"):
                batch.execute(root, manifest, apply=True)

    def test_write_failure_rolls_back(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root, manifest = fixture(Path(temp))
            before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            actual = batch.atomic
            calls = 0

            def fail_once(path: Path, data: bytes) -> None:
                nonlocal calls
                calls += 1
                if calls == 3:
                    raise OSError("injected write failure")
                actual(path, data)

            batch.atomic = fail_once
            try:
                with self.assertRaisesRegex(OSError, "injected"):
                    batch.execute(root, manifest, apply=True)
            finally:
                batch.atomic = actual
            self.assertEqual({p: p.read_bytes() for p in before}, before)


if __name__ == "__main__":
    unittest.main()
