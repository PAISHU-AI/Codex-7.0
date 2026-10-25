#!/usr/bin/env python3
"""Freeze 24 local-only confidential review wording revisions from r14."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import prepare_review_wording_batch15 as phrases
from scripts import prepare_review_wording_batch28 as prior
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

LEDGER = "10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r14__20260928.json"
LEDGER_SHA = "sha256:865bb62dd445e743113e039fbdc8a41a1983b30d75b9c1fa4cf82b7faeaf88a4"
MANIFEST = "10_GOVERNANCE/global-markdown-first-catalog/CONFIDENTIAL_REVIEW_WORDING_BATCH24_PRESTATE__20260928.json"
DATE = "2026-09-28"


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_changed")
    old_bytes = batch.regular(root / LEDGER)
    require(ledger.sha256(old_bytes) == LEDGER_SHA, "r14_pre_hash_drift")
    old = json.loads(old_bytes)
    ledger.verify_old_digest(old)
    records = {row["knowledge_id"]: row for row in old["records"]}
    catalog = json.loads(batch.regular(root / batch.GLOBAL / "catalog.json"))
    current = {row["knowledge_id"]: row for row in catalog["documents"]}
    require(len(current) == len(records) == 763, "current_id_set_drift")
    selected = []
    for kid, doc in current.items():
        if doc["status"] != "review" or doc["access_tier"] != "confidential":
            continue
        body = batch.regular(root / doc["document_path"])
        old_a = phrases.OLD_CANDIDATE.encode()
        old_b = phrases.OLD_BOUNDARY.encode()
        if old_a in body or old_b in body:
            require(body.count(old_a) == body.count(old_b) == 1,
                    "template_pair_coverage_drift:" + kid)
            selected.append(kid)
    require(len(selected) == 24, "selected_24_scope_drift")
    output: dict[str, bytes] = {}
    items = []
    source_paths: set[str] = set()
    assets: set[str] = set()
    for kid in sorted(selected):
        doc = current[kid]
        record = records[kid]
        asset = doc["asset_path"]
        old_full = doc["document_path"]
        old_rel = Path(old_full).relative_to(asset).as_posix()
        old_data = batch.regular(root / old_full)
        require(record["current_document_path"] == old_full
                and record["current_document_sha256"] == ledger.sha256(old_data)
                and record["status"] == "review"
                and record["freshness_status"] == "pending_review"
                and record["access_tier"] == "confidential"
                and record["published_external_id"] is None
                and record["source_ids"] == doc["source_ids"]
                and record["source_ref"] == doc["source_ref"],
                "r14_current_record_drift:" + kid)
        meta = validator.parse_frontmatter(root / old_full)
        require(validator.split_values(meta["source_ids"]) == doc["source_ids"]
                and meta["source_ref"] == doc["source_ref"],
                "old_md_source_drift:" + kid)
        rows = batch.table_rows(
            root / asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md",
            "SOURCE_INDEX.md")
        for sid in doc["source_ids"]:
            source = batch.one(rows, source_id=sid)
            source_full = asset + "/" + source["relative_path"]
            require(source["access_tier"] == "confidential"
                    and source["sha256"] == ledger.sha256(batch.regular(root / source_full))
                    and kid in validator.split_values(source["linked_knowledge_ids"]),
                    "registered_source_drift:" + kid + ":" + sid)
            source_paths.add(source_full)
        primary = batch.one(rows, relative_path=doc["source_ref"])
        old_name = Path(old_rel).name
        require(old_name.endswith("__20260917.md"), "old_filename_drift:" + kid)
        new_name = old_name.replace("__20260917.md", "__20260928.md")
        new_rel = validator.KNOWLEDGE_DIR + "/" + new_name
        new_full = asset + "/" + new_rel
        require(not (root / new_full).exists(), "new_filename_occupied:" + kid)
        output[new_full] = prior.transform(
            old_data.decode("utf-8"), meta, old_rel, primary["sha256"],
            "confidential").encode("utf-8")
        items.append({"knowledge_id": kid, "asset_path": asset,
                      "old_file": old_rel, "new_file": new_rel,
                      "access_tier": "confidential"})
        assets.add(asset)
    required = {batch.MARKER, *(batch.GLOBAL + "/" + name for name in batch.OUTPUTS)}
    required.update(source_paths)
    for asset in assets:
        required.update(asset + "/" + validator.GOVERNANCE_DIR + "/" + name
                        for name in batch.INDEXES)
    for item in items:
        required.add(item["asset_path"] + "/" + item["old_file"])
        required.add(item["asset_path"] + "/" + item["new_file"])
    hashes = {}
    for rel in sorted(required):
        data = output[rel] if rel in output else batch.regular(batch.ensure_parents(root, rel))
        hashes[rel] = "sha256:" + batch.sha(data)
    manifest = {"schema_version": batch.SCHEMA, "business_date": DATE,
                "items": items, "sha256": hashes}
    payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "selected": len(items), "assets": len(assets),
              "unique_sources": len(source_paths),
              "manifest_sha256": ledger.sha256(payload),
              "confidential_content_exported": False}
    if not apply:
        return result
    created: list[Path] = []
    try:
        for rel, data in sorted(output.items()):
            target = root / rel
            with target.open("xb") as stream:
                created.append(target)
                stream.write(data)
        target = root / MANIFEST
        with target.open("xb") as stream:
            created.append(target)
            stream.write(payload)
    except Exception:
        for target in reversed(created):
            target.unlink(missing_ok=True)
        raise
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.root.resolve(), args.apply),
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
