"""Focused guards for a single review-version index transaction."""
from __future__ import annotations

import json
from pathlib import Path
import stat

import pytest

from scripts import apply_health_arithmetic_review_revision as revision


OLD = "10_知识文档_KB/report__20260917.md"
NEW = "10_知识文档_KB/report__20260928.md"
SOURCE = "00_知识源文件_SOURCE/SRC-20260917-001/source.md"
KID = revision.KNOWLEDGE_ID


def table(columns: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    return ("| " + " | ".join(columns) + " |\n| " + " | ".join("---" for _ in columns) + " |\n" +
            "".join("| " + " | ".join(row) + " |\n" for row in rows))


def document(version: str, date: str, supersedes: str) -> str:
    return ("---\n"
            f"id: {KID}\nknowledge_id: {KID}\ntitle: Report\nversion: {version}\n"
            "status: review\nfreshness_status: pending_review\nknowledge_types: [fact]\n"
            "owner: PAISHU\naccess_tier: internal\n"
            f"source_ids: [{revision.SOURCE_ID}]\nsource_ref: {SOURCE}\nsource_date: null\n"
            f"generated_at: {date}\nupdated_at: {date}\nlast_verified_at: null\n"
            "review_due_at: 2026-09-17\neffective_from: null\neffective_until: null\n"
            f"tags: [health]\nsupersedes: {supersedes}\nsuperseded_by: null\n---\n\n# Report\n")


def fixture(tmp_path: Path) -> tuple[Path, dict]:
    root = tmp_path / "knowledge-retrieval"
    asset = root / revision.ASSET_PATH
    gov = asset / "20_治理索引_GOVERNANCE"
    global_dir = root / revision.GLOBAL_DIR
    (asset / "10_知识文档_KB").mkdir(parents=True)
    (asset / "00_知识源文件_SOURCE/SRC-20260917-001").mkdir(parents=True)
    gov.mkdir()
    global_dir.mkdir(parents=True)
    files = {
        "old_file": asset / OLD,
        "new_file": asset / NEW,
        "source_file": asset / SOURCE,
        "local_knowledge_index": gov / "KNOWLEDGE_INDEX.md",
        "local_source_index": gov / "SOURCE_INDEX.md",
        "local_version_index": gov / "VERSION_INDEX.md",
        "local_tag_index": gov / "TAG_INDEX.md",
        "global_knowledge_index": global_dir / "KNOWLEDGE_INDEX.md",
        "global_version_index": global_dir / "VERSION_INDEX.md",
        "global_catalog_json": global_dir / "catalog.json",
    }
    files["old_file"].write_text(document("1.0", "2026-09-17", "null"))
    files["new_file"].write_text(document("1.1", "2026-09-28", OLD))
    files["source_file"].write_text("source evidence\n")
    files["local_knowledge_index"].write_text(table(
        ("knowledge_id", "title", "scope", "current_version", "current_file", "status",
         "freshness_status", "source_ids", "last_verified_at", "review_due_at", "owner"),
        [(KID, "Report", revision.ASSET_PATH, "1.0", OLD, "review", "pending_review",
          revision.SOURCE_ID, "null", "2026-09-17", "PAISHU")]))
    files["local_source_index"].write_text(table(
        ("source_id", "relative_path", "sha256", "source_date", "registered_at",
         "access_tier", "linked_knowledge_ids", "status"),
        [(revision.SOURCE_ID, SOURCE, "sha256:" + revision.digest(files["source_file"].read_bytes()),
          "null", "2026-09-17", "internal", KID, "review")]))
    files["local_version_index"].write_text(table(
        ("knowledge_id", "version", "file", "generated_at", "updated_at", "supersedes",
         "superseded_by", "is_current"),
        [(KID, "1.0", OLD, "2026-09-17", "2026-09-17", "null", "null", "true")]))
    files["local_tag_index"].write_text(table(
        ("tag", "knowledge_ids", "current_files", "updated_at"),
        [("health", KID, OLD, "2026-09-17"), ("untouched", "KB-OTHER", "other.md", "2026-09-17")]))
    prior = {"schema_version": revision.catalog_builder.SCHEMA, "business_date": "2026-09-25",
             "mutation_authority": False, "asset_count": 1, "document_count": 1,
             "source_count": 1, "index_count": 4,
             "documents": [{"knowledge_id": KID, "document_path": revision.ASSET_PATH + "/" + OLD,
                            "status": "review", "access_tier": "internal"}],
             "sources": [], "versions": [], "tags": {}}
    files["global_catalog_json"].write_text(json.dumps(prior))
    files["global_knowledge_index"].write_text("before\n")
    files["global_version_index"].write_text("before\n")
    manifest = {"schema_version": revision.SCHEMA, "knowledge_id": KID,
                "business_date": "2026-09-28", "previous_business_date": "2026-09-25",
                "asset_path": revision.ASSET_PATH,
                "source_id": revision.SOURCE_ID, "old_file": OLD,
                "new_file": NEW, "source_file": SOURCE,
                "sha256": {key: revision.digest(path.read_bytes()) for key, path in files.items()}}
    return root, manifest


def test_dry_run_has_no_writes(tmp_path: Path) -> None:
    root, manifest = fixture(tmp_path)
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    result = revision.execute(root, manifest)
    assert result["mode"] == "dry_run"
    assert len(result["write_targets"]) == 6
    assert {path: path.read_bytes() for path in before} == before


def test_stale_prestate_rejected_before_write(tmp_path: Path) -> None:
    root, manifest = fixture(tmp_path)
    path = root / revision.ASSET_PATH / "20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md"
    path.write_bytes(path.read_bytes() + b"drift")
    with pytest.raises(revision.RevisionError, match="pre-hash drift: local_knowledge_index"):
        revision.execute(root, manifest, apply=True)


def test_build_failure_restores_local_index_bytes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root, manifest = fixture(tmp_path)
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    monkeypatch.setattr(revision.validator, "validate_asset", lambda *_: ([], {}))

    def fail_build(*_args: object) -> dict:
        raise revision.RevisionError("simulated catalog failure")

    monkeypatch.setattr(revision.catalog_builder, "build_records", fail_build)
    with pytest.raises(revision.RevisionError, match="simulated catalog failure"):
        revision.execute(root, manifest, apply=True)
    assert {path: path.read_bytes() for path in before} == before


def test_atomic_write_and_rollback_preserve_mode(tmp_path: Path) -> None:
    path = tmp_path / "index.md"
    path.write_bytes(b"before\n")
    path.chmod(0o644)
    revision.atomic_write_preserving_mode(path, b"after\n")
    assert path.read_bytes() == b"after\n"
    assert stat.S_IMODE(path.stat().st_mode) == 0o644
    revision.atomic_write_preserving_mode(path, b"before\n")
    assert path.read_bytes() == b"before\n"
    assert stat.S_IMODE(path.stat().st_mode) == 0o644


def test_unselected_global_output_drift_rejected(tmp_path: Path) -> None:
    current = tmp_path / "current"
    generated = tmp_path / "generated"
    current.mkdir()
    generated.mkdir()
    names = ("README.md", "ASSET_INDEX.md", "SOURCE_INDEX.md",
             "TAG_INDEX.md", "REVIEW_QUEUE.md")
    for name in names:
        (current / name).write_text("same\n")
        (generated / name).write_text("same\n")
    revision.require_unchanged_global_outputs(current, generated)
    (generated / "TAG_INDEX.md").write_text("changed\n")
    with pytest.raises(revision.RevisionError, match="unselected global output drift: TAG_INDEX.md"):
        revision.require_unchanged_global_outputs(current, generated)


def test_tag_rewrite_preserves_other_row() -> None:
    original = table(("tag", "knowledge_ids", "current_files", "updated_at"),
                     [("health", KID, OLD, "2026-09-17"),
                      ("other", "KB-OTHER", "other.md", "2026-09-17")])
    updated = revision.rewrite_tag(original, ["health"], OLD, NEW, "2026-09-28")
    assert "| other | KB-OTHER | other.md | 2026-09-17 |" in updated
    assert f"| health | {KID} | {NEW} | 2026-09-28 |" in updated


def test_global_comparison_rejects_unrelated_row() -> None:
    prior = {"documents": [{"knowledge_id": KID, "document_path": "old"},
                           {"knowledge_id": "KB-OTHER", "document_path": "same"}],
             "sources": [], "tags": {}, "versions": [
                 {"asset_path": revision.ASSET_PATH, "knowledge_id": KID, "version": "1.0",
                  "file": OLD, "generated_at": "2026-09-17", "updated_at": "2026-09-17",
                  "supersedes": "null", "superseded_by": "null", "is_current": "true"}],
             "schema_version": "x", "business_date": "2026-09-28", "mutation_authority": False,
             "asset_count": 1, "document_count": 2, "source_count": 0, "index_count": 4}
    after = json.loads(json.dumps(prior))
    after["documents"][0]["document_path"] = "new"
    after["documents"][1]["document_path"] = "changed"
    with pytest.raises(revision.RevisionError, match="global document drift: KB-OTHER"):
        revision.compare_catalog(prior, after, "old", "new", OLD, NEW)
