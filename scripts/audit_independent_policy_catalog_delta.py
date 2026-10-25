#!/usr/bin/env python3
"""Read-only, fail-closed catalog delta audit for five independent policy cards.

This checks a prospective global catalog *after* a separately authorized local
landing. It does not create assets, replace the catalog, extend the disposition
ledger, or grant any publication authority.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_global_catalog as builder


BASELINE_SHA = "99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f"
PARENT = "80-政策风险权利与敏感边界/81-政策法规与平台规则"
TARGETS = {
    "KB-81-PORTLAND-FRT-PUBLIC-PLACE-EXCEPTIONS": "portland-facial-recognition-ordinance",
    "KB-81-CN-ESSENTIAL-MEDICINES-2026-EFFECTIVE": "cn-essential-medicines-directory-2026",
    "KB-81-SH-9073-12TH-PLAN-HISTORICAL": "shanghai-9073-12th-plan",
    "KB-81-CN-FOOD-12TH-PLAN-OUTPUT-TARGET": "cn-food-industry-12th-plan-output",
    "KB-81-CN-PUBLIC-HOSPITAL-DRUG-SHARE-2017-TARGET": "cn-public-hospital-drug-share-2017",
}
SHA_RE = re.compile(r"sha256:[0-9a-f]{64}\Z")


class DeltaError(ValueError):
    pass


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise DeltaError(reason)


def keyed(rows: list[dict], key: str, label: str) -> dict[str, dict]:
    values = [row[key] for row in rows]
    require(len(values) == len(set(values)), f"duplicate_{label}")
    return dict(zip(values, rows))


def versions(rows: list[dict]) -> dict[tuple[str, str], dict]:
    values = [(row["knowledge_id"], row["version"]) for row in rows]
    require(len(values) == len(set(values)), "duplicate_version")
    return dict(zip(values, rows))


def checked_file(root: Path, relative: str) -> bytes:
    path = root / relative
    require(path.resolve().is_relative_to(root.resolve()), "path_outside_root:" + relative)
    require(path.is_file() and not path.is_symlink(), "missing_or_symlink:" + relative)
    return path.read_bytes()


def audit_delta(before: dict, after: dict, root: Path) -> dict:
    """Accept only five new review cards; existing catalog rows stay byte-equivalent."""
    require(before["schema_version"] == after["schema_version"] == builder.SCHEMA,
            "catalog_schema_drift")
    old_docs = keyed(before["documents"], "knowledge_id", "old_document")
    new_docs = keyed(after["documents"], "knowledge_id", "new_document")
    require(set(new_docs) == set(old_docs) | set(TARGETS), "document_identity_delta")
    require(all(new_docs[kid] == row for kid, row in old_docs.items()), "old_document_drift")

    old_sources = keyed(before["sources"], "global_source_key", "old_source")
    new_sources = keyed(after["sources"], "global_source_key", "new_source")
    require(all(new_sources.get(key) == row for key, row in old_sources.items()), "old_source_drift")
    old_versions, new_versions = versions(before["versions"]), versions(after["versions"])
    require(all(new_versions.get(key) == row for key, row in old_versions.items()), "old_version_drift")
    require(set(new_versions) - set(old_versions) == {(kid, "1.0") for kid in TARGETS},
            "new_version_delta")
    require(len(new_sources) - len(old_sources) == 5, "new_source_count")

    expected_source_keys: set[str] = set()
    for kid, slug in TARGETS.items():
        doc = new_docs[kid]
        asset = f"{PARENT}/{slug}"
        require(doc["asset_path"] == asset and doc["document_path"].startswith(
                asset + "/10_知识文档_KB/"), "target_path:" + kid)
        require(doc["status"] == "review" and doc["freshness_status"] == "pending_review"
                and doc["access_tier"] == "internal" and doc["owner"] == "PAISHU"
                and doc["last_verified_at"] == "null" and doc["effective_until"] == "null",
                "target_governance:" + kid)
        require(doc["knowledge_types"] == ["fact"] and len(doc["source_ids"]) == 1,
                "target_type_or_sources:" + kid)
        require(doc["source_ref"].startswith("00_知识源文件_SOURCE/")
                and ".." not in Path(doc["source_ref"]).parts,
                "target_source_ref:" + kid)
        source_id = doc["source_ids"][0]
        source_key = asset + "#" + source_id
        expected_source_keys.add(source_key)
        source = new_sources.get(source_key)
        require(source is not None and source["asset_path"] == asset
                and source["source_id"] == source_id
                and source["relative_path"] == doc["source_ref"]
                and source["access_tier"] == "internal"
                and SHA_RE.fullmatch(source["sha256"]) is not None,
                "target_source_identity:" + kid)
        source_bytes = checked_file(root, asset + "/" + source["relative_path"])
        require(source["sha256"] == "sha256:" + hashlib.sha256(source_bytes).hexdigest(),
                "target_source_hash:" + kid)
        document_bytes = checked_file(root, doc["document_path"])
        require(document_bytes.startswith(b"---\n"), "target_frontmatter_missing:" + kid)
        version = new_versions[(kid, "1.0")]
        require(version["asset_path"] == asset and version["file"] == doc["document_path"].removeprefix(asset + "/")
                and version["is_current"] == "true" and version["supersedes"] == "null"
                and version["superseded_by"] == "null", "target_version:" + kid)

    require(set(new_sources) - set(old_sources) == expected_source_keys,
            "new_source_identity_delta")
    require(after["asset_count"] == before["asset_count"] + 5
            and after["document_count"] == before["document_count"] + 5
            and after["source_count"] == before["source_count"] + 5
            and after["index_count"] == before["index_count"] + 20
            and len(after["versions"]) == len(before["versions"]) + 5,
            "catalog_count_delta")
    before_status = Counter(row["status"] for row in before["documents"])
    after_status = Counter(row["status"] for row in after["documents"])
    require(after_status == before_status + Counter(review=5), "status_delta")
    require(all(kid not in ids for kid in TARGETS for ids in before["tags"].values()),
            "target_already_tagged")
    for tag in set(before["tags"]) | set(after["tags"]):
        old_members = set(before["tags"].get(tag, []))
        new_members = set(after["tags"].get(tag, []))
        require(new_members & set(old_docs) == old_members, "old_tag_drift:" + tag)
        require(new_members - set(old_docs) <= set(TARGETS), "extra_tagged_id:" + tag)
    return {"ok": True, "added_ids": sorted(TARGETS), "unchanged_ids": len(old_docs),
            "sources_added": 5, "versions_added": 5, "status": dict(after_status),
            "mutation_authority": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--knowledge-root", type=Path, required=True)
    parser.add_argument("--business-date", required=True)
    args = parser.parse_args()
    try:
        baseline_bytes = args.baseline.read_bytes()
        require(hashlib.sha256(baseline_bytes).hexdigest() == BASELINE_SHA,
                "baseline_catalog_sha_drift")
        before = json.loads(baseline_bytes)
        after = builder.build_records(args.knowledge_root, args.business_date)
        result = audit_delta(before, after, args.knowledge_root)
    except (DeltaError, builder.CatalogError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc), "mutation_authority": False}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
