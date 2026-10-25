#!/usr/bin/env python3
"""Prepare 25 source-bounded review revisions across 12 same-text groups."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import prepare_health_r24_short12_revision as prior_cards
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

BASE = "10_GOVERNANCE/global-markdown-first-catalog/"
LEDGER = BASE + "FULL_CORPUS_DISPOSITION_LEDGER__r16__20260928.json"
LEDGER_SHA = "sha256:a2abe1921ffeac6bf087b9a1c248cd71953b634adaca64e5d840da7797e8dfdf"
EVIDENCE = BASE + "HEALTH_559_EVIDENCE_COVERAGE__r23__20260927.json"
EVIDENCE_SHA = "sha256:91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed"
SELECTION = BASE + "HEALTH_R25_DUPLICATE_TRANSCRIPTION_SELECTION__20260928.json"
SELECTION_SHA = "sha256:c3e70f2be6ea37024d13c01fbe476076b76ccda2daecdb52e33d74e77658217d"
MANIFEST = BASE + "HEALTH_R25_DUPLICATE25_REVISION_PRESTATE__20260928.json"
DATE = "2026-09-28"

# type, source-bounded material description, local locator, unresolved boundary
GROUP_CARDS = {
    "G01": (
        "historical",
        "长江证券署名的历史转写讨论 CRO 行业及 2015 年监管环境；它记录的是当时的研报观点，不证明 2026 年市场规模或公司前景。",
        "登记转写第 15–16、118 行；报告确切发布日期与旧 PDF 同版未核。",
        "相关一方材料只能旁证旧报告被引用，不能确认本地同版；数值、图表和外发权待核。"),
    "G02": (
        "historical",
        "中信证券署名的旧保健食品行业转写包含 2011–2015 年增长预测；这些是当时预期，不是已实现数据或当前市场判断。",
        "登记转写第 15–16、102、254 行；页内有 2011-08-18 线索，封面日期 OCR 未核。",
        "第一方同版未得；预测数值、作者与转载权待核。"),
    "G03": (
        "historical",
        "安信证券的历史转写对西王食品当时三季报作点评；其业务判断和预测只属于 2017 年研报语境。",
        "登记转写第 15–16、93–94、142 行；报告页显示 2017-10-20。",
        "公司原公告与券商同版未完成对应；具体经营数字、评级、预测及再用权待核。"),
    "G04": (
        "historical",
        "中泰证券的 2017 年历史转写讨论合生元奶粉与保健品业务，并提出后续销售增长预期；预期不等于现时结果。",
        "登记转写第 15–16、140、155 行；报告页显示 2017-07-18。",
        "同期公司公告只供背景对照，不证明券商预测；评级和外发权待核。"),
    "G05": (
        "historical",
        "东方证券的 2017 年转写稿评论金达威 2016 年业绩快报；这是券商当时的解读，不把业绩评价或投资评级作为当前事实。",
        "登记转写第 15–16、139–140、174 行；报告页显示 2017-02-26。",
        "公司快报属于当时初步数据，券商同版与再用权待核；不沿用目标价。"),
    "G06": (
        "historical",
        "中信证券的旧保健食品报告转写讨论当时行业成长，并包含面向未来的增速预测；该预测不作 2026 年现况。",
        "登记转写第 15–16、89、102 行；页首可读 2011-08-18。",
        "第一方同版未得；与另一组近题内容并非同一转写，不跨组合并。预测和权利待核。"),
    "G07": (
        "no_retain_content",
        "现存转写只能证明存在一份题为医药保健品行业分析报告的旧资料；机构、日期和预测口径均未核，不能形成可使用的市场事实。",
        "登记转写第 89–90、171、234–235 行；后一组为历史预测而非实绩。",
        "第一方同版、发行机构、报告日期及版权均待核，不引用预测数字。"),
    "G08": (
        "historical",
        "IBM 商业价值研究院 2017 年的医疗保健数字化重塑材料讨论从被动应对转向预防、管理和治疗的方向；这属于当年战略观点，不是当前临床实践结论。",
        "登记转写第 95、255–270 行；报告页有 2017 年 10 月线索。",
        "IBM 官网存在同题 20 页 PDF，本地为 21 页转写，原 PDF 不在；字节同版、图表与再用权待核。"),
    "G09": (
        "historical",
        "本地转写讨论西王食品非公开发行及当时对财务费用的预期；这里只记录报告主题，不将预测作为公司现况。",
        "登记转写第 100–109、155、391、409、435 行；页内有 2017-06-30 线索。",
        "转写多处指国泰君安研究所，原登记却标阿里健康，机构归属冲突待核；原报告同版、盈利预测和权利均 hold。"),
    "G10": (
        "historical",
        "东方证券的 2017 年转写稿评论金达威 2016 年年报及保健品业务；业绩评价和增长预期均归属于当时券商观点。",
        "登记转写第 101、138、176 行；报告页显示 2017-04-07。",
        "公司年报只能供背景对照，不能验证券商同版或预测；目标价、评级和再用权待核。"),
    "G11": (
        "historical",
        "本地转写涉及 2021 年中国式养老健康个护洞察；首面同时出现 AgeClub 与京东相关机构线索，不能仅用一个文件名指定独家发布者。",
        "登记转写第 91–93、118 行；2021 年是材料年份线索，非已核本地原件发布日期。",
        "三条 SOURCE 的 publisher 字段不一致；多方合作可获公开旁证，但本地同版、单一归属和转载权均 hold。"),
    "G12": (
        "historical",
        "旧转写首面以 2021 年中国养老市场为回顾范围，并列慧享福与策颐咨询；2021 是覆盖年度，不等于确切发布日期。",
        "登记转写第 89–93 行；原 PDF 当前缺失。",
        "第一方同版、发行日期、统计口径和外发权待核，不引用未复核市场数字。"),
}
DUPLICATE_BOUNDARY = (
    "组内登记转写正文相同，但历史原 PDF 的登记 SHA 不同且原件缺失；"
    "不将这些 ID 当作独立佐证，也不判定原 PDF 同版或删除任一来源。"
)


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def normalized_core(text: str) -> str:
    require("## 完整转换文本" in text, "transcription_section_missing")
    core = text.split("## 完整转换文本", 1)[1].split(
        "\n## Evidence and source mapping", 1)[0]
    return re.sub(r"\s+", "", core)


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_changed")
    for rel, expected in ((LEDGER, LEDGER_SHA), (EVIDENCE, EVIDENCE_SHA),
                          (SELECTION, SELECTION_SHA)):
        require(ledger.sha256(batch.regular(root / rel)) == expected,
                "frozen_input_drift:" + rel)
    old = json.loads(batch.regular(root / LEDGER))
    ledger.verify_old_digest(old)
    prior = {row["knowledge_id"]: row for row in old["records"]}
    health = json.loads(batch.regular(root / EVIDENCE))
    previous = {row["knowledge_id"]: row for row in health["records"]}
    excluded = set(health["next_selection_baseline"]["exclude_bounded_audit_ids"])
    excluded.update(json.loads(batch.regular(
        root / (BASE + "HEALTH_R24_SHORT12_SELECTION__20260928.json")))["knowledge_ids"])
    excluded.update(item["knowledge_id"] for item in json.loads(batch.regular(
        root / (BASE + "HEALTH8_PDF_VERSION_SELECTION__20260928.json")))["items"])
    groups = json.loads(batch.regular(root / SELECTION))["groups"]
    require(len(groups) == len(GROUP_CARDS) == 12
            and {g["group_id"] for g in groups} == set(GROUP_CARDS),
            "group_set_drift")
    current = {row["knowledge_id"]: row for row in json.loads(
        batch.regular(root / batch.GLOBAL / "catalog.json"))["documents"]}
    require(len(current) == len(prior) == 763, "catalog_scope_drift")
    output: dict[str, bytes] = {}
    items = []
    source_paths: set[str] = set()
    assets: set[str] = set()
    seen: set[str] = set()
    for group in groups:
        group_hashes: set[str] = set()
        historical_original_hashes: set[str] = set()
        gid = group["group_id"]
        for kid in group["knowledge_ids"]:
            require(kid not in seen and kid not in excluded,
                    "duplicate_or_excluded_id:" + kid)
            seen.add(kid)
            doc, record, previous_row = current[kid], prior[kid], previous[kid]
            asset, old_full = doc["asset_path"], doc["document_path"]
            old_bytes = batch.regular(root / old_full)
            require(record["current_document_path"] == old_full
                    and record["current_document_sha256"] == ledger.sha256(old_bytes)
                    and record["status"] == doc["status"] == "review"
                    and record["access_tier"] == doc["access_tier"] == "internal"
                    and record["freshness_status"] == "pending_review"
                    and record["published_external_id"] is None
                    and previous_row["checks"]["representative_claim_checked"] is None,
                    "selected_current_drift:" + kid)
            old_rel = Path(old_full).relative_to(asset).as_posix()
            meta = validator.parse_frontmatter(root / old_full)
            require(validator.split_values(meta["source_ids"]) == doc["source_ids"]
                    and meta["source_ref"] == doc["source_ref"]
                    and len(doc["source_ids"]) == 1,
                    "source_lineage_drift:" + kid)
            sid = doc["source_ids"][0]
            rows = batch.table_rows(root / asset / validator.GOVERNANCE_DIR /
                                    "SOURCE_INDEX.md", "SOURCE_INDEX.md")
            sr = batch.one(rows, source_id=sid)
            source_full = asset + "/" + sr["relative_path"]
            source_bytes = batch.regular(root / source_full)
            require(sr["access_tier"] == "internal"
                    and sr["sha256"] == ledger.sha256(source_bytes)
                    and kid in validator.split_values(sr["linked_knowledge_ids"])
                    and previous_row["source_links"][0]["id"] == sid
                    and previous_row["source_links"][0]["sha256"] ==
                    ledger.sha256(source_bytes).removeprefix("sha256:"),
                    "registered_source_drift:" + kid)
            source_paths.add(source_full)
            source_text = source_bytes.decode("utf-8")
            group_hashes.add(hashlib.sha256(
                normalized_core(source_text).encode("utf-8")).hexdigest())
            match = re.search(r"^source_sha256:\s*([0-9a-f]{64})$",
                              source_text, flags=re.MULTILINE)
            require(match is not None, "historical_original_hash_missing:" + kid)
            historical_original_hashes.add(match.group(1))
            old_name = Path(old_rel).name
            require(old_name.endswith("__20260917.md"),
                    "old_filename_drift:" + kid)
            new_rel = validator.KNOWLEDGE_DIR + "/" + old_name.replace(
                "__20260917.md", "__20260928.md")
            new_full = asset + "/" + new_rel
            require(not (root / new_full).exists(),
                    "new_filename_occupied:" + kid)
            kind, claim, locator, gaps = GROUP_CARDS[gid]
            card = (kind, claim, locator, gaps + DUPLICATE_BOUNDARY)
            output[new_full] = prior_cards.transform(
                old_bytes.decode("utf-8"), meta, old_rel, sid, sr["sha256"], card)
            items.append({"knowledge_id": kid, "asset_path": asset,
                          "old_file": old_rel, "new_file": new_rel})
            assets.add(asset)
        require(len(group_hashes) == 1 and
                len(historical_original_hashes) == len(group["knowledge_ids"]),
                "transcription_or_original_hash_relation_drift:" + gid)
    require(len(seen) == 25, "selected_25_scope_drift")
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
              "groups": len(groups), "selected": len(items),
              "historical_cards": len(items) - 2, "hold_cards": 2,
              "unique_sources": len(source_paths),
              "manifest_sha256": ledger.sha256(payload)}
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
