#!/usr/bin/env python3
"""Prepare the exact remaining HEALTH42 internal review batch."""
from __future__ import annotations

import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import prepare_review658_health60_revision as batch

G = batch.GLOBAL
batch.INPUTS = {
    G + "FULL_LIBRARY_CLOSURE_CONTROL__20260929.md": "07e7c958ae600d91c25c03879495f6869b8bc47c0034bb4092ffd8186bbb3b79",
    G + "FULL_CORPUS_DISPOSITION_LEDGER__r27__20260929.json": "3971ebb9b2c5f00861c337dfd99deec6324ae1a93978094d1ee3709c6b2747ad",
    G + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r12__20260929.json": "3215d45fef7159dc132502113e47bf9a312cc9a434f072eced45d26b6c3db78e",
    G + "REVIEW658_CORE_FORMAT_AUDIT__r11__20260929.json": "03cb3ec2dd23d53a386713f7999a29127e72e74b790b95b5e0c9ae365bd25623",
    G + "review658-health485-currentness/HEALTH24_DEDUP_EVIDENCE__20260929.json": "aab2f64a4c280883238984b70cb2728765cbbc11452d450d967367e3d783fd45",
    G + "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__r02__20260929.json": "4b0c850a3d9e8ffb4662bf339acdcc2cc24d71c5f9c14dc22a1b116edd2ed7c3",
}
batch.CONTROL = next(iter(batch.INPUTS))
batch.LEDGER = G + "FULL_CORPUS_DISPOSITION_LEDGER__r27__20260929.json"
batch.QUEUE = G + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r12__20260929.json"
batch.FORMAT = G + "REVIEW658_CORE_FORMAT_AUDIT__r11__20260929.json"
batch.PRIOR24 = G + "review658-health485-currentness/HEALTH24_DEDUP_EVIDENCE__20260929.json"
batch.MANIFEST = G + "REVIEW658_HEALTH42_REVISION_PRESTATE__20260929.json"
batch.RECEIPT_JSON = G + "review658-semantic-triage/HEALTH42_REVIEW_RECEIPT__20260929.json"
batch.RECEIPT_MD = G + "review658-semantic-triage/HEALTH42_REVIEW_RECEIPT__20260929.md"
batch.BATCH_NAME = "HEALTH42"
batch.TARGET_COUNT = 39
batch.RECEIPT_SCHEMA = "paishu/health42-review-receipt-v1"
batch.SELECTION_DESCRIPTION = (
    "theoretical 42 remaining after registered filters and HEALTH60 r02; "
    "exclude three newly found source-distribution restrictions, no replacement")
previous = json.loads((Path(__file__).resolve().parents[1] / "knowledge-retrieval" /
                       "10_GOVERNANCE/global-markdown-first-catalog/"
                       "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__r02__20260929.json")
                      .read_text(encoding="utf-8"))
batch.EXCLUDE_IDS = {row["knowledge_id"] for row in previous["records"]} | {
    "KB-71-HEALTH-REPORT-63B72A2B83D6",
    "KB-71-HEALTH-REPORT-BD08105C8B27",
    "KB-71-HEALTH-REPORT-C5C53E403CF5",
    "KB-71-HEALTH-REPORT-DB02F029BF11"}
batch.THEORETICAL_COUNT = 42
batch.READ_STOP_EXCLUSIONS = {
    "KB-71-HEALTH-REPORT-BD08105C8B27": {
        "cover_marker": "Restricted - Internal",
        "classification": "source_distribution_rights_signal; body_read_stopped",
        "formal_access_tier": "internal",
        "tier_mismatch_confirmed": "false",
        "old_md_sha256": "sha256:40282b452a9fa9ebd15377444d69acbcccfe9f77ab3122fdcdb5c7a979ceb00b",
        "source_id": "SRC-20260917-001-0361",
        "source_sha256": "sha256:871e673f642d58ffe641408af578fd524a9e5e2660bf2d706683433bb44edbcd",
    },
    "KB-71-HEALTH-REPORT-C5C53E403CF5": {
        "cover_marker": "仅供内部客户参考",
        "classification": "source_distribution_rights_signal; body_read_stopped",
        "formal_access_tier": "internal",
        "tier_mismatch_confirmed": "false",
        "old_md_sha256": "sha256:192c61a541f22a04fda141aa3659aa6f592eafc2595eea40720160dbd92ab330",
        "source_id": "SRC-20260917-001-0352",
        "source_sha256": "sha256:72c904869d0277461e2d75e9f19e2b0e4414f48389e7e9ad835a9457a801dfda",
    },
    "KB-71-HEALTH-REPORT-DB02F029BF11": {
        "source_marker": "SOURCE L667 says this report is for securities-firm clients only",
        "classification": "source_distribution_rights_signal; body_read_stopped",
        "formal_access_tier": "internal",
        "tier_mismatch_confirmed": "false",
        "old_md_sha256": "sha256:d38fe343762344a8b9382bde6a280dab35f32c5c0861958657c60b83db0915c7",
        "source_id": "SRC-20260917-001-0167",
        "source_sha256": "sha256:f2a396ccc362f5c3c222cab98e586fbc0dcb9cd349a65e731fbe39f5404b7201",
    },
}

