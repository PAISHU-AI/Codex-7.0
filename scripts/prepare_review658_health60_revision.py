#!/usr/bin/env python3
"""Prepare the next 60 mutually exclusive health review candidates.

Default mode writes nothing. --apply creates only new review Markdown, an
exact-prestate batch manifest, and a 60-ID receipt; current selection is a
separate guarded transaction.
"""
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
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator
from scripts.prepare_review658_limited50_revision import card
from scripts.prepare_review658_limited66_revision import CONTACT

GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog/"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
DATE = "2026-09-29"
BATCH_NAME = "HEALTH60"
TARGET_COUNT = 60
EXCLUDE_IDS: set[str] = set()
READ_STOP_EXCLUSIONS: dict[str, dict[str, str]] = {}
THEORETICAL_COUNT: int | None = None
RECEIPT_SCHEMA = "paishu/health60-review-receipt-v1"
SELECTION_DESCRIPTION = "first 60 sorted eligible full IDs after current risk and prior24 exclusions"
INPUTS = {
    GLOBAL + "FULL_LIBRARY_CLOSURE_CONTROL__20260929.md": "5a558f74673ca39f840b73f74c8df7c8b68d37550c5cea7ce1c05f070ab64b1d",
    GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r26__20260929.json": "a971e4e9b73308de98c54b81c04d5fc6e51d2a4f8dddce6e55fc1879f075d6fc",
    GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r11__20260929.json": "a12f8297a070cd0aceb2e9452c48a11c67812444d7f2abd8c6e84c042585a7ad",
    GLOBAL + "REVIEW658_CORE_FORMAT_AUDIT__r10__20260929.json": "35163c37a61e7c5fcf86388a067220233377361b58511b6f93307a3891a683c2",
    GLOBAL + "review658-health485-currentness/HEALTH24_DEDUP_EVIDENCE__20260929.json": "aab2f64a4c280883238984b70cb2728765cbbc11452d450d967367e3d783fd45",
}
CONTROL, LEDGER, QUEUE, FORMAT, PRIOR24 = INPUTS
MANIFEST = GLOBAL + "REVIEW658_HEALTH60_REVISION_PRESTATE__20260929.json"
RECEIPT_JSON = GLOBAL + "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__20260929.json"
RECEIPT_MD = GLOBAL + "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__20260929.md"

# suffix -> (registered source ID, first line, last line, short attributed
# historical proposition, historical scope, specific unresolved boundary).
GOOD: dict[str, tuple[str, int, int, str, str, str]] = {
    "22627E30914D": ("SRC-20260917-001-0413", 92, 100, "2019年券商报告转述珀莱雅公告，称公司拟与PRIMA-DERM设立合资公司", "2019年拟议合作事件的研报转述", "公司原公告、实际设立与后续业务、旧报告同版和再用权待核"),
    "3DE1CA153433": ("SRC-20260917-001-0486", 96, 100, "2017年券商调研报告把金达威自2015年向下游保健品及运动营养领域延伸列为当时的公司布局", "2017年公司业务布局的分析师陈述", "各项收购公告、权益存续、市场份额、旧报告同版和再用权待核"),
    "64363A8A4A6F": ("SRC-20260917-001-0173", 137, 141, "2019年兴业证券周报记录当周新批准及新受理基金中包含养老目标基金", "2019年11月23日至29日周报对基金审批的记载", "官方审批原表、基金现时状态、旧报告同版和再用权待核"),
    "7BA8E4603E36": ("SRC-20260917-001-0084", 115, 119, "J.P. Morgan的2018年医院调查转写记载受访者当时对医疗IT支出的增长预期", "2018年调查对象的预算预期，不是实现值", "调查样本、加权口径、后验支出、原报告同版和再用权待核"),
    "8599E1949CC7": ("SRC-20260917-001-0205", 99, 104, "光大证券2020年研究比较淡马锡的商业化管理与GIC的外汇储备管理任务", "2020年研究对两机构历史职能的比较", "两机构原始年报、资产数字、后续职能变化、同版和再用权待核"),
    "8D16BC931903": ("SRC-20260917-001-0458", 92, 96, "安信证券历史报告转述西王食品拟联合春华资本收购Kerr股权的公告", "历史拟议收购的研报转述", "公司原公告、成交与权益存续、旧报告同版和再用权待核"),
    "979C6D539417": ("SRC-20260917-001-0462", 109, 118, "华创证券2018年点评将西王食品当时植物油收入变化归因于竞品价格竞争及业务结构调整", "2018年分析师对公司业务变化的解释", "公司原年报、竞争价格底表、归因后验、同版和再用权待核"),
    "9D0165B6C4C3": ("SRC-20260917-001-0329", 169, 175, "富达国际与支付宝理财平台2020年调查转写自述超过六万名平台用户参与，并称受访年轻组中约半数有储蓄习惯", "2020年特定平台样本的调查自述", "抽样框、年龄与储蓄定义、代表性、旧报告同版和再用权待核"),
}

