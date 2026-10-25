#!/usr/bin/env python3
"""Read-only, fail-closed preflight for the five health-policy revision candidates.

This checks candidate bytes and the frozen formal prestate. It never writes a
SOURCE, knowledge document, index, marker, ledger, backup, or vector record.
Passing is readiness evidence for a separately authorized transaction, not an
approval or a semantic/rights review.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_health_policy_five_ledger as ledger
from scripts.validate_markdown_first_knowledge_assets import (
    INDEX_COLUMNS, clean_cell, parse_frontmatter, parse_markdown_table, split_values,
)


class PreflightError(ValueError):
    """An exact candidate or formal-prestate check failed."""


ROOT = Path("knowledge-retrieval")
GOVERNANCE = ROOT / "10_GOVERNANCE/global-markdown-first-catalog"
PACK = GOVERNANCE / "health-policy-five-prepublication"
ASSET = ROOT / ledger.ASSET
DAY = "20260926"
README_SHA = "ece6fc286c5230b7665af4ee66a732cdfa12d1e5fbc325311069690aca642dc2"
EXPECTED_PRESTATE = {
    ROOT / ".paishu-knowledge-root.json": "fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413",
    GOVERNANCE / "catalog.json": "99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f",
    GOVERNANCE / "FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json": "3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609",
    GOVERNANCE / "HEALTH_POLICY_FIVE_ID_REVISION_READINESS__20260926.md": "4a94c10239598e141b46d488b58e57366b6c4a0c5cf32844686808e582996a4f",
    ASSET / "20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md": "d7ce5eabe656b839052173288faad0ffda6ba67056a7ed281fd071df391e3b3d",
    ASSET / "20_治理索引_GOVERNANCE/SOURCE_INDEX.md": "bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052",
    ASSET / "20_治理索引_GOVERNANCE/VERSION_INDEX.md": "a952229736ff76c054d2fccc4cbdf409448064b33d048d5c85f17d2a0ef38d2f",
    ASSET / "20_治理索引_GOVERNANCE/TAG_INDEX.md": "7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d",
    GOVERNANCE / "KNOWLEDGE_INDEX.md": "b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf",
    GOVERNANCE / "SOURCE_INDEX.md": "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    GOVERNANCE / "HEALTH_POLICY_FIVE_ID_PRESTATE_CORRECTION__20260926.md": "13d5a6e538775bbda33e51f4e7b8b30d1c52f3846838ef590ad05c3e2ea6a88c",
    GOVERNANCE / "VERSION_INDEX.md": "acdfd9d6ef34e086a87445f956aff91433fb6af0301e47786205241cf4e53c53",
    GOVERNANCE / "TAG_INDEX.md": "11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f",
    GOVERNANCE / "ASSET_INDEX.md": "a7a303159ae44aed3259a83f67c12e7ce6dd6fd59c2d2fa6fbea36ce6f391de9",
}
EXPECTED_CANDIDATES = {
    "074FD6402746": ("f47cf7ed7e2ee6ac8fa8bf80fd364769df20eff92323914a89425fd6f74790a7",
                         "0ae0a269c1ea8611b11825716ffbc01a77b45cccc52fbf77cf1bee30bc885258"),
    "775C81CD57D6": ("7710135f8e79dca6cccbdac840a25467e35b57242146b1c40e2b35f69f146562",
                         "3e155e85c8eb0965ccebf88bcdbdfa50965edb22b5ec04f98eae6c4545b8b956"),
    "DCB9B5017419": ("43aedf4b56a4453211450960931ec7a12906338ff46c93c2e8ae57feb3ab7c18",
                         "0e66d5da8e4b8e95045cba0e44ae03204e8304df99769f82291f1703acbba206"),
    "F396C4ADFBDA": ("f0b471b598ffada56cacbbfaf85cc031cb8dba3124e79a33dca5fbcb34d8ba8d",
                         "0211c92b998ad15551ee188f810f87bbde3648f4a20bd0b62c9e54c49589562c"),
    "F493DE88FB31": ("8374e906fd30c7d4fd380c3415da7ac8c3341713867f01144d8afebbca6a3888",
                         "0aa0a61a0458c602c0c5e4c3f54d7ab93c8f78f567729ffd3aaaa74a2cf4bd9a"),
}
HEADINGS = (
    "## Applicable scope", "## Core knowledge", "## Evidence and source mapping",
    "## Conflicts, uncertainty, and missing information", "## Usage boundary",
    "## Review record",
)
UNCHANGED_FIELDS = (
    "id", "knowledge_id", "title", "status", "freshness_status", "owner",
    "access_tier", "source_date", "effective_from", "last_verified_at",
    "last_reviewed", "review_due_at", "effective_until", "tags", "superseded_by",
)


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise PreflightError(reason)


def file_sha(path: Path) -> str:
    require(path.is_file() and not path.is_symlink(), "missing_or_symlink:" + str(path))
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def candidate_pair(project: Path, suffix: str, source_rows: dict[str, dict[str, str]]) -> dict:
    kid = "KB-71-HEALTH-REPORT-" + suffix
    _, old_md_sha, old_sid, old_source_sha = ledger.TARGETS[kid]
    pack = project / PACK
    drafts = list((pack / "knowledge-drafts").glob(f"*-{suffix.casefold()}-*__{DAY}.md"))
    require(len(drafts) == 1, "candidate_document_count:" + kid)
    draft = drafts[0]
    source = pack / "source-references" / f"URL_REFERENCE__{suffix}.md"
    expected_source_sha, expected_draft_sha = EXPECTED_CANDIDATES[suffix]
    require(file_sha(source) == expected_source_sha, "candidate_source_drift:" + kid)
    require(file_sha(draft) == expected_draft_sha, "candidate_document_drift:" + kid)
    metadata = parse_frontmatter(draft)
    old_rel = metadata.get("supersedes", "")
    require(old_rel.startswith("10_知识文档_KB/") and old_rel.endswith("__20260917.md"),
            "invalid_supersedes:" + kid)
    old_doc = project / ASSET / old_rel
    require(file_sha(old_doc) == old_md_sha, "old_document_drift:" + kid)
    old_metadata = parse_frontmatter(old_doc)
    require(all(metadata.get(field) == old_metadata.get(field) for field in UNCHANGED_FIELDS),
            "protected_metadata_drift:" + kid)
    require(metadata.get("version") == "1.1", "candidate_version_drift:" + kid)
    require(metadata.get("generated_at") == "2026-09-26"
            and metadata.get("updated_at") == "2026-09-26", "candidate_date_drift:" + kid)
    new_sid = ledger.source_id(suffix, DAY)
    require(split_values(metadata.get("source_ids", "")) == [old_sid, new_sid],
            "candidate_source_ids_drift:" + kid)
    expected_ref = f"00_知识源文件_SOURCE/SRC-{DAY}-001/URL_REFERENCE__{suffix}.md"
    require(metadata.get("source_ref") == expected_ref, "candidate_source_ref_drift:" + kid)
    require(metadata.get("schema_version") == "paishu/markdown-knowledge-document-v1",
            "candidate_schema_drift:" + kid)
    body = draft.read_text(encoding="utf-8")
    require(all(body.count(heading) == 1 for heading in HEADINGS), "candidate_sections_drift:" + kid)
    reference = source.read_text(encoding="utf-8")
    require(new_sid in reference and kid in reference and "未登记" in reference
            and "不允许推断" in reference and "权利" in reference,
            "candidate_reference_boundary_drift:" + kid)
    old_source = source_rows.get(old_sid)
    require(old_source is not None, "old_source_index_missing:" + kid)
    old_source_rel = clean_cell(old_source["relative_path"])
    require(clean_cell(old_source["sha256"]) == "sha256:" + old_source_sha
            and file_sha(project / ASSET / old_source_rel) == old_source_sha,
            "old_source_drift:" + kid)
    formal_doc = project / ASSET / "10_知识文档_KB" / draft.name
    formal_source = project / ASSET / expected_ref
    require(not formal_doc.exists() and not formal_source.exists(), "formal_target_occupied:" + kid)
    require(draft.name == old_doc.name.replace("__20260917.md", f"__{DAY}.md"),
            "candidate_filename_drift:" + kid)
    return {
        "knowledge_id": kid,
        "old_document": str(old_doc.relative_to(project)),
        "old_document_sha256": "sha256:" + old_md_sha,
        "old_source_id": old_sid,
        "old_source_sha256": "sha256:" + old_source_sha,
        "candidate_document": str(draft.relative_to(project)),
        "candidate_document_sha256": "sha256:" + expected_draft_sha,
        "candidate_reference": str(source.relative_to(project)),
        "candidate_reference_sha256": "sha256:" + expected_source_sha,
        "proposed_source_id": new_sid,
        "formal_document_target": str(formal_doc.relative_to(project)),
        "formal_source_target": str(formal_source.relative_to(project)),
    }


def preflight(project_root: Path, business_day: str | None = None) -> dict:
    project = project_root.resolve()
    day = business_day or datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d")
    require(day == DAY, "business_date_drift:expected_" + DAY + ":actual_" + day)
    require(file_sha(project / PACK / "README.md") == README_SHA, "candidate_manifest_drift")
    for relative, expected_sha in EXPECTED_PRESTATE.items():
        require(file_sha(project / relative) == expected_sha, "formal_prestate_drift:" + str(relative))
    source_index = project / ASSET / "20_治理索引_GOVERNANCE/SOURCE_INDEX.md"
    rows = parse_markdown_table(source_index, INDEX_COLUMNS["SOURCE_INDEX.md"])
    source_rows = {clean_cell(row["source_id"]): row for row in rows}
    require(len(source_rows) == len(rows), "duplicate_source_id")
    global_source_text = (project / GOVERNANCE / "SOURCE_INDEX.md").read_text(encoding="utf-8")
    local_source_text = source_index.read_text(encoding="utf-8")
    for suffix in ledger.SUFFIXES:
        new_sid = ledger.source_id(suffix, DAY)
        require(new_sid not in source_rows and new_sid not in global_source_text
                and new_sid not in local_source_text, "proposed_source_id_occupied:" + new_sid)
    require(not (project / ASSET / f"00_知识源文件_SOURCE/SRC-{DAY}-001").exists(),
            "new_source_batch_occupied")
    require(not (project / GOVERNANCE / f"FULL_CORPUS_DISPOSITION_LEDGER__r09__{DAY}.json").exists()
            and not (project / GOVERNANCE / f"FULL_CORPUS_DISPOSITION_LEDGER__r09__{DAY}.md").exists(),
            "r09_target_occupied")
    draft_files = list((project / PACK / "knowledge-drafts").glob("*.md"))
    reference_files = list((project / PACK / "source-references").glob("*.md"))
    require(len(draft_files) == len(reference_files) == 5, "candidate_file_count")
    pairs = [candidate_pair(project, suffix, source_rows) for suffix in ledger.SUFFIXES]
    modified = [
        ROOT / ".paishu-knowledge-root.json",
        ASSET / "20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md",
        ASSET / "20_治理索引_GOVERNANCE/SOURCE_INDEX.md",
        ASSET / "20_治理索引_GOVERNANCE/VERSION_INDEX.md",
        ASSET / "20_治理索引_GOVERNANCE/TAG_INDEX.md",
        GOVERNANCE / "KNOWLEDGE_INDEX.md",
        GOVERNANCE / "SOURCE_INDEX.md",
        GOVERNANCE / "VERSION_INDEX.md",
        GOVERNANCE / "TAG_INDEX.md",
        GOVERNANCE / "catalog.json",
    ]
    created = [Path(pair[key]) for pair in pairs
               for key in ("formal_source_target", "formal_document_target")]
    created += [GOVERNANCE / f"FULL_CORPUS_DISPOSITION_LEDGER__r09__{DAY}.json",
                GOVERNANCE / f"FULL_CORPUS_DISPOSITION_LEDGER__r09__{DAY}.md"]
    require(len(modified) == 10 and len(created) == 12 and len(set(modified + created)) == 22,
            "transaction_target_set_drift")
    plan_binding = {
        "schema": "paishu/health-policy-five-exact-local-plan-v1",
        "business_date": day,
        "base_plan_sha256": "sha256:" + EXPECTED_PRESTATE[GOVERNANCE / ledger.PLAN_NAME],
        "correction_sha256": "sha256:" + EXPECTED_PRESTATE[GOVERNANCE / ledger.CORRECTION_NAME],
        "candidate_manifest_sha256": "sha256:" + README_SHA,
        "prestate_sha256": {str(path): "sha256:" + digest
                             for path, digest in sorted(EXPECTED_PRESTATE.items(), key=lambda item: str(item[0]))},
        "engine_sha256": {
            "scripts/preflight_health_policy_five_candidates.py": "sha256:" + file_sha(
                project / "scripts/preflight_health_policy_five_candidates.py"),
            "scripts/refresh_health_policy_five_ledger.py": "sha256:" + file_sha(
                project / "scripts/refresh_health_policy_five_ledger.py"),
            "scripts/build_markdown_first_global_catalog.py": "sha256:" + file_sha(
                project / "scripts/build_markdown_first_global_catalog.py"),
        },
        "pairs": pairs,
        "modify_exact_paths": sorted(str(path) for path in modified),
        "create_exact_paths": sorted(str(path) for path in created),
        "expected_post_state": {
            "current_knowledge_ids": 763,
            "sources": 858,
            "formal_markdown_versions": 787,
            "statuses": {"active": 93, "review": 658, "deprecated": 12},
            "enabled_vector_documents": 80,
        },
        "exclusions": [
            "old registered SOURCE and old formal MD bytes",
            "all non-target knowledge IDs and access tiers",
            "database, vector, collection, Provider, Portable, Live, Current",
            "deletion, disablement, external publication",
        ],
    }
    digest = sha256(json.dumps(plan_binding, ensure_ascii=False, sort_keys=True,
                               separators=(",", ":")).encode("utf-8")).hexdigest()
    return {
        "schema": "paishu/health-policy-five-candidate-preflight-v1",
        "ok": True,
        "mode": "read_only",
        "business_date": day,
        "candidate_pairs": pairs,
        "candidate_count": len(pairs),
        "formal_prestate_files": len(EXPECTED_PRESTATE),
        "old_sources_verified": len(pairs),
        "old_documents_verified": len(pairs),
        "target_collisions": 0,
        "transaction_plan_digest_sha256": "sha256:" + digest,
        "planned_modified_paths": len(modified),
        "planned_created_paths": len(created),
        "plan_binding": plan_binding,
        "execution_ready": False,
        "remaining_gates": [
            "PAISHU 逐篇适用性及来源再利用权利审查",
            "工作区外精确备份创建并恢复验证",
            "与本次候选和前态指纹绑定的本地 A1 授权",
            "执行时平台写权限与即时前态复核",
        ],
        "mutation_authority": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = preflight(args.project_root)
    except (PreflightError, OSError, UnicodeError, ValueError, KeyError) as exc:
        print(json.dumps({"ok": False, "mode": "read_only", "error": str(exc),
                          "mutation_authority": False}, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