# Each retained claim is a bounded historical attribution, never an activation.
batch.GOOD = {
    "BC94CAC0D642": ("SRC-20260917-001-0297", 98, 106, "国信证券2013年研究把广东当时征求意见的集中药交平台与重庆已有平台作采购机制比较", "2013年药品交易平台政策设计的历史分析", "广东与重庆官方规则、实际实施和价格效果、旧报告同版及再用权待核"),
    "CA6CB1871FFF": ("SRC-20260917-001-0224", 104, 110, "2016年医药周报在当时争议背景下判断免疫细胞治疗监管可能收紧，并讨论医院科室外包整治", "2016年作者对监管风险的历史判断", "后续官方监管、临床证据、旧报告同版与再用权待核，不作医疗建议"),
    "DB901956E3FC": ("SRC-20260917-001-0135", 113, 118, "东莞证券2020年研究把仙乐健康描述为保健品合同开发与制造企业，向品牌及渠道提供开发、生产和技术服务", "2020年公司业务模式的券商描述", "公司原年报、收入结构、旧报告同版及再用权待核"),
    "DEF276EB2734": ("SRC-20260917-001-0477", 412, 422, "CAFF50的2022年养老金融调查转写自述面向城镇成年人，采用多种访问方式并回收有效问卷", "2022年特定调查的方法自述", "抽样方法实际执行、样本代表性、原PDF同版与再用权待核，不将结果外推"),
    "F65839271FF9": ("SRC-20260917-001-0133", 113, 115, "民生证券2019年研究认为养老服务依赖人力且可贸易性较低，服务供给缺口难靠进口弥补", "2019年作者对养老服务供给约束的判断", "服务供给实证、跨题版本关系、旧报告同版和再用权待核"),
}
batch.HOLD = {
    "A0D3506287E3": "调查首页OCR与样本信息未核，缺独特可靠命题",
    "A6154BDDC0B6": "第三方镜像与已删原PDF字节不同，不能判同版",
    "A65F0618404B": "与前批近题，版本关系未证",
    "A83FC58C67F3": "金达威年报荐股及盈利判断，既有审查未放行",
    "AE1B072791BA": "美国备案制度和增长数字混OCR，历史市场口径未核",
    "AE395EC66595": "测算底表和政策适用性未核",
    "B6FBAA6CF3D0": "金达威财务荐股且来源含疑似号码，保持停读",
    "B764F14ECE41": "体外诊断增长预测OCR混排并伴随荐股",
    "B9B5BCEF99C8": "医保刷卡政策地方差异及市场比例未核",
    "BC8C7FA30DC3": "药品功效及品牌预测缺安全证据",
    "BD3C5608CBCA": "糖尿病市场预测原始表未读且涉及医疗投资",
    "BE150E9332A3": "西王食品毛利率与增长预测伴随荐股",
    "C19A65C20BCD": "目标日期与目标风险基金设计属通用方法，缺独特历史信号",
    "C3E0E72FE1B8": "基金投资价值与超额收益荐买，后验未核",
    "C3EEA3BE7805": "机构标识OCR残缺且旧审证据不足",
    "C7D8376A4953": "收购交易权益和财务实际未核，报告含估值荐股",
    "C9411D450C7D": "中医药政策及行情仅二手转述，官方原文和药品适用未核",
    "CAA05AD14D42": "动物疫苗未来市场空间以预测为主且封面OCR混乱",
    "CEDB49BE78C1": "半年报业绩解释缺公司底表、原页及机构署名核对",
    "CFD271787FB6": "行业增速低基数解释缺原始底数和同版原页",
    "D2A4AF05DC64": "发行机构待核，疫苗招标和宠物市场均为政策或空间预测",
    "D579DF700953": "与前批同一研报同段，缺独特命题",
    "D94C8BB92FA8": "首页不可抽文字、次页有第三方分享插页，主体同版未清",
    "DC5544374768": "责任机构待核，正文集中疗效审批和肿瘤市场预期",
    "DEB5806BA8AD": "养老金入市和缺口可控主要是假设及投资预期，刊期未核",
    "DF9B7602C349": "新登记官方PDF与历史原PDF字节不符，书目版权页不足成卡",
    "E0C33A431197": "功效护肤判断OCR错乱且混投资预判",
    "E2ECB59C5EC4": "医药策略以医保控费、增长和荐股预测为主，现行政策未核",
    "F0EB337DA815": "与另一ID同题同段且旧统计表未读，缺独立命题",
    "F18EC671F3EE": "封面仅增长预测、次页第三方资料插页",
    "F5B70452FC8B": "机构作者待核，市场渠道预测混第三方销售数字",
    "F6A80466ED41": "调查封面OCR损坏，样本与担忧占比混列",
    "F88627C449B0": "投资策略含第三方广告，监管与市场推断未独立核",
    "FA29DD970A41": "作者待核且对具名企业有未证实负面指控和荐股",
}


if __name__ == "__main__":
    raise SystemExit(batch.main())
