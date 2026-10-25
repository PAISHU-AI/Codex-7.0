#!/usr/bin/env python3
"""Prepare 28 current review/internal template corrections from frozen r13.

The two exact obsolete sentences are the only body replacements. No SOURCE,
old MD, status, access tier, source lineage, or vector file is changed.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import prepare_review_wording_batch15 as prior_batch
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

ROOT_LEDGER = "10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r13__20260928.json"
ROOT_LEDGER_SHA = "sha256:44e14e8de1f88cb4569b2140dcead8e7c13fa882ac3c3b30e91fe8f5f5f328eb"
MANIFEST = "10_GOVERNANCE/global-markdown-first-catalog/REVIEW_WORDING_BATCH28_PRESTATE__20260928.json"
DATE = "2026-09-28"
STAMP = "20260928"


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def transform(old_text: str, old_meta: dict[str, str], old_rel: str,
              source_hash: str, access_tier: str = "internal") -> str:
    kid = old_meta["knowledge_id"]
    require(old_meta["id"] == kid and old_meta["status"] == "review"
            and old_meta["freshness_status"] == "pending_review"
            and access_tier in {"internal", "confidential"}
            and old_meta["access_tier"] == access_tier
            and old_meta["owner"] == "PAISHU"
            and old_meta["last_verified_at"] == "null",
            "old metadata drift: " + kid)
    candidate = (prior_batch.NEW_CANDIDATE if access_tier == "internal" else
                 "- This is the current registered document version for this knowledge_id, "
                 "but it remains review/pending_review/confidential and is local-only.")
    boundary = (prior_batch.NEW_BOUNDARY if access_tier == "internal" else
                "- Use only for authorized local review. Do not publish, retrieve as active, "
                "or send this confidential content to a provider/vector/runtime.")
    body = prior_batch.replace_one(
        old_text, prior_batch.OLD_CANDIDATE,
        candidate, kid + ":candidate")
    body = prior_batch.replace_one(
        body, prior_batch.OLD_BOUNDARY,
        boundary, kid + ":boundary")
    match = re.fullmatch(r"(\d+)\.(\d+)", old_meta["version"])
    require(match is not None, "old version format drift: " + kid)
    version = f"{match.group(1)}.{int(match.group(2)) + 1}"
    for field, value in (("version", version), ("generated_at", DATE),
                         ("updated_at", DATE), ("supersedes", old_rel)):
        body, count = re.subn(rf"^{field}: .*$", f'{field}: "{value}"',
                              body, count=1, flags=re.MULTILINE)
        require(count == 1, "frontmatter field drift: " + kid + ":" + field)
    body = body.rstrip("\n") + (
        "\n\n- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；"
        "未核定全文来源、权利和现时适用性。\n\n"
        "<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=null "
        "authority_scope=project-knowledge source_hash=" + source_hash +
        " freshness_status=pending_review supersedes=" + old_rel +
        " superseded_by=none -->\n")
    return body


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_changed")
    old_ledger_bytes = batch.regular(root / ROOT_LEDGER)
    require(ledger.sha256(old_ledger_bytes) == ROOT_LEDGER_SHA,
            "r13 pre-hash drift")
    old_ledger = json.loads(old_ledger_bytes)
    ledger.verify_old_digest(old_ledger)
    records = {row["knowledge_id"]: row for row in old_ledger["records"]}
    catalog = json.loads((root / batch.GLOBAL / "catalog.json").read_text(encoding="utf-8"))
    current = {row["knowledge_id"]: row for row in catalog["documents"]}
    selected = []
    for kid, doc in current.items():
        if doc["status"] != "review" or doc["access_tier"] != "internal":
            continue
        path = root / doc["document_path"]
        body = batch.regular(path).decode("utf-8")
        if prior_batch.OLD_CANDIDATE in body or prior_batch.OLD_BOUNDARY in body:
            require(body.count(prior_batch.OLD_CANDIDATE) == 1
                    and body.count(prior_batch.OLD_BOUNDARY) == 1,
                    "template pair coverage drift: " + kid)
            selected.append(kid)
    require(len(selected) == 28, "selected 28 scope drift")
    output_bytes: dict[str, bytes] = {}
    items = []
    source_paths: set[str] = set()
    assets: set[str] = set()
    for kid in sorted(selected):
        doc = current[kid]
        record = records[kid]
        asset = doc["asset_path"]
        old_full = doc["document_path"]
        old_rel = Path(old_full).relative_to(asset).as_posix()
        old_path = root / old_full
        old_bytes = batch.regular(old_path)
        require(record["current_document_path"] == old_full
                and record["current_document_sha256"] == ledger.sha256(old_bytes)
                and record["status"] == "review"
                and record["access_tier"] == "internal"
                and record["source_ids"] == doc["source_ids"]
                and record["source_ref"] == doc["source_ref"],
                "r13 current record drift: " + kid)
        meta = validator.parse_frontmatter(old_path)
        require(validator.split_values(meta["source_ids"]) == doc["source_ids"]
                and meta["source_ref"] == doc["source_ref"],
                "old MD source drift: " + kid)
        source_rows = batch.table_rows(
            root / asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md",
            "SOURCE_INDEX.md")
        for sid in doc["source_ids"]:
            sr = batch.one(source_rows, source_id=sid)
            source_rel = sr["relative_path"]
            source_full = asset + "/" + source_rel
            source_bytes = batch.regular(root / source_full)
            require(sr["access_tier"] == "internal"
                    and sr["sha256"] == ledger.sha256(source_bytes)
                    and kid in validator.split_values(sr["linked_knowledge_ids"]),
                    "registered source drift: " + kid + ":" + sid)
            source_paths.add(source_full)
        primary = batch.one(source_rows, relative_path=doc["source_ref"])
        old_name = Path(old_rel).name
        require(old_name.endswith("__20260917.md"),
                "old filename scope drift: " + kid)
        new_name = old_name.replace("__20260917.md", "__" + STAMP + ".md")
        new_rel = validator.KNOWLEDGE_DIR + "/" + new_name
        new_full = asset + "/" + new_rel
        require(not (root / new_full).exists(), "new filename occupied: " + new_full)
        output_bytes[new_full] = transform(
            old_bytes.decode("utf-8"), meta, old_rel, primary["sha256"]).encode("utf-8")
        items.append({"knowledge_id": kid, "asset_path": asset,
                      "old_file": old_rel, "new_file": new_rel})
        assets.add(asset)
    required = {batch.MARKER, *(batch.GLOBAL + "/" + name for name in batch.OUTPUTS)}
    required.update(source_paths)
    for asset in assets:
        required.update(asset + "/" + validator.GOVERNANCE_DIR + "/" + name
                        for name in batch.INDEXES)
    for item in items:
        asset = item["asset_path"]
        required.add(asset + "/" + item["old_file"])
        required.add(asset + "/" + item["new_file"])
    hashes = {}
    for rel in sorted(required):
        data = output_bytes[rel] if rel in output_bytes else batch.regular(
            batch.ensure_parents(root, rel))
        hashes[rel] = "sha256:" + batch.sha(data)
    manifest = {"schema_version": batch.SCHEMA, "business_date": DATE,
                "items": items, "sha256": hashes}
    payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "knowledge_ids": sorted(selected), "new_documents": len(output_bytes),
              "asset_count": len(assets), "unique_source_files": len(source_paths),
              "manifest_sha256": ledger.sha256(payload)}
    if not apply:
        return result
    created: list[Path] = []
    try:
        for rel, data in sorted(output_bytes.items()):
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
