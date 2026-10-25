#!/usr/bin/env python3
"""Repair only 8 HEALTH VERSION_INDEX updated_at cells at local/global levels.

The current formal MDs already state 2026-09-22. This tool leaves the 8
unresolved review_due_at cells and every SOURCE/MD/status/vector byte untouched.
"""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import build_markdown_first_global_catalog as builder
from scripts import validate_markdown_first_knowledge_assets as validator

ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
LOCAL = ASSET + "/20_治理索引_GOVERNANCE/VERSION_INDEX.md"
GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog/"
SELECTION = GLOBAL + "HEALTH8_PDF_VERSION_SELECTION__20260928.json"
OLD_HASHES = {
    LOCAL: "bc2d61f70cf3c7bff5aa47a7a2d375855c7ca610ca3551a077e15e04c51c8b79",
    GLOBAL + "VERSION_INDEX.md": "6d7942688f5bb6b22631f76f6411596b60c43f059b66b3435a9e05c430241012",
    GLOBAL + "catalog.json": "c2287ad1b192290d2614aeebb8e37a0d372030ff7eee3f7f808b9d65ea7821e2",
    GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r12__20260928.json":
        "db6eaf1cca7587ef427969d93607a181f04ec60985b3376f55656dac86bd9fca",
    SELECTION: "5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085",
}
TO_DATE = "2026-09-22"


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def checked(root: Path, rel: str) -> bytes:
    return batch.regular(batch.ensure_parents(root, rel))


def precompute(root: Path) -> tuple[dict[str, bytes], dict[str, bytes], dict]:
    require(root.is_dir() and not root.is_symlink(), "knowledge root missing")
    original = {}
    for rel, expected in OLD_HASHES.items():
        data = checked(root, rel)
        require(batch.sha(data) == expected, "frozen pre-hash drift: " + rel)
        original[rel] = data
    selection = json.loads(original[SELECTION])
    items = selection.get("items")
    require(isinstance(items, list) and len(items) == 8, "selection count drift")
    selected = {item["knowledge_id"]: item for item in items}
    require(len(selected) == 8, "duplicate selection ID")
    local_rows = batch.table_rows(root / LOCAL, "VERSION_INDEX.md")
    edits = {}
    for kid, item in selected.items():
        doc_rel = item["formal_md"]["path"].removeprefix("knowledge-retrieval/")
        require(doc_rel.startswith(ASSET + "/10_知识文档_KB/")
                and item["status"] == "review" and item["access_tier"] == "internal",
                "selection scope drift: " + kid)
        data = checked(root, doc_rel)
        require("sha256:" + batch.sha(data) == item["formal_md"]["sha256"],
                "formal MD pre-hash drift: " + kid)
        original[doc_rel] = data
        meta = validator.parse_frontmatter(root / doc_rel)
        require(meta["id"] == meta["knowledge_id"] == kid
                and meta["generated_at"] == "2026-09-17"
                and meta["updated_at"] == TO_DATE
                and meta["status"] == "review"
                and meta["access_tier"] == "internal",
                "formal MD date/status drift: " + kid)
        row = batch.one(local_rows, knowledge_id=kid, version=meta["version"])
        require(row["file"] == (Path(doc_rel).relative_to(ASSET).as_posix())
                and row["generated_at"] == "2026-09-17"
                and row["updated_at"] == "2026-09-17"
                and row["is_current"] == "true",
                "local version row drift: " + kid)
        edits[(kid, meta["version"])] = {"updated_at": TO_DATE}
    new_local = batch.rewrite(original[LOCAL].decode("utf-8"), "VERSION_INDEX.md",
                              edits, ("knowledge_id", "version")).encode("utf-8")
    prior = json.loads(original[GLOBAL + "catalog.json"])
    require(prior["catalog_digest"] == builder.digest(
        {key: value for key, value in prior.items() if key != "catalog_digest"}),
        "prior catalog digest drift")
    with tempfile.TemporaryDirectory(prefix="paishu-health-date-") as temp:
        overlay = Path(temp) / "knowledge-retrieval"
        overlay.mkdir()
        for asset in validator.discover_assets(root):
            asset_rel = asset.relative_to(root)
            for zone in validator.ZONE_NAMES:
                shutil.copytree(asset / zone, overlay / asset_rel / zone,
                                copy_function=batch.clone_file)
        destination = overlay / LOCAL
        destination.unlink()
        destination.write_bytes(new_local)
        issues, _ = validator.validate_asset(overlay / ASSET, overlay, date(2026, 9, 28))
        require(not issues, "asset validation failed: " + "; ".join(issues[:3]))
        after = builder.build_records(overlay, "2026-09-28")
        require(after["documents"] == prior["documents"]
                and after["sources"] == prior["sources"]
                and after["tags"] == prior["tags"],
                "document/source/tag drift")
        before_versions = {(row["asset_path"], row["knowledge_id"], row["version"]): row
                           for row in prior["versions"]}
        after_versions = {(row["asset_path"], row["knowledge_id"], row["version"]): row
                          for row in after["versions"]}
        require(before_versions.keys() == after_versions.keys(), "version set drift")
        changed = set()
        for key, current in after_versions.items():
            previous = before_versions[key]
            if current != previous:
                require(key[0] == ASSET and (key[1], key[2]) in edits
                        and {field for field in current if current[field] != previous[field]}
                        == {"updated_at"}
                        and previous["updated_at"] == "2026-09-17"
                        and current["updated_at"] == TO_DATE,
                        "version field drift: " + key[1])
                changed.add((key[1], key[2]))
        require(changed == set(edits), "version update coverage drift")
        generated = Path(temp) / "catalog"
        generated.mkdir()
        builder.write_catalog(generated, after)
        changes = {LOCAL: new_local}
        for name in batch.OUTPUTS:
            rel = GLOBAL + name
            before = checked(root, rel)
            original[rel] = before
            now = batch.regular(generated / name)
            if now != before:
                require(name in {"VERSION_INDEX.md", "catalog.json"},
                        "unexpected global output drift: " + name)
                changes[rel] = now
        require(set(changes) == {LOCAL, GLOBAL + "VERSION_INDEX.md",
                                GLOBAL + "catalog.json"},
                "changed path set drift")
    return original, changes, {"knowledge_ids": sorted(selected), "changed_cells": 16,
                               "changed_paths": sorted(changes),
                               "catalog_digest": builder.digest(after)}


def run(root: Path, apply: bool) -> dict:
    original, changes, info = precompute(root)
    if not apply:
        return {"ok": True, "mode": "dry_run", **info, "mutation_authority": False}
    written = []
    try:
        for rel, data in original.items():
            require(checked(root, rel) == data, "prestate changed: " + rel)
        for rel, data in changes.items():
            require(checked(root, rel) == original[rel], "write race: " + rel)
            batch.atomic(batch.ensure_parents(root, rel), data)
            written.append(rel)
        actual = builder.build_records(root, "2026-09-28")
        require(builder.digest(actual) == info["catalog_digest"],
                "post-write catalog digest drift")
    except Exception:
        for rel in reversed(written):
            require(checked(root, rel) == changes[rel], "rollback race: " + rel)
            batch.atomic(batch.ensure_parents(root, rel), original[rel])
        raise
    return {"ok": True, "mode": "applied", **info, "mutation_authority": True}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.root.resolve(), args.apply), ensure_ascii=False, indent=2))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
