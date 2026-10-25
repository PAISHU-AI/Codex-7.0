#!/usr/bin/env python3
"""Create the r09 full-corpus navigation snapshot from frozen r08 and current catalog.

The default mode is read-only.  --apply creates only the two named r09 files.
No classification, source, publication, or knowledge content is repaired here.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_global_catalog as catalog_builder
from scripts import refresh_full_corpus_disposition_ledger as prior


CATALOG_DIR = Path("knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog")
OLD_JSON = CATALOG_DIR / "FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json"
OLD_MD = CATALOG_DIR / "FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.md"
OUTPUT_JSON = CATALOG_DIR / "FULL_CORPUS_DISPOSITION_LEDGER__r09__20260928.json"
OUTPUT_MD = CATALOG_DIR / "FULL_CORPUS_DISPOSITION_LEDGER__r09__20260928.md"
OLD_SHA = "sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609"
OLD_MD_SHA = "sha256:9c03b278ed41862f80cee635a60edff94fa8483fb4f27256db4ec429119dd999"
OLD_DIGEST = "sha256:f9f06dd30c4d335bc42df522e416c2fdcc7dcb0a6369d428bac7b1f92131d22a"
CURRENT_INPUT_SHA = {
    str(CATALOG_DIR / "KNOWLEDGE_INDEX.md"): "sha256:3e899dab62d36d7e38c4de6ca0f031fb4462d0357b6973d23cd930c91b2f433c",
    str(CATALOG_DIR / "SOURCE_INDEX.md"): "sha256:f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    str(CATALOG_DIR / "TAG_INDEX.md"): "sha256:11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f",
    str(CATALOG_DIR / "VERSION_INDEX.md"): "sha256:fa39bcb90c2a43629a40c6e7fbb861ca68a3b78b21fd637e249ccaa7f11d17af",
    str(CATALOG_DIR / "catalog.json"): "sha256:3e1562678384a321c48ae1d49c68fbeaa5479c1d2321efd135a225a009ad8285",
    str(CATALOG_DIR / "phase7-health-source-reconciliation/INVENTORY_V2.json"): "sha256:d90b294434f1653b0a4dad474b29125cf1c0a1d5ae00124581b21c705a030917",
    "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json": "sha256:178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
TARGET_IDS = frozenset({
    "KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-RAG-CARDS-A3AE97A6D779",
    "KB-71-HEALTH-REPORT-36FE4369C504",
    "KB-71-HEALTH-REPORT-43C4C2B01D13",
    "KB-71-HEALTH-REPORT-7A2DB0A12023",
    "KB-71-HEALTH-REPORT-BC627B5B2825",
    "KB-71-HEALTH-REPORT-CA061C585F1C",
    "KB-71-HEALTH-REPORT-CCF2642C9C0C",
    "KB-71-HEALTH-REPORT-EE4CFD7EBF7A",
})
CHANGED_INPUT_NAMES = frozenset({"KNOWLEDGE_INDEX.md", "VERSION_INDEX.md", "catalog.json"})


class RefreshError(ValueError):
    """A frozen prestate, scope, or source integrity gate failed."""


def require(condition: bool, code: str) -> None:
    if not condition:
        raise RefreshError(code)


def project_file(root: Path, relative: Path) -> Path:
    path = root / relative
    require(path.is_file() and not path.is_symlink(), "missing_or_symlink:" + str(relative))
    require(path.resolve().is_relative_to(root.resolve()), "path_escape:" + str(relative))
    return path


def verify_inputs(root: Path) -> tuple[dict, dict[str, str]]:
    old_json = project_file(root, OLD_JSON)
    old_md = project_file(root, OLD_MD)
    require(prior.sha256(old_json.read_bytes()) == OLD_SHA, "r08_file_sha_drift")
    require(prior.sha256(old_md.read_bytes()) == OLD_MD_SHA, "r08_md_sha_drift")
    old = json.loads(old_json.read_text(encoding="utf-8"))
    prior.verify_old_digest(old)
    require(old["ledger_digest"] == OLD_DIGEST, "r08_digest_drift")
    require(OLD_DIGEST in old_md.read_text(encoding="utf-8"), "r08_md_mismatch")
    require(set(old["source_inputs_sha256"]) == set(CURRENT_INPUT_SHA), "r08_input_set_drift")
    current: dict[str, str] = {}
    for relative, expected in CURRENT_INPUT_SHA.items():
        current[relative] = prior.sha256(project_file(root, Path(relative)).read_bytes())
        require(current[relative] == expected, "current_input_drift:" + relative)
    changed = {Path(key).name for key, value in current.items()
               if value != old["source_inputs_sha256"][key]}
    require(changed == CHANGED_INPUT_NAMES, "unexpected_input_delta:" + ",".join(sorted(changed)))
    return old, current


def verify_catalog(root: Path) -> dict:
    knowledge_root = root / "knowledge-retrieval"
    require(knowledge_root.is_dir() and not knowledge_root.is_symlink(), "knowledge_root_missing")
    # This rebuild validates all registered SOURCE hashes, local indexes, current
    # Markdown, and the byte identity of all eight global catalog projections.
    catalog = prior.verify_current_catalog(knowledge_root, "2026-09-28")
    body = {key: value for key, value in catalog.items() if key != "catalog_digest"}
    require(catalog.get("catalog_digest") == catalog_builder.digest(body), "catalog_digest_drift")
    require(catalog.get("business_date") == "2026-09-28", "catalog_date_drift")
    require(catalog.get("document_count") == 763 and catalog.get("source_count") == 853,
            "catalog_count_drift")
    return catalog


def reconcile(old: dict, catalog: dict, knowledge_root: Path,
              target_ids: frozenset[str] = TARGET_IDS, expected_count: int = 763) -> tuple[list[dict], list[str]]:
    before = prior.unique_by_id(old["records"], "r08")
    current = prior.unique_by_id(catalog["documents"], "catalog")
    require(len(before) == len(current) == expected_count, "id_count_drift")
    require(before.keys() == current.keys(), "id_set_drift")
    require(target_ids <= before.keys(), "target_id_missing")
    source_keys = {(row["asset_path"], row["source_id"]): row for row in catalog["sources"]}
    require(len(source_keys) == len(catalog["sources"]), "duplicate_source_key")
    result: list[dict] = []
    changed: set[str] = set()
    for previous in old["records"]:
        kid = previous["knowledge_id"]
        document = current[kid]
        for field in ("status", "freshness_status", "access_tier"):
            require(previous[field] == document[field], "governance_drift:" + kid + ":" + field)
        require(previous["source_ref"] == document["source_ref"]
                and previous["source_ids"] == document["source_ids"], "source_lineage_drift:" + kid)
        for source_id in previous["source_ids"]:
            require((document["asset_path"], source_id) in source_keys,
                    "source_id_unregistered:" + kid)
        registered = {source_keys[(document["asset_path"], sid)]["relative_path"]
                      for sid in previous["source_ids"]}
        require(previous["source_ref"] in registered, "source_ref_unregistered:" + kid)
        relative = document["document_path"]
        path = prior.checked_path(knowledge_root, relative)
        actual_sha = prior.sha256(path.read_bytes())
        updated = deepcopy(previous)
        updated["current_document_path"] = relative
        updated["current_document_sha256"] = actual_sha
        if kid in target_ids:
            expected_disposition = ("review_other" if kid.startswith("KB-51-")
                                    else "review_health_pdf_missing")
            require(previous["disposition"] == expected_disposition
                    and previous["status"] == "review"
                    and previous["freshness_status"] == "pending_review"
                    and previous["access_tier"] == "internal"
                    and previous["published_external_id"] is None
                    and document.get("owner") == "PAISHU"
                    and document.get("source_date") == "null"
                    and document.get("last_verified_at") == "null",
                    "target_governance_drift:" + kid)
            require(previous["flags"] == prior.target_flags(document, path, knowledge_root),
                    "target_flags_drift:" + kid)
            require(Path(previous["current_document_path"]).name.replace("__20260917.md", "__20260928.md")
                    == Path(relative).name, "target_version_lineage_drift:" + kid)
            require(Path(previous["current_document_path"]).parent == Path(relative).parent,
                    "target_asset_drift:" + kid)
            require(previous["current_document_path"] != relative
                    and previous["current_document_sha256"] != actual_sha,
                    "target_path_sha_not_changed:" + kid)
            changed.add(kid)
        else:
            require(updated == previous, "non_target_record_drift:" + kid)
        result.append(updated)
    require(changed == target_ids, "target_change_set_drift")
    return result, sorted(changed, key=lambda value: value.encode("utf-8"))


def verify_summary(old: dict, records: list[dict], manifest: dict) -> None:
    require(old["summary"]["current_knowledge_ids"] == len(records) == 763,
            "summary_count_drift")
    require(Counter(row["disposition"] for row in records)
            == old["summary"]["category_counts"], "category_drift")
    require(Counter(flag for row in records for flag, present in row["flags"].items() if present)
            == old["summary"]["cross_flags"], "flags_drift")
    require(old["summary"]["enabled_vector_documents"] == 80
            and old["summary"]["published_internal"] == 80
            and old["summary"]["active_confidential_local"] == 13,
            "published_count_drift")
    prior.verify_summary(old["summary"], records, manifest)


def markdown(old: dict, new: dict, changed: list[str], json_bytes: bytes,
             generated_at: str) -> bytes:
    before = prior.unique_by_id(old["records"], "r08")
    after = prior.unique_by_id(new["records"], "r09")
    lines = [
        "# PAISHU 全库 763 个当前知识 ID 的处置台账 r09", "",
        f"- 生成时间：{generated_at}；负责人：PAISHU。",
        f"- 历史前态：`{OLD_JSON.name}`；文件 SHA-256 `{OLD_SHA}`；规范摘要 `{OLD_DIGEST}`。",
        f"- 新 JSON：`{OUTPUT_JSON.name}`；文件 SHA-256 `{prior.sha256(json_bytes)}`；规范摘要 `{new['ledger_digest']}`。",
        "- 来源：2026-09-28 当前全局目录及资产四索引；全量重算正式 Markdown 与已登记 SOURCE 指纹。", "",
        "## 有界变化", "",
        "| knowledge_id | r08 当前路径 | r09 当前路径 | r08 SHA-256 | r09 SHA-256 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for kid in changed:
        previous, current = before[kid], after[kid]
        lines.append(f"| {kid} | `{previous['current_document_path']}` | "
                     f"`{current['current_document_path']}` | "
                     f"`{previous['current_document_sha256']}` | "
                     f"`{current['current_document_sha256']}` |")
    lines += [
        "", "以上 8 项仍为 `review/pending_review/internal`；另外 755 项逐字段不变。",
        "763 个 ID、853 个 SOURCE、93 active / 658 review / 12 deprecated、80 项已发布 internal、"
        "13 项 confidential 本地保留、分类和风险计数均未改变。", "",
        "## 使用边界", "",
        "r09 是当前路径和文件指纹的派生导航。路径或字节更新不构成来源真实性、"
        "医学事实、版权、适用性、隐私或对外发布核验；上述 8 项不得因本台账刷新而激活、"
        "向量化或送外部 Provider。r08 保留为历史前态。", "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} last_verified_at={generated_at} authority_scope=project-governance-derived-ledger source_hash={prior.sha256(json_bytes)} freshness_status=current supersedes={OLD_JSON.name} superseded_by=none -->", "",
    ]
    return "\n".join(lines).encode("utf-8")


def refresh(project_root: Path, generated_at: str, apply: bool = False) -> dict:
    root = project_root.resolve()
    require(root.is_dir() and not root.is_symlink(), "project_root_missing")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.utcoffset() is not None,
            "generated_at_timezone_required")
    require(moment.astimezone(ZoneInfo("Asia/Shanghai")).date().isoformat() == "2026-09-28",
            "business_date_mismatch")
    old, input_sha = verify_inputs(root)
    catalog = verify_catalog(root)
    records, changed = reconcile(old, catalog, root / "knowledge-retrieval")
    manifest = json.loads(project_file(root, Path("knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json"))
                          .read_text(encoding="utf-8"))
    verify_summary(old, records, manifest)
    new = deepcopy(old)
    new["records"] = records
    new["generated_at"] = generated_at
    new["source_inputs_sha256"] = input_sha
    new.pop("ledger_digest")
    new["ledger_digest"] = prior.sha256(prior.canonical(new))
    json_bytes = prior.pretty(new)
    md_bytes = markdown(old, new, changed, json_bytes, generated_at)
    output_json, output_md = root / OUTPUT_JSON, root / OUTPUT_MD
    if apply:
        require(not output_json.exists() and not output_json.is_symlink()
                and not output_md.exists() and not output_md.is_symlink(), "output_exists")
    require(output_json.parent == output_md.parent == (root / CATALOG_DIR)
            and output_json.parent.is_dir() and not output_json.parent.is_symlink(),
            "output_parent_drift")
    if apply:
        # The source/index preflight is repeated immediately before the only writes.
        require(verify_inputs(root)[1] == input_sha, "input_changed_before_write")
        require(verify_catalog(root) == catalog, "catalog_changed_before_write")
        require(reconcile(old, catalog, root / "knowledge-retrieval")[0] == records,
                "document_changed_before_write")
        prior.write_new_pair(output_json, json_bytes, output_md, md_bytes)
    return {
        "ok": True, "mode": "apply" if apply else "dry_run", "current_ids": len(records),
        "changed_ids": changed, "unchanged_ids": len(records) - len(changed),
        "source_count": catalog["source_count"], "published_internal": 80,
        "old_json_sha256": OLD_SHA, "catalog_sha256": input_sha[str(CATALOG_DIR / "catalog.json")],
        "new_ledger_digest": new["ledger_digest"],
        "new_json_sha256": prior.sha256(json_bytes), "new_md_sha256": prior.sha256(md_bytes),
        "outputs": [str(OUTPUT_JSON), str(OUTPUT_MD)], "mutation_authority": apply,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--generated-at", required=True,
                        help="Timezone-aware ISO 8601 timestamp on 2026-09-28 in Asia/Shanghai")
    parser.add_argument("--apply", action="store_true", help="Create only the two r09 files")
    args = parser.parse_args(argv)
    try:
        result = refresh(args.project_root, args.generated_at, args.apply)
    except (RefreshError, prior.RefreshError, catalog_builder.CatalogError,
            OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc), "mutation_authority": False},
                         ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