# suffix -> precise no-op/hold reason. Decisions must cover the selected 60.
HOLD: dict[str, str] = {
    "02E036C96BFF": "OCR封面混入评级与荐股，旧审仍为hold",
    "0BE5052A9B5F": "首页OCR不可读，现时相关表格未核",
    "10DA5FD368D6": "只有星级评分发布时间预期，实际发布日期与官方规则未核",
    "12615B4E43A0": "周报行情数字与养老金增配观点缺原始指数和政策依据",
    "13E2EE4616BA": "旧合生元荐股与平台化预测，既有审查未放行",
    "190CF04603B9": "疫情呼吸机用途与需求属医疗及数字敏感判断，缺同版与临床依据",
    "24AD013580CB": "西王食品配置时点荐股，既有审查保持hold",
    "24B1473EFADE": "安琪酵母一季报荐股和盈利预测，缺独立实绩核对",
    "24F25DD9E353": "单平台旧月度销售数字缺原始底表和分类口径",
    "276FAF88E340": "仅得康复机构分析范围，未形成独特可保留命题",
    "28AE7FE6CCAF": "与前批近题版本关系未证，不能重复立卡",
    "2A74EC676207": "功效护肤封面OCR错乱，功效及市场判断缺一方实证",
    "2EA0B634F501": "政策原发页面未读，报告混有荐股判断",
    "3086BB3ADF3F": "OCR年份和数字混排且含荐股观点",
    "38D92E371CE2": "Tastewise同题家族与第三方副本关系未清",
    "3B05D2E29270": "动物疫苗市场预测OCR混排并伴随荐股",
    "3BF47F493397": "与另一目标首页实质同文，版本关系未证",
    "3FE40F44D1CC": "多篇养老文章汇编，逐篇作者及再用权未核",
    "41D22186B53A": "与另一目标首页实质同文，版本关系未证",
    "45546FAA8D0B": "西王食品成本及债务判断既有审查未放行",
    "480400226336": "三季业绩预告投资点评，公告与预测边界未核",
    "52E9AECF754E": "新登记官方PDF与历史原PDF字节不同，不能代替旧版",
    "53A8E757B4AC": "与前批近题且封面OCR不清，独立性未证",
    "5AEA96EA691E": "股票期权和成长预测缺后验及权利证据",
    "5B3353732DBE": "2011板块收益OCR混排且属于投资策略",
    "6052FD7046D0": "西王食品中报预测缺公告和实绩核对",
    "636CF4D68D40": "免疫细胞疗法叙述属医疗与投资预测，依据不足",
    "63B72A2B83D6": "原件首页明示Strictly Confidential，密级冲突需单独处理",
    "68298F815347": "季度业绩预增归因于原料价格，公告及价格底表未核",
    "6D0107229C59": "与已审同底层转写重复，拟参股不能当成交",
    "6E695963FF6A": "跨境电商渠道判断过泛且OCR及当时政策口径未清",
    "6E991B2E4830": "文内事件晚于标注日期，时间线自相矛盾",
    "6F5DD5F8A1AE": "与前批同题同段，监管表述时效未核",
    "7093EDAB6A81": "登记作者与封面证券机构冲突，并含证券评级",
    "763986221ACC": "历史工业增速和成本数字缺原始底数及报告原页",
    "7768570A3B66": "泛政策趋势清单，现行实施与独特信号不足",
    "7825F6227B13": "责任机构未核，扩产数字和投产后验缺证",
    "799CF7912004": "仅有医疗专题书目，疗效及监管现时性未核",
    "7CA415CC1CD4": "登记PDF与历史原PDF字节不一致，医健建议同版未证",
    "7FE37C80742C": "登记年份与文内后续事件冲突，拟议合资需公告核对",
    "7FEEDA3A7718": "仅为泛医养模式描述且发行机构归属简写未核",
    "8078DA358828": "旧板块指数涨幅缺精确刊期及原始行情底表",
    "85E682816E7E": "仅记录业绩预告，公告和实际半年报未核",
    "887C849A14C2": "作者日期未核、OCR错乱且旧法规已变迁",
    "8B450D5A3395": "仅有生命科学工具年度展望书目，缺独特可保留命题",
    "8E68544DD724": "仅有糖尿病产业链专题书目，医学效果不采",
    "8E95141F9BFD": "海外品牌与国内渠道互补框架过泛，估值与政策未核",
    "92235DCA3290": "单平台历史销售观察缺底表和统计口径",
    "961B969E5417": "后文含第三方广告，业绩归因和权利未核",
    "992AD921012A": "养老金基金投资进程缺官方披露和数字核对",
    "9A14A1DCF62C": "封面及次页无法抽文本，后页OCR失真且署名不清",
    "9BC8F2D6D770": "与前批近题同段，缺独立历史命题",
}


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def safe(value: str) -> str:
    require(isinstance(value, str) and value.strip() and "\n" not in value and
            "|" not in value and not CONTACT.search(value) and
            "联系人" not in value, "unsafe_decision_text")
    return value.strip()


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_changed")
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "root_missing")
    for rel, expected in INPUTS.items():
        require(batch.sha(batch.regular(root / rel)) == expected,
                "frozen_input_drift:" + rel)
    catalog = json.loads(batch.regular(root / (GLOBAL + "catalog.json")))
    current = {r["knowledge_id"]: r for r in catalog["documents"]}
    old_ledger = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / LEDGER))["records"]}
    queue = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / QUEUE))["records"]}
    fmt = {r["knowledge_id"]: r for r in json.loads(
        batch.regular(root / FORMAT))["records"]}
    prior24 = {r["knowledge_id"] for r in json.loads(
        batch.regular(root / PRIOR24))["records"]}
    initial_exclusions = EXCLUDE_IDS - set(READ_STOP_EXCLUSIONS)
    pre_targets = sorted(kid for kid, row in queue.items()
                         if row["partition"] == "health559" and
                         row["access_tier"] == "internal" and
                         row["status"] == "review" and
                         row["local_next_action"] ==
                         "whole_document_current_applicability_and_rights_review" and
                         row["limited_claim_current_revision"] is False and
                         fmt[kid]["format_signal"] == "direct_source_yaml_prefix" and
                         not row["current_third_party_insert_flagged"] and
                         not row["prior_local_only_stop"] and
                         not row["current_source_access_mismatch_flagged"] and
                         not row["prior_evidence_layers"] and kid not in prior24 and
                         kid not in initial_exclusions)
    require(THEORETICAL_COUNT is None or len(pre_targets) == THEORETICAL_COUNT,
            "theoretical_population_drift")
    for kid, excluded in READ_STOP_EXCLUSIONS.items():
        require(kid in pre_targets and kid in EXCLUDE_IDS and
                queue[kid]["access_tier"] == excluded["formal_access_tier"] == "internal" and
                excluded["tier_mismatch_confirmed"] == "false" and
                ledger.sha256(batch.regular(root / queue[kid]["current_md"]["path"].removeprefix(
                    "knowledge-retrieval/"))) == excluded["old_md_sha256"],
                "read_stop_md_drift:" + kid)
        source = next((item for item in queue[kid]["registered_sources"]
                       if item["source_id"] == excluded["source_id"]), None)
        require(source is not None and
                ledger.sha256(batch.regular(root / source["path"].removeprefix(
                    "knowledge-retrieval/"))) == excluded["source_sha256"],
                "read_stop_source_drift:" + kid)
    targets = [kid for kid in pre_targets if kid not in READ_STOP_EXCLUSIONS][:TARGET_COUNT]
    require(len(targets) == TARGET_COUNT and
            all(kid.startswith("KB-71-HEALTH-REPORT-") for kid in targets),
            "target_selection_drift")
    suffixes = {kid.removeprefix("KB-71-HEALTH-REPORT-") for kid in targets}
    require(suffixes == GOOD.keys() | HOLD.keys() and not GOOD.keys() & HOLD.keys(),
            "decision_coverage_drift")
    source_rows = batch.table_rows(root / ASSET / validator.GOVERNANCE_DIR /
                                   "SOURCE_INDEX.md", "SOURCE_INDEX.md")
    outputs: dict[str, bytes] = {}
    receipt_rows: list[dict] = []
    items: list[dict] = []
    selected_source_paths: set[str] = set()
    total_source_paths: set[str] = set()
    for kid in targets:
        row, prior, doc = queue[kid], old_ledger[kid], current[kid]
        old_full = row["current_md"]["path"].removeprefix("knowledge-retrieval/")
        old_bytes = batch.regular(root / old_full)
        require(old_full == prior["current_document_path"] == doc["document_path"] and
                old_full.startswith(ASSET + "/10_知识文档_KB/") and
                ledger.sha256(old_bytes) == row["current_md"]["sha256"] ==
                prior["current_document_sha256"] and row["current_md"]["byte_match"],
                "old_md_drift:" + kid)
        sources: dict[str, tuple[str, bytes]] = {}
        source_evidence: list[dict] = []
        for declared in row["registered_sources"]:
            sid = declared["source_id"]
            sr = batch.one(source_rows, source_id=sid)
            rel = ASSET + "/" + sr["relative_path"]
            data = batch.regular(root / rel)
            require("knowledge-retrieval/" + rel == declared["path"] and
                    sr["sha256"].removeprefix("sha256:") ==
                    declared["sha256"].removeprefix("sha256:") == batch.sha(data) and
                    sr["access_tier"] == "internal" and
                    kid in validator.split_values(sr["linked_knowledge_ids"]),
                    "source_index_or_sha_drift:" + kid + ":" + sid)
            sources[sid] = (rel, data)
            total_source_paths.add(rel)
            source_evidence.append({"source_id": sid, "source_path": rel,
                                    "source_sha256": ledger.sha256(data)})
        require(set(sources) == set(doc["source_ids"]) and
                len(sources) == len(row["registered_sources"]),
                "source_identity_drift:" + kid)
        evidence = {"knowledge_id": kid, "old_current_md": old_full,
                    "old_md_sha256": ledger.sha256(old_bytes),
                    "registered_sources": source_evidence,
                    "status": "review", "access_tier": "internal",
                    "last_verified_at": None,
                    "whole_document_currentness_accepted": False,
                    "rights_privacy_clearance": False,
                    "historical_original_pdf_same_version": False}
        suffix = kid.removeprefix("KB-71-HEALTH-REPORT-")
        decision = GOOD.get(suffix)
        if decision is None:
            evidence.update({"decision": "hold", "reason": safe(HOLD[suffix]),
                             "new_current_md": None})
        else:
            sid, first, last, paraphrase, scope, unresolved = decision
            require(sid in sources and isinstance(first, int) and
                    isinstance(last, int) and 0 < first <= last,
                    "claim_source_or_range_invalid:" + kid)
            source_rel, source_data = sources[sid]
            lines = source_data.decode("utf-8").splitlines()
            excerpt = "\n".join(lines[first - 1:last])
            require(last <= len(lines) and excerpt in old_bytes.decode("utf-8") and
                    not CONTACT.search(excerpt) and "联系人" not in excerpt and
                    "执业证书编号" not in excerpt,
                    "claim_locator_unsafe_or_not_in_old_md:" + kid)
            meta = validator.parse_frontmatter(root / old_full)
            require(meta["id"] == meta["knowledge_id"] == kid and
                    meta["version"] == "1.0" and meta["status"] == "review" and
                    meta["owner"] == "PAISHU" and meta["access_tier"] == "internal" and
                    meta["last_verified_at"] == "null" and
                    validator.split_values(meta["source_ids"]) == doc["source_ids"],
                    "old_metadata_drift:" + kid)
            old_rel = Path(old_full).relative_to(ASSET).as_posix()
            require(old_rel.endswith("__20260917.md"), "old_filename_drift:" + kid)
            new_rel = old_rel.replace("__20260917.md", "__20260929.md")
            new_full = ASSET + "/" + new_rel
            require(not (root / new_full).exists(), "new_file_occupied:" + kid)
            locator = f"{sid}:L{first}-L{last}"
            claim = {"source_id": sid, "source_line_locator": locator,
                     "short_claim_paraphrase": safe(paraphrase),
                     "historical_scope": safe(scope),
                     "rights_privacy_original_limits": [safe(unresolved)]}
            outputs[new_full] = card(old_bytes.decode("utf-8"), meta, old_rel,
                                     claim, ledger.sha256(source_data), DATE)
            items.append({"knowledge_id": kid, "asset_path": ASSET,
                          "old_file": old_rel, "new_file": new_rel})
            selected_source_paths.update(path for path, _ in sources.values())
            evidence.update({"decision": "finite_review_card",
                             "reason": safe(unresolved),
                             "source_line_locator": locator,
                             "short_claim_paraphrase": safe(paraphrase),
                             "new_current_md": new_full,
                             "new_md_sha256": ledger.sha256(outputs[new_full])})
        receipt_rows.append(evidence)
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
    receipt = {"schema_version": RECEIPT_SCHEMA,
               "owner": "PAISHU", "business_date": DATE,
               "mutation_authority": False,
               "prestate": {rel: "sha256:" + sha for rel, sha in INPUTS.items()},
               "selection": SELECTION_DESCRIPTION,
               "target_count": len(targets), "revised_count": len(items),
               "hold_count": len(HOLD), "manifest_sha256": ledger.sha256(manifest_bytes),
               "records": receipt_rows}
    if READ_STOP_EXCLUSIONS:
        receipt["theoretical_pre_exclusion_count"] = THEORETICAL_COUNT
        receipt["read_stop_exclusions"] = READ_STOP_EXCLUSIONS
    receipt_json = (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    lines = [f"# {BATCH_NAME} 逐 ID 有限审查收据 — 2026-09-29", "",
             f"- {TARGET_COUNT} 个完整 ID：有限 review 卡 {len(items)} 项，hold/no-op {len(HOLD)} 项。",
             f"- 精确写入前态清单 SHA-256：`{ledger.sha256(manifest_bytes)}`。",
             "- 现时官网可得与历史原 PDF 缺失分别记录；历史转写不证明同版、整文权利或现时适用。",
             "- 所有项目保持 review/internal，旧 MD 与 SOURCE 保留；不刷新 last_verified_at，不激活或写向量。", "",
             "| knowledge_id | 决定 | SOURCE 行位或 hold 原因 |",
             "| --- | --- | --- |"]
    if READ_STOP_EXCLUSIONS:
        lines[5:5] = [
            f"- 原筛选余 {THEORETICAL_COUNT} 项，另有 {len(READ_STOP_EXCLUSIONS)} 项来源分发/权利限制信号，停止进一步正文读取并移出本批；这不等于已证实正式 access_tier 冲突。",
        ]
    for item in receipt_rows:
        lines.append("| " + item["knowledge_id"] + " | " + item["decision"] +
                     " | " + item.get("source_line_locator", item["reason"]) + " |")
    lines += ["", f"<!-- PAISHU_META updated_at={DATE} last_verified_at=null "
              f"authority_scope=project-knowledge-governance source_hash={ledger.sha256(receipt_json)} "
              "freshness_status=pending_review supersedes=none superseded_by=none -->", ""]
    receipt_md = "\n".join(lines).encode("utf-8")
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "target_count": len(targets), "revised_count": len(items),
              "hold_count": len(HOLD), "registered_source_paths": len(total_source_paths),
              "selected_source_paths": len(selected_source_paths),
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
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
