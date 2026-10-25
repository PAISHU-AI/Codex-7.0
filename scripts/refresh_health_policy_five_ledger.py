#!/usr/bin/env python3
"""Fail-closed r08 -> r09 ledger refresh for five health-policy report revisions.

This is a derived-ledger engine, not a knowledge/source/index writer. A verified
pre-mutation copy of catalog.json and the root marker is required so historical
source rows and the other 758 current records can be compared exactly.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import re
import sys
import tempfile
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_global_catalog as catalog_builder
from scripts import refresh_full_corpus_disposition_ledger as prior


class RefreshError(ValueError):
    """An exact scope, evidence or prestate gate failed."""


ROOT = "knowledge-retrieval"
CATALOG_REL = "10_GOVERNANCE/global-markdown-first-catalog"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
OLD_LEDGER_SHA = "sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609"
BASELINE_CATALOG_SHA = "sha256:99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f"
BASELINE_MARKER_SHA = "sha256:fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413"
PLAN_SHA = "sha256:4a94c10239598e141b46d488b58e57366b6c4a0c5cf32844686808e582996a4f"
PLAN_NAME = "HEALTH_POLICY_FIVE_ID_REVISION_READINESS__20260926.md"
CORRECTION_SHA = "sha256:13d5a6e538775bbda33e51f4e7b8b30d1c52f3846838ef590ad05c3e2ea6a88c"
CORRECTION_NAME = "HEALTH_POLICY_FIVE_ID_PRESTATE_CORRECTION__20260926.md"
SUFFIXES = ("074FD6402746", "775C81CD57D6", "DCB9B5017419", "F396C4ADFBDA", "F493DE88FB31")
TARGETS = {f"KB-71-HEALTH-REPORT-{suffix}": (suffix, old_sha, old_source, source_sha)
           for suffix, old_sha, old_source, source_sha in (
               ("074FD6402746", "c3240e701df4975057362f511c361492898ba882d622620b3bd223938bac2b2a", "SRC-20260917-001-0355", "46420bf6e6a83db76328922744141646e2caacd8fdaaaf3766e9a62ae2be7e6a"),
               ("775C81CD57D6", "b91320b3588521bffec76c5af5638796989c9490bce252722d7461f9489caeb3", "SRC-20260917-001-0249", "dd5cd908f4535956abe01532ad27ae512d8cb22e78e06eacb37028c2c1c2618b"),
               ("DCB9B5017419", "7a381352e7cdfa297e3c08056e77c1adbb4ee996d61b918c103dfd4df9c50e29", "SRC-20260917-001-0397", "5a2e8ff8776451aa8da3c6b3ab4504a6be9bf13c9fae06fc58d170ba42498814"),
               ("F396C4ADFBDA", "c6315536f2f08064cd43cfe3173bf4441da4ca24310a72a2aa5a44dbf736324f", "SRC-20260917-001-0555", "11e9ac18ee68ecb2550add25622ee43f9ac407e167b5ce292c3d75d507c1bbf6"),
               ("F493DE88FB31", "071a126e43bcb0dab7d4c4345e49b89f8c131054a5bed8abf9c999b1b5ba67c2", "SRC-20260917-001-0366", "8d6284f365d270eac02e19e69ae2bfc4e65d9eb8a3e08425d90dd4eca64fb683"),
           )}
ALLOWED_LEDGER_FIELDS = {"current_document_path", "current_document_sha256", "source_ids", "source_ref", "flags"}
ALLOWED_CATALOG_FIELDS = {"document_path", "source_ids", "source_ref", "knowledge_types"}
ALLOWED_INPUT_NAMES = {"KNOWLEDGE_INDEX.md", "SOURCE_INDEX.md", "VERSION_INDEX.md", "TAG_INDEX.md", "catalog.json"}
OLD_NAME = "FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925"
NEW_NAME = re.compile(r"FULL_CORPUS_DISPOSITION_LEDGER__r09__([0-9]{8})")


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise RefreshError(reason)


def read_file(path: Path, root: Path | None = None) -> bytes:
    require(path.is_file() and not path.is_symlink(), "missing_or_symlink:" + str(path))
    if root is not None:
        require(path.resolve().is_relative_to(root.resolve()), "path_outside_root:" + str(path))
    return path.read_bytes()


def source_id(suffix: str, day: str) -> str:
    return f"SRC-{day}-001-{SUFFIXES.index(suffix) + 1:04d}"


def new_document_path(old_path: str, day: str) -> str:
    require(old_path.endswith("__20260917.md"), "unexpected_old_filename")
    return old_path[:-len("__20260917.md")] + f"__{day}.md"


def by_key(rows: list[dict], key: str, label: str) -> dict[str, dict]:
    values = [row[key] for row in rows]
    require(len(values) == len(set(values)), "duplicate_" + label)
    return dict(zip(values, rows))


def verify_marker(baseline: dict, current: dict, baseline_docs: dict[str, dict]) -> None:
    old_excludes = baseline.get("exclude_globs")
    new_excludes = current.get("exclude_globs")
    require(isinstance(old_excludes, list) and isinstance(new_excludes, list), "marker_exclusions_missing")
    expected = [baseline_docs[kid]["document_path"] for kid in TARGETS]
    require(new_excludes == old_excludes + expected, "marker_exact_exclusions_drift")
    remainder = {k: v for k, v in current.items() if k != "exclude_globs"}
    require(remainder == {k: v for k, v in baseline.items() if k != "exclude_globs"}, "marker_other_field_drift")


def reconcile(baseline: dict, current: dict, old: dict, knowledge_root: Path,
              day: str, expected_count: int = 763) -> tuple[list[dict], list[str]]:
    """Reconcile complete catalog and ledger, permitting exactly five lineage changes."""
    prior.verify_old_digest(old)
    base_docs = by_key(baseline["documents"], "knowledge_id", "baseline_document")
    now_docs = by_key(current["documents"], "knowledge_id", "current_document")
    old_rows = by_key(old["records"], "knowledge_id", "old_ledger_record")
    require(len(base_docs) == len(now_docs) == len(old_rows) == expected_count, "current_id_count")
    require(base_docs.keys() == now_docs.keys() == old_rows.keys(), "current_id_set_drift")
    require(set(TARGETS) <= base_docs.keys(), "five_target_missing")
    require(baseline["source_count"] == 853 and current["source_count"] == 858, "source_count_drift")
    require(baseline["document_count"] == current["document_count"] == expected_count, "catalog_document_count")
    require(len(baseline["versions"]) == 782 and len(current["versions"]) == 787, "version_count_drift")
    base_sources = by_key(baseline["sources"], "global_source_key", "baseline_source")
    now_sources = by_key(current["sources"], "global_source_key", "current_source")
    require(len(base_sources) == 853 and len(now_sources) == 858, "source_row_count")
    require(all(now_sources.get(key) == row for key, row in base_sources.items()), "historical_source_row_drift")
    require(len(now_sources.keys() - base_sources.keys()) == 5, "new_source_set_count")
    base_versions = {(v["knowledge_id"], v["version"]): v for v in baseline["versions"]}
    now_versions = {(v["knowledge_id"], v["version"]): v for v in current["versions"]}
    require(len(base_versions) == len(baseline["versions"]) and len(now_versions) == len(current["versions"]), "duplicate_version")
    result: list[dict] = []
    changed: list[str] = []
    for row in old["records"]:
        kid = row["knowledge_id"]
        before, after = base_docs[kid], now_docs[kid]
        if kid not in TARGETS:
            require(before == after, "non_target_catalog_drift:" + kid)
            require(all(now_versions.get(key) == value for key, value in base_versions.items() if key[0] == kid), "non_target_version_drift:" + kid)
            result.append(deepcopy(row))
            continue
        suffix, old_sha, old_sid, source_sha = TARGETS[kid]
        require(row["status"] == "review" and row["freshness_status"] == "pending_review"
                and row["access_tier"] == "internal" and row["published_external_id"] is None
                and row["disposition"] == "review_health_pdf_missing", "target_governance_prestate:" + kid)
        require(before["owner"] == "PAISHU" and before["source_date"] == "null"
                and before["last_verified_at"] == "null", "target_metadata_prestate:" + kid)
        require(row["current_document_path"] == before["document_path"]
                and row["current_document_sha256"] == "sha256:" + old_sha, "target_old_document_drift:" + kid)
        old_file = read_file(knowledge_root / before["document_path"], knowledge_root)
        require(prior.sha256(old_file) == "sha256:" + old_sha, "target_old_bytes_drift:" + kid)
        require(before["source_ids"] == [old_sid] and row["source_ids"] == [old_sid], "old_source_id_drift:" + kid)
        original = base_sources.get(ASSET + "#" + old_sid)
        require(original is not None and original["sha256"] == "sha256:" + source_sha,
                "old_source_index_drift:" + kid)
        require(prior.sha256(read_file(knowledge_root / ASSET / original["relative_path"], knowledge_root))
                == "sha256:" + source_sha, "old_source_bytes_drift:" + kid)
        new_sid = source_id(suffix, day)
        new_key = ASSET + "#" + new_sid
        new_source = now_sources.get(new_key)
        expected_ref = f"00_知识源文件_SOURCE/SRC-{day}-001/URL_REFERENCE__{suffix}.md"
        require(new_key not in base_sources and new_source is not None, "new_source_missing:" + kid)
        require(new_source["relative_path"] == expected_ref and new_source["asset_path"] == ASSET
                and new_source["source_id"] == new_sid and new_source["access_tier"] == "internal"
                and new_source["source_date"] == "null", "new_source_identity_drift:" + kid)
        require(re.fullmatch(r"sha256:[0-9a-f]{64}", new_source["sha256"]) is not None, "new_source_hash_invalid:" + kid)
        require(prior.sha256(read_file(knowledge_root / ASSET / expected_ref, knowledge_root)) == new_source["sha256"],
                "new_source_bytes_drift:" + kid)
        expected_path = new_document_path(before["document_path"], day)
        require(after["document_path"] == expected_path and after["asset_path"] == ASSET,
                "new_document_path_drift:" + kid)
        require(after["source_ids"] == [old_sid, new_sid]
                and after["source_ref"] in {before["source_ref"], expected_ref}, "new_source_binding_drift:" + kid)
        require({key: value for key, value in after.items() if key not in ALLOWED_CATALOG_FIELDS}
                == {key: value for key, value in before.items() if key not in ALLOWED_CATALOG_FIELDS},
                "target_catalog_governance_drift:" + kid)
        require(after["knowledge_types"] in (["fact"], ["judgment"], ["fact", "judgment"]),
                "knowledge_type_drift:" + kid)
        new_bytes = read_file(knowledge_root / expected_path, knowledge_root)
        new_flags = prior.target_flags(after, knowledge_root / expected_path, knowledge_root)
        require(set(new_flags) == set(row["flags"]), "target_risk_flag_schema_drift:" + kid)
        require(row["current_registered_pdf"] is False, "target_pdf_classification_drift:" + kid)
        old_version = base_versions[(kid, "1.0")]
        now_old = now_versions.get((kid, "1.0"))
        now_new = now_versions.get((kid, "1.1"))
        old_file_ref = before["document_path"].removeprefix(ASSET + "/")
        new_file_ref = expected_path.removeprefix(ASSET + "/")
        expected_old = dict(old_version, is_current="false", superseded_by=new_file_ref)
        require(now_old == expected_old, "old_version_chain_drift:" + kid)
        iso_day = f"{day[:4]}-{day[4:6]}-{day[6:8]}"
        require(now_new is not None and now_new["asset_path"] == ASSET
                and now_new["file"] == new_file_ref
                and now_new["is_current"] == "true" and now_new["supersedes"] == old_file_ref
                and now_new["superseded_by"] == "null" and now_new["generated_at"] == iso_day
                and now_new["updated_at"] == iso_day, "new_version_chain_drift:" + kid)
        updated = deepcopy(row)
        updated.update(current_document_path=expected_path,
                       current_document_sha256=prior.sha256(new_bytes),
                       source_ids=after["source_ids"], source_ref=after["source_ref"],
                       flags=new_flags)
        require({key for key in updated if updated[key] != row[key]} <= ALLOWED_LEDGER_FIELDS,
                "ledger_field_drift:" + kid)
        require(updated != row, "unchanged_target:" + kid)
        result.append(updated)
        changed.append(kid)
    require(set(now_sources) - set(base_sources) == {ASSET + "#" + source_id(TARGETS[k][0], day) for k in TARGETS},
            "extra_source_identity")
    require(set(now_versions) - set(base_versions) == {(kid, "1.1") for kid in TARGETS}, "extra_version_identity")
    require(len(changed) == 5 and all(result[i] == old["records"][i] for i in range(len(result))
                                      if result[i]["knowledge_id"] not in TARGETS), "non_target_ledger_drift")
    return result, sorted(changed, key=lambda value: value.encode("utf-8"))


def refreshed_summary(old_summary: dict, records: list[dict], manifest: dict) -> dict:
    counts = Counter(row["disposition"] for row in records)
    require(dict(counts) == old_summary["category_counts"], "disposition_count_drift")
    published = {row["knowledge_id"]: row["external_id"] for row in manifest["documents"]}
    require(len(published) == manifest["document_count"] == 80, "publish_manifest_count_drift")
    require(all(row["published_external_id"] == published.get(row["knowledge_id"])
                for row in records), "published_identity_drift")
    require(old_summary["published_internal"] == 80 and old_summary["active_confidential_local"] == 13,
            "published_summary_drift")
    flags = Counter(flag for row in records for flag, present in row["flags"].items() if present)
    summary = deepcopy(old_summary)
    summary["cross_flags"] = {flag: flags[flag] for flag in old_summary["cross_flags"]}
    summary["flags_by_category"] = {
        category: {flag: sum(bool(row["flags"][flag]) for row in records
                             if row["disposition"] == category)
                   for flag in old_summary["flags_by_category"][category]}
        for category in old_summary["flags_by_category"]}
    require(summary["current_knowledge_ids"] == len(records) == 763, "summary_id_count")
    return summary


def render_markdown(old: dict, new: dict, json_bytes: bytes, day: str, generated_at: str) -> bytes:
    old_rows = by_key(old["records"], "knowledge_id", "old_record")
    new_rows = by_key(new["records"], "knowledge_id", "new_record")
    lines = ["# PAISHU 全库 763 个当前知识 ID 的处置台账 r09", "",
             f"- 生成时间：{generated_at}；负责人：PAISHU。",
             f"- 前版：`{OLD_NAME}.json`；旧 ledger digest `{old['ledger_digest']}`；r08 保留不覆盖。",
             f"- 新 JSON SHA-256：`{prior.sha256(json_bytes)}`；规范摘要 `{new['ledger_digest']}`。",
             "- 仅五份 `review/pending_review/internal` 健康政策报告的当前版本与新增有界 URL 来源血缘变化；其余 758 个当前 ID 逐字段不变。", "",
             "## 五份定点血缘", "",
             "| knowledge_id | 旧 MD SHA-256 | 新 MD SHA-256 | 新 SOURCE ID |",
             "| --- | --- | --- | --- |"]
    for kid in sorted(TARGETS, key=lambda value: value.encode("utf-8")):
        before, after = old_rows[kid], new_rows[kid]
        lines.append(f"| {kid} | {before['current_document_sha256']} | {after['current_document_sha256']} | "
                     f"{source_id(TARGETS[kid][0], day.replace('-', ''))} |")
    changed_flags = [kid for kid in TARGETS if old_rows[kid]["flags"] != new_rows[kid]["flags"]]
    lines += ["", "763 个唯一 ID、93 active / 658 review / 12 deprecated、80 个已发布 internal、13 个本地 confidential 均不变。"
              "新增五个 SOURCE 登记，旧 853 个来源行不变；五旧版继续作为历史版本保留。",
              f"风险旗仅由五个新版真字节重算；变化 ID：{', '.join(changed_flags) if changed_flags else '无'}；"
              f"third_party_insert={new['summary']['cross_flags']['third_party_insert']}，"
              f"source_access_mismatch={new['summary']['cross_flags']['source_access_mismatch']}。", "",
              "## 边界", "",
              "本台账只是路径和来源血缘的派生导航，不代表 PAISHU 已核准整篇报告当前适用性、来源再用权利、激活或向量发布。",
              "",
              f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} last_verified_at={generated_at} authority_scope=project-governance-derived-ledger source_hash={prior.sha256(json_bytes)} freshness_status=current supersedes={OLD_NAME}.json superseded_by=none -->", ""]
    return "\n".join(lines).encode("utf-8")


def refresh(project_root: Path, baseline_catalog: Path, baseline_marker: Path,
            output_json: Path, output_md: Path, generated_at: str,
            apply: bool = False, verify_existing: bool = False,
            approved_plan_sha: str | None = None) -> dict:
    require(not (apply and verify_existing), "apply_verify_conflict")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.utcoffset() is not None, "timezone_required")
    business_day = moment.astimezone(ZoneInfo("Asia/Shanghai")).date().isoformat()
    day = business_day.replace("-", "")
    root = project_root.resolve()
    knowledge_root = root / ROOT
    gov = knowledge_root / CATALOG_REL
    require(output_json.parent.resolve() == gov.resolve() and output_md.parent.resolve() == gov.resolve(),
            "output_parent_scope")
    match = NEW_NAME.fullmatch(output_json.stem)
    require(match is not None and match.group(1) == day and output_md.stem == output_json.stem
            and output_json.suffix == ".json" and output_md.suffix == ".md", "r09_business_date_or_pair")
    old_json_path = gov / f"{OLD_NAME}.json"
    old_md_path = gov / f"{OLD_NAME}.md"
    require(prior.sha256(read_file(old_json_path, root)) == OLD_LEDGER_SHA, "r08_file_drift")
    old = json.loads(old_json_path.read_text(encoding="utf-8"))
    prior.verify_old_digest(old)
    require(old["ledger_digest"] in old_md_path.read_text(encoding="utf-8"), "r08_md_digest_drift")
    require(prior.sha256(read_file(gov / PLAN_NAME, root)) == PLAN_SHA, "plan_sha_drift")
    require(prior.sha256(read_file(gov / CORRECTION_NAME, root)) == CORRECTION_SHA,
            "plan_correction_sha_drift")
    require(prior.sha256(read_file(baseline_catalog)) == BASELINE_CATALOG_SHA, "baseline_catalog_sha_drift")
    require(prior.sha256(read_file(baseline_marker)) == BASELINE_MARKER_SHA, "baseline_marker_sha_drift")
    baseline = json.loads(baseline_catalog.read_text(encoding="utf-8"))
    marker_before = json.loads(baseline_marker.read_text(encoding="utf-8"))
    marker_now = json.loads(read_file(knowledge_root / ".paishu-knowledge-root.json", root))
    base_docs = by_key(baseline["documents"], "knowledge_id", "baseline_document")
    verify_marker(marker_before, marker_now, base_docs)
    current = catalog_builder.build_records(knowledge_root, business_day)
    with tempfile.TemporaryDirectory(prefix="paishu-health-policy-ledger-") as folder:
        staged = Path(folder)
        catalog_builder.write_catalog(staged, current)
        for name in prior.CATALOG_FILES:
            require((staged / name).read_bytes() == read_file(gov / name, root), "catalog_rebuild_drift:" + name)
    records, changed = reconcile(baseline, current, old, knowledge_root, day)
    source_inputs = {}
    for relative, old_sha in old["source_inputs_sha256"].items():
        actual = prior.sha256(read_file(root / relative, root))
        if Path(relative).name not in ALLOWED_INPUT_NAMES:
            require(actual == old_sha, "unchanged_global_input_drift:" + relative)
        source_inputs[relative] = actual
    require(source_inputs[f"{ROOT}/{CATALOG_REL}/catalog.json"] != old["source_inputs_sha256"][f"{ROOT}/{CATALOG_REL}/catalog.json"], "catalog_not_refreshed")
    manifest = json.loads(read_file(knowledge_root / "10_GOVERNANCE/vector-publish-current-manifest.json", root))
    require(manifest["document_count"] == 80, "publish_manifest_count_drift")
    summary = refreshed_summary(old["summary"], records, manifest)
    require(Counter(row["status"] for row in current["documents"]) == Counter(active=93, review=658, deprecated=12),
            "status_counts_drift")
    new = deepcopy(old)
    new.update(records=records, generated_at=generated_at, source_inputs_sha256=source_inputs,
               summary=summary)
    new.pop("ledger_digest")
    new["ledger_digest"] = prior.sha256(prior.canonical(new))
    json_bytes = prior.pretty(new)
    md_bytes = render_markdown(old, new, json_bytes, day, generated_at)
    if verify_existing:
        require(read_file(output_json, root) == json_bytes and read_file(output_md, root) == md_bytes,
                "existing_pair_drift")
    elif apply:
        # This value only binds the caller to a frozen plan. The caller must
        # independently establish PAISHU A1 authorization and platform write
        # permission; knowledge/source/index writes are outside this engine.
        require(approved_plan_sha == CORRECTION_SHA, "exact_corrected_plan_authorization_required")
        require(not output_json.exists() and not output_md.exists(), "output_exists")
        prior.write_new_pair(output_json, json_bytes, output_md, md_bytes)
    return {"ok": True, "mode": "apply" if apply else "verify_existing" if verify_existing else "dry_run",
            "changed_ids": changed, "unchanged_ids": 758, "current_ids": 763,
            "source_count": 858, "ledger_digest": new["ledger_digest"],
            "json_sha256": prior.sha256(json_bytes), "md_sha256": prior.sha256(md_bytes),
            "mutation_authority": apply}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--baseline-catalog", type=Path, required=True)
    parser.add_argument("--baseline-marker", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    parser.add_argument("--generated-at", required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--verify-existing", action="store_true")
    parser.add_argument("--approved-plan-sha")
    args = parser.parse_args()
    try:
        result = refresh(args.project_root, args.baseline_catalog, args.baseline_marker,
                         args.output_json, args.output_md, args.generated_at,
                         args.apply, args.verify_existing, args.approved_plan_sha)
    except (RefreshError, prior.RefreshError, catalog_builder.CatalogError, OSError,
            ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc), "mutation_authority": False}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
