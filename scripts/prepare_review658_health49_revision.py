#!/usr/bin/env python3
"""Prepare a bounded health49 review batch from individually adjudicated claims.

Default mode is read only. --apply creates new review cards, a complete
49-ID receipt, and an exact-prestate manifest; it never switches current files.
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
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator
from scripts.prepare_review658_limited50_revision import card
from scripts.prepare_review658_limited66_revision import CONTACT

GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog/"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
INPUTS = {
    GLOBAL + "FULL_LIBRARY_CLOSURE_CONTROL__20260929.md": "d3633a2abbb7ddaba7701baf8d7a6e1b3ae557e667d73ba3b6e95578f35d68b0",
    GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r25__20260929.json": "5ddb508ed12fe31d9ce75b73b67fa6ae549386f29b0a90dbfdc80cd0cd3852a4",
    GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r10__20260929.json": "473219777b4e790b35b232305c227bd954c02b196690e10a4090ff1cbd38cb12",
    GLOBAL + "REVIEW658_CORE_FORMAT_AUDIT__r09__20260929.json": "b3ce64518d0945393900f1acffb9a2a4506601985dd22f803d1c7d5bbbca105b",
}
CONTROL, LEDGER, QUEUE, FORMAT = INPUTS
DATE = "2026-09-29"
MANIFEST = GLOBAL + "REVIEW658_HEALTH49_REVISION_PRESTATE__20260929.json"
RECEIPT_JSON = GLOBAL + "review658-semantic-triage/HEALTH49_REVIEW_RECEIPT__20260929.json"
RECEIPT_MD = GLOBAL + "review658-semantic-triage/HEALTH49_REVIEW_RECEIPT__20260929.md"

# suffix -> (SOURCE first line, last line, limited paraphrase, historical scope,
#             specific unresolved boundary). These are filled only after a source
# identity, byte, locator, sensitivity, and duplicate review.
GOOD: dict[str, tuple[int, int, str, str, str]] = {
    "15B69147515F": (92, 105, "光大证券2019年研究把累计定投回报列为个人养老产品评价维度", "2019年分析师方法观点", "模型后验、个人适当性、旧报告同版与再用权待核"),
    "1A6469B740E8": (90, 105, "上海证券2019年报告讨论基金作为个人养老金配置工具；其收益区间属于当时预测", "2019年养老金配置分析观点", "预测并非实绩或收益承诺，适当性、旧报告同版与再用权待核"),
    "2594EFD924EC": (97, 103, "长江证券旧研报回顾2010年医药板块表现并引用当年医药销售收入增长口径", "2010年医药行业历史回顾", "统计口径、OCR数字、出刊日、与近题版本关系及再用权待核"),
    "72C3BBF52F42": (91, 98, "2017年华润三九点评报告转述公司拟收购山东圣海股权的公告", "2017年拟议交易的券商转述", "公司原公告、实际交割、后续业绩、同版原件及再用权待核"),
    "AC18A9F13071": (101, 105, "中金公司2012年研究认为肉类蛋白需求和养殖集约化可能推动动物保健品需求", "2012年行业分析师判断", "数量预测、疫病政策、现时产业状态、同版原件和再用权待核"),
    "AD7528712E62": (111, 114, "齐鲁或中泰证券历史转写把消费升级、备案制度、多品牌和渠道列为膳食补充剂竞争因素", "约2015年的行业分析观点", "机构归属、OCR、制度时效、量化预测和再用权待核"),
    "AFFCC0D92E7A": (118, 124, "中信证券2017年报告记载Swisse与PGT资产转让及终止协议这一拟议事件", "2017年券商对协议事件的记载", "协议原件、金额、权利范围、后续状态及同版待核"),
    "BA639EFE4ABA": (113, 123, "IBM历史材料把医疗保健合作伙伴整合列为其数字化服务定位", "IBM材料中的历史服务定位", "出版版次、日期、具体临床效果及再用权待核"),
    "BF94D9D460A4": (94, 99, "广发证券2016年报告以美国监管变迁分析保健品行业增长", "2016年跨市场行业分析观点", "美国制度细节、中国现行法规、原页及再用权待核"),
    "E4D49B9CB81C": (147, 159, "海通证券2017年报告把金达威从原料业务向终端消费延伸列为当时布局判断", "2017年公司业务布局判断", "并购权益、后续公司状态、研报同版和再用权待核"),
    "FB091B0891A3": (139, 145, "东方证券2017年报告记述金达威拟参股Labrada运动营养业务的当时方案", "2017年拟议参股事项的券商转述", "公司公告、交易实际完成、当前权益、同版原件和再用权待核"),
}

# suffix -> specific reason for leaving the current review document unchanged.
HOLD: dict[str, str] = {
    "09B9C3E46366": "医保目录数字所在行混入联系人及执业编号，转写未能安全分离命题",
    "0F639F7487B8": "仅得旧研报书目定位，未形成独特可保留命题",
    "17176CC5AAD6": "仅得世联经验分享题名，未形成独特可保留命题",
    "37571EE95355": "源后页存在第三方插页，欧睿底表及预测同版未核，保持停读",
    "3A7768B6C1DE": "仅得西王食品中报点评书目，避免重复短卡",
    "3F8462331A06": "仅封面题名且后页有第三方插页，保持停读",
    "410F13B7A1E0": "封面副题和年份OCR破损且后页有第三方插页，不能确认同版",
    "476E33C299B4": "政策转述未与官方现行范围独立核对，且转写含第三方插页",
    "4A9262955669": "私人合作规划有版权及访问风险，OCR破碎",
    "520A68BD3E94": "近题版本关系未证且后页有第三方插页",
    "53809FA2D9D3": "仅得券商书目及署名，未形成独特可保留命题",
    "559B88C99767": "食品原料获批原文未核，且后页有第三方插页",
    "5C5A35E6B798": "同题资料页数版本冲突且第三方转发不能证同版",
    "5CF98CD90673": "同题资料页数版本冲突，不能把近题当同版",
    "7781B5F32CC8": "与另一ID近题，版本及独立性未证",
    "7D4F0992DEE2": "仅得安琪酵母年报点评书目，避免重复短卡",
    "83B64696352D": "封面OCR年份混排且责任机构不清",
    "98DE39C13885": "仅得西王食品中报点评书目，避免重复短卡",
    "9984A74B6656": "企业通讯录截取含组织和人员隐私，保持停读",
    "9EBEB2E0879C": "领导保健方案来源未认证且涉及医疗与身份敏感信息",
    "A109028A4D1A": "封面OCR残缺、第三方插页与家族版次未清",
    "A3ABF96F56D8": "仅有历史投资策略书目题名，缺少独特可保留命题",
    "AC7AE868892D": "OCR封面乱码且企划案责任机构及日期不明",
    "B12F37979EB9": "匿名商业计划书目录不完整，无法归属安全命题",
    "BA4D588E88A8": "所报行位含联系信息且与原料国产化命题不匹配，保持待核",
    "C0D68CC0F70E": "同源排重已有裁定，正文乱码，不独立提炼",
    "C9B2498AFB14": "封面失真且第三方资料社群插页，保持停读",
    "D006C5A1C4F2": "匿名养老项目策划纲要仅有目录，主体与版权未核",
    "D55C5B4163BB": "第三方社群插页虽可隔离定位，当前仍按插页风险保持停读",
    "DAB948D48A35": "当前版已有第三方插页风险标记，暂不换版",
    "DD396731A7FD": "只有未经核的历史渠道数值估计，底表与统计口径缺失",
    "DE81DA0D036A": "封面署名OCR失真且第三方社群插页，营销推断不宜归作者",
    "E2BDA68C79B2": "当前版已有第三方插页风险标记，暂不换版",
    "F055F1976B4B": "仅为通用行业研究维度，缺少独特可保留信号",
    "F0D651D43060": "匿名商业计划书含未经证实盈利预测及医疗食品功效宣称",
    "F31094760700": "登记publisher与证券调研报告封面冲突且同源副本已裁",
    "F3A3309929D7": "只有未经核的历史电商销售数字，平台底表与口径缺失",
    "F815B8208B0D": "第三方社群插页且另有已审同底层版本，不继承其权利结论",
}


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def safe(value: str) -> str:
    require(isinstance(value, str) and value.strip() and "\n" not in value and
            "|" not in value and not CONTACT.search(value), "unsafe_receipt_text")
    return value.strip()


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_changed")
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "knowledge_root_missing")
    for rel, expected in INPUTS.items():
        require(batch.sha(batch.regular(root / rel)) == expected,
                "frozen_input_drift:" + rel)
    current = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / (GLOBAL + "catalog.json")))["documents"]}
    previous = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / LEDGER))["records"]}
    queue = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / QUEUE))["records"]}
    fmt = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / FORMAT))["records"]}
    targets = {kid for kid, row in queue.items()
               if row["partition"] == "health559" and
               row["status"] == "review" and
               row["access_tier"] == "internal" and
               row["limited_claim_current_revision"] is False and
               row["local_next_action"] ==
               "reuse_prior_bibliography_then_review_claim_rights_currentness" and
               fmt[kid]["format_signal"] == "direct_source_yaml_prefix"}
    require(len(targets) == 49, "target_population_drift")
    suffix = lambda kid: kid.removeprefix("KB-71-HEALTH-REPORT-")
    require(all(kid.startswith("KB-71-HEALTH-REPORT-") for kid in targets),
            "target_family_drift")
    require({suffix(kid) for kid in targets} == GOOD.keys() | HOLD.keys() and
            not GOOD.keys() & HOLD.keys(), "decision_coverage_drift")
    source_rows = batch.table_rows(root / ASSET / validator.GOVERNANCE_DIR /
                                   "SOURCE_INDEX.md", "SOURCE_INDEX.md")
    outputs: dict[str, bytes] = {}
    receipt_rows: list[dict] = []
    items: list[dict[str, str]] = []
    source_paths: set[str] = set()
    selected_source_paths: set[str] = set()
    for kid in sorted(targets):
        row, old_record, doc = queue[kid], previous[kid], current[kid]
        old_full = row["current_md"]["path"].removeprefix("knowledge-retrieval/")
        require(old_full == old_record["current_document_path"] ==
                doc["document_path"] and old_full.startswith(ASSET + "/") and
                row["current_md"]["sha256"] == old_record["current_document_sha256"],
                "current_path_or_sha_drift:" + kid)
        old_bytes = batch.regular(root / old_full)
        require(ledger.sha256(old_bytes) == row["current_md"]["sha256"] and
                row["current_md"]["byte_match"] is True,
                "drifted_old_md:" + kid)
        sources = []
        for declared in row["registered_sources"]:
            sr = batch.one(source_rows, source_id=declared["source_id"])
            source_full = ASSET + "/" + sr["relative_path"]
            source_bytes = batch.regular(root / source_full)
            require("knowledge-retrieval/" + source_full == declared["path"] and
                    sr["sha256"].removeprefix("sha256:") ==
                    declared["sha256"].removeprefix("sha256:") ==
                    batch.sha(source_bytes) and sr["access_tier"] == "internal" and
                    kid in validator.split_values(sr["linked_knowledge_ids"]),
                    "source_sha_or_index_drift:" + kid)
            sources.append((sr["source_id"], source_full, source_bytes))
            source_paths.add(source_full)
        require(len(sources) == len(doc["source_ids"]) == 1,
                "source_count_drift:" + kid)
        sid, source_full, source_bytes = sources[0]
        decision = GOOD.get(suffix(kid))
        receipt = {"knowledge_id": kid, "old_current_md": old_full,
                   "old_md_sha256": ledger.sha256(old_bytes),
                   "source_id": sid, "source_path": source_full,
                   "source_sha256": ledger.sha256(source_bytes),
                   "status": "review", "access_tier": "internal",
                   "last_verified_at": None,
                   "whole_document_currentness_accepted": False,
                   "rights_privacy_clearance": False,
                   "historical_original_pdf_same_version": False}
        if decision is None:
            receipt.update({"decision": "hold", "reason": safe(HOLD[suffix(kid)]),
                            "new_current_md": None})
        else:
            selected_source_paths.add(source_full)
            require(not row["current_third_party_insert_flagged"] and
                    not row["prior_local_only_stop"] and
                    not row["current_source_access_mismatch_flagged"],
                    "unsafe_good_decision:" + kid)
            meta = validator.parse_frontmatter(root / old_full)
            require(meta["id"] == meta["knowledge_id"] == kid and
                    meta["status"] == "review" and meta["owner"] == "PAISHU" and
                    meta["access_tier"] == "internal" and
                    meta["last_verified_at"] == "null" and
                    validator.split_values(meta["source_ids"]) == doc["source_ids"],
                    "old_metadata_drift:" + kid)
            first, last, paraphrase, scope, unresolved = decision
            require(isinstance(first, int) and isinstance(last, int) and
                    0 < first <= last, "line_range_invalid:" + kid)
            lines = source_bytes.decode("utf-8").splitlines()
            require(last <= len(lines) and
                    "\n".join(lines[first - 1:last]) in old_bytes.decode("utf-8") and
                    not CONTACT.search("\n".join(lines[first - 1:last])),
                    "source_line_not_safe_in_old_md:" + kid)
            locator = f"{sid}:L{first}-L{last}"
            old_rel = Path(old_full).relative_to(ASSET).as_posix()
            require(old_rel.endswith("__20260917.md"), "old_name_drift:" + kid)
            new_rel = old_rel.replace("__20260917.md", "__20260929.md")
            new_full = ASSET + "/" + new_rel
            require(not (root / new_full).exists(), "new_file_occupied:" + kid)
            claim = {"source_id": sid, "source_line_locator": locator,
                     "short_claim_paraphrase": safe(paraphrase),
                     "historical_scope": safe(scope),
                     "rights_privacy_original_limits": [safe(unresolved)]}
            outputs[new_full] = card(old_bytes.decode("utf-8"), meta, old_rel,
                                     claim, ledger.sha256(source_bytes), DATE)
            items.append({"knowledge_id": kid, "asset_path": ASSET,
                          "old_file": old_rel, "new_file": new_rel})
            receipt.update({"decision": "finite_review_card", "reason": safe(unresolved),
                            "source_line_locator": locator,
                            "short_claim_paraphrase": safe(paraphrase),
                            "new_current_md": new_full,
                            "new_md_sha256": ledger.sha256(outputs[new_full])})
        receipt_rows.append(receipt)
    required = {batch.MARKER, *(batch.GLOBAL + "/" + name for name in batch.OUTPUTS)}
    required.update(selected_source_paths)
    required.update(ASSET + "/" + validator.GOVERNANCE_DIR + "/" + name
                    for name in batch.INDEXES)
    for item in items:
        required.add(item["asset_path"] + "/" + item["old_file"])
        required.add(item["asset_path"] + "/" + item["new_file"])
    hashes = {rel: ledger.sha256(outputs[rel] if rel in outputs else
                                 batch.regular(batch.ensure_parents(root, rel)))
              for rel in sorted(required)}
    manifest = {"schema_version": batch.SCHEMA, "business_date": DATE,
                "items": items, "sha256": hashes}
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    receipt = {"schema_version": "paishu/health49-review-receipt-v1",
               "owner": "PAISHU", "business_date": DATE,
               "mutation_authority": False,
               "prestate": {rel: "sha256:" + value for rel, value in INPUTS.items()},
               "target_count": 49, "revised_count": len(items),
               "hold_count": len(HOLD),
               "manifest_sha256": ledger.sha256(manifest_bytes),
               "records": receipt_rows}
    receipt_json = (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    md_lines = ["# HEALTH49 精确 review 换版收据 — 2026-09-29", "",
                f"- 完整 ID 49 项：有限短卡 {len(items)}，hold/no-op {len(HOLD)}。",
                f"- 精确前态清单 SHA-256：`{ledger.sha256(manifest_bytes)}`。",
                "- 仅整理登记转写中的有限历史定位。原 PDF 同版、现时适用、整文再用权、隐私放行、PAISHU 接受均未通过。",
                "- 旧正式 MD 与 SOURCE 原字节保留；review/internal、last_verified_at=null 不变；无 Provider、向量或外发。", "",
                "| knowledge_id | 处置 | SOURCE 行位或 hold 原因 |",
                "| --- | --- | --- |"]
    for row in receipt_rows:
        md_lines.append("| " + row["knowledge_id"] + " | " + row["decision"] +
                        " | " + row.get("source_line_locator", row["reason"]) + " |")
    md_lines += ["", f"<!-- PAISHU_META updated_at={DATE} last_verified_at=null "
                 f"authority_scope=project-knowledge-governance source_hash={ledger.sha256(receipt_json)} "
                 "freshness_status=pending_review supersedes=none superseded_by=none -->", ""]
    receipt_md = "\n".join(md_lines).encode("utf-8")
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "target_count": 49, "revised_count": len(items), "hold_count": len(HOLD),
              "unique_sources": len(source_paths),
              "manifest_sha256": ledger.sha256(manifest_bytes),
              "receipt_json_sha256": ledger.sha256(receipt_json),
              "receipt_md_sha256": ledger.sha256(receipt_md)}
    if not apply:
        return result
    created: list[Path] = []
    try:
        for rel, data in sorted({**outputs, MANIFEST: manifest_bytes,
                                 RECEIPT_JSON: receipt_json,
                                 RECEIPT_MD: receipt_md}.items()):
            path = batch.ensure_parents(root, rel)
            with path.open("xb") as stream:
                created.append(path)
                stream.write(data)
    except Exception:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.root, args.apply), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
