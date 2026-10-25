#!/usr/bin/env python3
"""Conservatively add source cards to the 559-document health corpus."""

from __future__ import annotations

import csv
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT / "knowledge-retrieval/06_RESEARCH/health-industry-reports-2026"
REPORTS, SOURCE = ROOT / "kb/reports", ROOT / "source"
TODAY = "2026-08-09"
OWNED_KEYS = {
    "id", "status", "access_tier", "last_reviewed", "source_ref",
    "publisher", "source_institution", "co_publishers", "source_institution_type",
    "source_platform", "publishing_platform", "platform_confidence", "platform_evidence", "source_url", "distribution_platform",
    "publication_date", "publication_year", "year", "publication_year_candidates", "publication_date_precision",
    "attribution_confidence", "attribution_evidence", "ingest_channel",
    "source_collection_assurance", "attribution_verification_status",
    "local_ingest_permission", "usage_rights", "commercial_republication_rights",
    "external_distribution_rights", "data_asset_transaction_rights",
    "sensitive_data_screening", "vector_eligibility",
}

ORGS = sorted([
    "全国老龄工作委员会办公室", "国家卫生健康委员会", "国家市场监督管理总局",
    "国家发展和改革委员会", "国家药品监督管理局", "工业和信息化部",
    "人力资源和社会保障部", "文化和旅游部", "中国人民银行", "财政部", "商务部",
    "国务院发展研究中心", "中国老龄科学研究中心", "中国旅游研究院",
    "国家金融与发展实验室", "清华大学老龄社会研究中心", "中国社会科学院",
    "中国证券投资基金业协会", "中国养老金融50人论坛", "养老金融50人论坛",
    "联合国粮食及农业组织", "联合国粮农组织", "世界卫生组织", "世界银行",
    "联合国人口基金", "中国公益研究院", "中国保健协会", "中国营养学会",
    "中国营养保健食品协会", "中国老年保健协会", "中国老龄产业协会",
    "腾讯金融研究院", "杭州贝壳研究院", "贝壳研究院", "功能食品圈", "库润数据",
    "微博健康", "魔镜市场情报", "星图数据", "21世纪经济报道", "第一财经",
    "第一财经商业数据中心", "动脉网", "亿翰智库", "亿励盛", "头豹研究院", "中指研究院",
    "前瞻产业研究院", "中商产业研究院", "赛迪顾问", "亿欧智库", "蛋壳研究院",
    "易观分析", "易观", "世联行",
    "艾瑞咨询", "艾媒咨询", "艾媒", "策颐咨询", "煜寒咨询", "普华永道", "毕马威",
    "麦肯锡", "德勤", "安永", "贝恩", "罗兰贝格", "波士顿咨询", "益普索",
    "尼尔森IQ", "尼尔森", "凯度", "沙利文", "美世", "富达",
    "蚂蚁财富", "CFA协会", "复旦大学", "清华大学", "北京ESG研究院",
    "北京大学", "中国人民大学", "浙江大学", "上海交通大学", "中信银行", "南方基金",
    "友邦人寿", "平安人寿", "中国太保", "中国平安", "泰康溢彩", "泰康保险集团", "红杉中国", "红杉资本", "财联社", "新华社", "人民网",
    "京东健康", "阿里健康", "京东到家", "京东", "腾讯研究院", "腾讯",
    "AgeClub", "Tastewise", "微播易", "探谋", "Mob研究院", "极光大数据", "CBNData",
    "参照系", "国家统计局", "国家卫生健康委", "民政部", "市场监管总局",
    "IMF", "J.P.摩根", "摩根大通", "摩根士丹利", "高盛高华", "高盛", "瑞银",
    "瑞信", "巴克莱", "汇丰", "野村", "美银美林", "IBM", "NIFD", "IAR",
    "中信证券", "华创证券", "安信证券", "海通证券", "东方证券", "国联证券",
    "东北证券", "平安证券", "信达证券", "方正证券", "天风证券", "天风", "西南证券", "中金公司",
    "兴业证券", "民生证券", "国海证券", "广发证券", "国金证券", "东吴证券",
    "华福证券", "高华证券", "光大证券", "万联证券", "中泰证券", "太平洋证券",
    "国信证券", "西部证券", "上海证券", "长江证券", "招商证券", "申万宏源",
    "申银万国", "华泰证券", "国泰君安", "银河证券", "中银证券", "中银国际",
    "浙商证券", "开源证券", "国盛证券", "财通证券", "东兴证券", "华安证券",
    "华西证券", "国元证券", "山西证券", "渤海证券", "东海证券", "东莞证券",
], key=len, reverse=True)
PLATFORMS = [
    "微博健康", "第一财经", "财联社", "21世纪经济报道", "动脉网", "AgeClub",
    "京东到家", "京东", "微播易", "慧博投研资讯", "慧博资讯", "发现报告",
    "报告邦", "报告大厅", "清禾讲堂",
]
DISTRIBUTORS = {"慧博投研资讯", "慧博资讯", "发现报告", "报告邦", "报告大厅", "清禾讲堂"}
DOMAIN_MAP = {
    "stats.gov.cn": "国家统计局官网", "nhc.gov.cn": "国家卫生健康委员会官网",
    "gov.cn": "中国政府网", "samr.gov.cn": "国家市场监督管理总局官网",
    "citics.com": "中信证券官网", "hcyjs.com": "华创证券研究所平台",
    "essence.com.cn": "安信证券平台", "cjsc.com.cn": "长江证券平台",
    "r.qlzq.com.cn": "中泰证券研究平台", "iresearch.com.cn": "艾瑞咨询平台",
    "dfzq.com.cn": "东方证券研究平台", "htsec.com": "海通证券研究平台",
    "ebscn.com": "光大证券研究平台", "gf.com.cn": "广发证券研究平台",
    "cindasc.com": "信达证券研究平台", "xyzq.com.cn": "兴业证券研究平台",
    "gjzq.com.cn": "国金证券研究平台", "nesc.cn": "东北证券研究平台",
    "cmschina.com.cn": "招商证券研究平台", "ghzq.com.cn": "国海证券研究平台",
    "htsc.com": "华泰证券研究平台", "tfzq.com": "天风证券研究平台",
    "guosen.com.cn": "国信证券研究平台", "cgws.com": "长城证券研究平台",
    "dxzq.net.cn": "东兴证券研究平台", "glsc.com.cn": "国联证券研究平台",
    "swsc.com.cn": "西南证券研究平台", "hibor.com.cn": "慧博投研资讯",
    "orientsec.com.cn": "东方证券研究平台", "gtjas.com": "国泰君安研究平台",
    "cicc.com.cn": "中金公司研究平台", "gyzq.com.cn": "国元证券研究平台",
    "tpyzq.com": "太平洋证券研究平台", "pingan.com.cn": "中国平安官网",
    "foundersc.com": "方正证券研究平台",
}
PLATFORM_ORG_MAP = {
    "国家统计局官网": "国家统计局", "国家卫生健康委员会官网": "国家卫生健康委员会",
    "国家市场监督管理总局官网": "国家市场监督管理总局", "中信证券官网": "中信证券",
    "华创证券研究所平台": "华创证券", "安信证券平台": "安信证券", "长江证券平台": "长江证券",
    "中泰证券研究平台": "中泰证券", "艾瑞咨询平台": "艾瑞咨询", "东方证券研究平台": "东方证券",
    "海通证券研究平台": "海通证券", "光大证券研究平台": "光大证券", "广发证券研究平台": "广发证券",
    "信达证券研究平台": "信达证券", "兴业证券研究平台": "兴业证券", "国金证券研究平台": "国金证券",
    "东北证券研究平台": "东北证券", "招商证券研究平台": "招商证券", "国海证券研究平台": "国海证券",
    "华泰证券研究平台": "华泰证券", "天风证券研究平台": "天风证券", "国信证券研究平台": "国信证券",
    "长城证券研究平台": "长城证券", "东兴证券研究平台": "东兴证券", "国联证券研究平台": "国联证券",
    "西南证券研究平台": "西南证券", "国泰君安研究平台": "国泰君安", "中金公司研究平台": "中金公司",
    "国元证券研究平台": "国元证券", "太平洋证券研究平台": "太平洋证券", "中国平安官网": "中国平安",
    "方正证券研究平台": "方正证券",
}
PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\]\[\)（），,;；]+", re.I)
DOMAIN_RE = re.compile(r"(?:[a-z0-9-]+\.)+(?:com\.cn|org\.cn|gov\.cn|net\.cn|edu\.cn|com|org|net|cn)", re.I)


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def parse_doc(text: str) -> tuple[list[str], dict[str, str], str]:
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("invalid front matter")
    end = text.find("\n---\n", 4)
    lines = text[4:end].splitlines()
    data: dict[str, str] = {}
    for line in lines:
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if m:
            raw = m.group(2).strip()
            if raw.startswith('"') and raw.endswith('"'):
                try:
                    raw = json.loads(raw)
                except json.JSONDecodeError:
                    raw = raw[1:-1]
            data[m.group(1)] = raw
    return lines, data, text[end + 5:]


def y(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, (list, dict, bool, int, float)):
        return json.dumps(value, ensure_ascii=False)
    return json.dumps(str(value), ensure_ascii=False)


def first_page_slice(text: str, limit: int = 5000) -> str:
    page = text
    if "## 第 1 页" in page:
        page = page.split("## 第 1 页", 1)[1].split("\n\n---\n\n", 1)[0]
    return page[:limit]


def ordered_org_hits(text: str) -> list[str]:
    folded = text.casefold()
    positioned = sorted(
        ((folded.find(org.casefold()), -len(org), org) for org in ORGS if org.casefold() in folded),
        key=lambda item: (item[0], item[1]),
    )
    result: list[str] = []
    for _, _, org in positioned:
        if any(org in existing for existing in result):
            continue
        result.append(org)
    return result


def pick_orgs(filename: str, head: str) -> tuple[list[str], str, str]:
    hits = ordered_org_hits(filename)
    if hits:
        confidence, evidence = "candidate_high", "source_filename"
    else:
        hits = ordered_org_hits(first_page_slice(head, 3500))
        confidence, evidence = ("candidate_medium", "first_page_cover_region") if hits else ("unknown", "none")
    result: list[str] = []
    for hit in hits:
        if hit not in result and not any(hit in existing and hit != existing for existing in result):
            result.append(hit)
    return result[:8], confidence, evidence


def org_type(name: str) -> str:
    checks = [
        ("government", ("国家", "国务院", "民政部", "财政部", "商务部", "委员会办公室", "市场监管总局", "中国人民银行")),
        ("international_org", ("联合国", "世界卫生组织", "世界银行", "IMF")),
        ("securities", ("证券", "中金公司", "J.P.摩根", "摩根大通", "摩根士丹利", "高盛", "瑞银", "瑞信", "巴克莱", "汇丰", "野村", "美银美林")),
        ("university_research", ("大学", "科学院", "研究院", "研究所", "实验室", "智库", "NIFD")),
        ("association", ("协会", "学会", "联合会", "论坛", "CFA")),
        ("consultancy_data", ("咨询", "益普索", "麦肯锡", "普华永道", "毕马威", "安永", "贝恩", "美世", "魔镜", "星图", "库润", "Tastewise", "易观", "世联")),
        ("media_platform", ("第一财经", "财联社", "21世纪经济报道", "动脉网", "AgeClub", "微博", "微播易", "慧博", "清禾讲堂")),
        ("enterprise_financial", ("银行", "基金", "人寿", "保险", "京东", "腾讯", "IBM", "富达", "蚂蚁财富", "泰康", "中国太保", "中国平安")),
    ]
    for label, needles in checks:
        if any(n in name for n in needles):
            return label
    return "unknown" if name == "待核验" else "enterprise_or_other"


def pick_date(filename: str, head: str) -> tuple[str | None, int | None, list[int], str, str]:
    for token in re.findall(r"(?<!\d)(20\d{6})(?!\d)", filename):
        try:
            d = datetime.strptime(token, "%Y%m%d")
            return d.strftime("%Y-%m-%d"), d.year, [d.year], "day", "candidate_high"
        except ValueError:
            pass
    months = re.findall(r"(?<!\d)(20\d{2})[.年/-](0?[1-9]|1[0-2])(?:月)?(?!\d)", filename)
    if months:
        year, month = months[-1]
        return f"{year}-{int(month):02d}", int(year), [int(year)], "month", "candidate_medium"
    years = sorted(set(int(v) for v in re.findall(r"(?<!\d)(20\d{2})(?!\d)", filename) if 2000 <= int(v) <= 2026))
    if len(years) == 1:
        return str(years[0]), years[0], years, "year", "candidate_medium"
    explicit = re.search(r"(?:发布日期|发布时间|出版日期)\s*[:：]?\s*(20\d{2})[年./-](\d{1,2})[月./-](\d{1,2})", head[:10000])
    if explicit:
        year, month, day = map(int, explicit.groups())
        try:
            d = datetime(year, month, day)
            return d.strftime("%Y-%m-%d"), year, [year], "day", "candidate_medium"
        except ValueError:
            pass
    first_page = head
    if "## 第 1 页" in first_page:
        first_page = first_page.split("## 第 1 页", 1)[1].split("\n\n---\n\n", 1)[0]
    cover_years = sorted(set(int(v) for v in re.findall(r"(?<!\d)(20\d{2})(?!\d)", first_page[:10000]) if 2000 <= int(v) <= 2026))
    candidates = sorted(set(years + cover_years))
    if len(candidates) == 1:
        return str(candidates[0]), candidates[0], candidates, "year", "candidate_low"
    return None, None, candidates, "unknown", "unknown"


def pick_platform(filename: str, head: str) -> tuple[str, str, str, str | None, str | None]:
    for platform in PLATFORMS:
        if platform.casefold() in filename.casefold():
            return platform, "candidate_high", "source_filename", None, platform if platform in DISTRIBUTORS else None
    first_page = first_page_slice(head, 5000)
    urls = URL_RE.findall(first_page)
    domains = DOMAIN_RE.findall(first_page)
    url = urls[0] if urls else (domains[0] if domains else None)
    if url:
        low = url.casefold()
        for domain, label in DOMAIN_MAP.items():
            if domain in low:
                return label, "candidate_medium", "first_page_url_or_domain", url, label if label in DISTRIBUTORS else None
        match = DOMAIN_RE.search(low)
        if match:
            return match.group(0), "candidate_medium", "first_page_url_or_domain", url, None
    for platform in PLATFORMS:
        if platform.casefold() in first_page.casefold():
            return platform, "candidate_medium", "first_page_cover_region", None, platform if platform in DISTRIBUTORS else None
    return "待核验", "unknown", "none", None, None


def record_for(path: Path, fm: dict[str, str], body: str) -> dict[str, object]:
    filename = fm.get("source_filename", path.name)
    orgs, confidence, evidence = pick_orgs(filename, body)
    pub_date, pub_year, year_candidates, precision, date_conf = pick_date(filename, body)
    platform, platform_confidence, platform_evidence, source_url, distributor = pick_platform(filename, body)
    if not orgs and platform in PLATFORM_ORG_MAP:
        orgs = [PLATFORM_ORG_MAP[platform]]
        confidence, evidence = "candidate_medium", "first_page_official_domain"
    signals = []
    if PHONE_RE.search(body):
        signals.append("phone_pattern_detected")
    if EMAIL_RE.search(body):
        signals.append("email_pattern_detected")
    restricted = "中国社会养老创新发展论坛会议签到汇总" in filename
    source_sha = fm.get("source_sha256", "")
    institution = orgs[0] if orgs else "待核验"
    return {
        "id": f"health-report:{source_sha[:12]}", "status": "review",
        "access_tier": "restricted" if restricted else "internal",
        "last_reviewed": TODAY, "source_ref": fm.get("source_path", ""),
        "title": fm.get("title", path.stem), "industry_bucket": fm.get("industry_bucket", "待核验"),
        "publisher": institution, "source_institution": institution, "co_publishers": orgs[1:],
        "source_institution_type": org_type(institution), "publishing_platform": platform,
        "source_platform": platform,
        "platform_confidence": platform_confidence, "platform_evidence": platform_evidence,
        "source_url": source_url, "distribution_platform": distributor,
        "publication_date": pub_date, "publication_year": pub_year, "year": pub_year,
        "publication_year_candidates": year_candidates,
        "publication_date_precision": precision, "date_confidence": date_conf,
        "attribution_confidence": confidence, "attribution_evidence": evidence,
        "ingest_channel": "user_local_original_material",
        "source_collection_assurance": "user_confirmed_authoritative_source_collection",
        "attribution_verification_status": "auto_extracted_pending_human_source_page_review",
        "local_ingest_permission": "granted_user_confirmed_2026-08-09",
        "usage_rights": "local_knowledge_use_authorized",
        "commercial_republication_rights": "unverified",
        "external_distribution_rights": "unverified",
        "data_asset_transaction_rights": "unverified",
        "sensitive_data_screening": signals or ["no_pattern_detected_by_basic_scan"],
        "vector_eligibility": "blocked_sensitive_source" if restricted else "staged_review_not_default_retrievable",
        "source_filename": filename, "source_path": fm.get("source_path", ""),
        "source_sha256": source_sha, "source_format": Path(filename).suffix.lower().lstrip("."),
        "markdown_path": path.relative_to(ROOT).as_posix(),
    }


def update_doc(path: Path, lines: list[str], body: str, r: dict[str, object]) -> None:
    kept = [line for line in lines if not any(line.startswith(f"{key}:") for key in OWNED_KEYS)]
    kept = ["review_status: source_landed_attribution_enriched_pending_semantic_review" if line.startswith("review_status:") else line for line in kept]
    additions = [
        f"id: {y(r['id'])}", "status: review", f"access_tier: {r['access_tier']}",
        f"last_reviewed: {TODAY}", f"source_ref: {y(r['source_ref'])}",
        f"publisher: {y(r['publisher'])}", f"source_institution: {y(r['source_institution'])}", f"co_publishers: {y(r['co_publishers'])}",
        f"source_institution_type: {r['source_institution_type']}",
        f"source_platform: {y(r['source_platform'])}", f"publishing_platform: {y(r['publishing_platform'])}",
        f"platform_confidence: {r['platform_confidence']}", f"platform_evidence: {r['platform_evidence']}",
        f"source_url: {y(r['source_url'])}",
        f"distribution_platform: {y(r['distribution_platform'])}",
        f"publication_date: {y(r['publication_date'])}", f"publication_year: {y(r['publication_year'])}", f"year: {y(r['year'])}",
        f"publication_year_candidates: {y(r['publication_year_candidates'])}",
        f"publication_date_precision: {r['publication_date_precision']}",
        f"attribution_confidence: {r['attribution_confidence']}", f"attribution_evidence: {r['attribution_evidence']}",
        "ingest_channel: user_local_original_material", "local_ingest_permission: granted_user_confirmed_2026-08-09",
        "source_collection_assurance: user_confirmed_authoritative_source_collection",
        "attribution_verification_status: auto_extracted_pending_human_source_page_review",
        "usage_rights: local_knowledge_use_authorized", "commercial_republication_rights: unverified",
        "external_distribution_rights: unverified", "data_asset_transaction_rights: unverified",
        f"sensitive_data_screening: {y(r['sensitive_data_screening'])}", f"vector_eligibility: {r['vector_eligibility']}",
    ]
    path.write_text("---\n" + "\n".join(kept + additions) + "\n---\n" + body, encoding="utf-8")


def update_metadata() -> None:
    now = datetime.now(timezone.utc).strftime("%H:%M:%SZ")
    text = f"""id: health-industry-reports-2026
title: 大健康产业行业报告知识库
asset_type: research_report_corpus
categories: [保健, 功能性食品饮料, 康养, 养老]
owner: PAISHU Knowledge Steward
status: review
access_tier: internal
last_reviewed: {TODAY}
source_ref: kb/reports; source/conversion-manifest.csv; source/source-attribution-register.csv
review_status: source_landed_attribution_enriched_pending_semantic_review
authority_scope: external-source
source_collection_assurance: user_confirmed_authoritative_source_collection
local_ingest_permission: granted_user_confirmed_2026-08-09
usage_rights: local_knowledge_use_authorized
commercial_republication_rights: unverified
external_distribution_rights: unverified
data_asset_transaction_rights: unverified
created_at: 2026-08-09T00:00:00Z
updated_at: 2026-08-09T{now}
last_verified_at: 2026-08-09T{now}
source_hash: see_source_conversion_manifest_and_attribution_register
freshness_status: current
vector_projection: staged_review_not_default_retrievable
"""
    (ROOT / "metadata.yml").write_text(text, encoding="utf-8")


def write_registers(records: list[dict[str, object]], freeze: dict[str, object]) -> dict[str, object]:
    csv_path = SOURCE / "source-attribution-register.csv"
    fields = [
        "id", "status", "access_tier", "title", "industry_bucket", "publisher", "source_institution",
        "co_publishers", "source_institution_type", "source_platform", "publishing_platform", "platform_confidence", "platform_evidence", "source_url",
        "distribution_platform", "publication_date", "publication_year", "year", "publication_year_candidates", "publication_date_precision",
        "date_confidence", "attribution_confidence", "attribution_evidence", "source_filename",
        "source_path", "source_sha256", "source_format", "local_ingest_permission", "usage_rights",
        "source_collection_assurance", "attribution_verification_status",
        "commercial_republication_rights", "external_distribution_rights", "data_asset_transaction_rights",
        "sensitive_data_screening", "vector_eligibility", "markdown_path", "markdown_sha256_after_enrichment",
    ]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for record in records:
            row = dict(record)
            row["co_publishers"] = json.dumps(row["co_publishers"], ensure_ascii=False)
            row["sensitive_data_screening"] = json.dumps(row["sensitive_data_screening"], ensure_ascii=False)
            writer.writerow({key: row.get(key) for key in fields})
    buckets = Counter(str(r["industry_bucket"]) for r in records)
    confidence = Counter(str(r["attribution_confidence"]) for r in records)
    institutions = Counter(str(r["source_institution"]) for r in records)
    platforms = Counter(str(r["publishing_platform"]) for r in records)
    exceptions = {
        "unknown_institution": [str(r["markdown_path"]) for r in records if r["source_institution"] == "待核验"],
        "unknown_publication_year": [str(r["markdown_path"]) for r in records if r["publication_year"] is None],
        "ambiguous_publication_year_candidates": [str(r["markdown_path"]) for r in records if r["publication_year"] is None and r["publication_year_candidates"]],
        "no_publication_year_evidence": [str(r["markdown_path"]) for r in records if r["publication_year"] is None and not r["publication_year_candidates"]],
        "unknown_platform": [str(r["markdown_path"]) for r in records if r["publishing_platform"] == "待核验"],
        "restricted": [str(r["markdown_path"]) for r in records if r["access_tier"] == "restricted"],
    }
    audit = {
        "schema_version": "paishu-health-source-attribution/v1", "generated_at": datetime.now(timezone.utc).isoformat(),
        "review_date": TODAY, "status": "review", "formal_local_landing": True,
        "record_count": len(records), "unique_source_hashes": len({str(r["source_sha256"]) for r in records}),
        "unique_source_paths": len({str(r["source_path"]) for r in records}), "bucket_counts": dict(sorted(buckets.items())),
        "attribution_confidence_counts": dict(sorted(confidence.items())),
        "unknown_institution_count": len(exceptions["unknown_institution"]),
        "unknown_publication_year_count": len(exceptions["unknown_publication_year"]),
        "ambiguous_publication_year_candidates_count": len(exceptions["ambiguous_publication_year_candidates"]),
        "no_publication_year_evidence_count": len(exceptions["no_publication_year_evidence"]),
        "unknown_platform_count": len(exceptions["unknown_platform"]), "restricted_count": len(exceptions["restricted"]),
        "rights_boundary": {"local_knowledge_use": "authorized_by_user", "commercial_republication": "unverified", "external_distribution": "unverified", "data_asset_transaction": "unverified"},
        "freeze": freeze, "register_sha256": file_hash(csv_path), "exceptions": exceptions,
    }
    (SOURCE / "source-attribution-audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# 大健康产业行业报告｜来源机构与发布平台索引", "",
        f"> 状态：正式本地落盘 / `review`｜登记日期：{TODAY}｜逐文档记录：{len(records)} 份。", "",
        "## 标准口径", "",
        "- `source_institution` 为发布机构候选；自动抽取不取代封面、版权页或官方发布页复核。",
        "- `publishing_platform` 为原始发布平台候选；本地 Downloads 路径只属于摄入渠道。",
        "- `distribution_platform` 单列二次分发/分享渠道，不冒充发布机构。",
        "- 用户已授权本地知识使用；商业转载、外部分发和数据资产交易权未据此推定。", "",
        "## 四类分布", "", "| 类别 | 文档数 |", "|---|---:|",
    ]
    lines += [f"| {k} | {v} |" for k, v in sorted(buckets.items())]
    lines += ["", "## 来源机构候选（前 40）", "", "| 机构 | 文档数 |", "|---|---:|"]
    lines += [f"| {k} | {v} |" for k, v in institutions.most_common(40) if k != "待核验"]
    lines += ["", "## 发布/分发平台候选（前 30）", "", "| 平台 | 文档数 |", "|---|---:|"]
    lines += [f"| {k} | {v} |" for k, v in platforms.most_common(30) if k != "待核验"]
    lines += [
        "", "## 复核队列", "",
        f"- 发布机构待核验：{len(exceptions['unknown_institution'])} 份。",
        f"- 发布年份待核验：{len(exceptions['unknown_publication_year'])} 份。",
        f"  - 其中有多个年份候选：{len(exceptions['ambiguous_publication_year_candidates'])} 份；无可用年份证据：{len(exceptions['no_publication_year_evidence'])} 份。",
        f"- 原始发布平台待核验：{len(exceptions['unknown_platform'])} 份。",
        f"- `restricted`：{len(exceptions['restricted'])} 份。",
        "- 完整逐项路径见 `source-attribution-audit.json`；逐文档字段见 `source-attribution-register.csv`。", "",
        "## 状态升级规则", "",
        "只有机构、日期、原始平台、页级证据、语义抽查、访问边界和检索回指均验证后，单份文档才可由 `review` 升为 `active`。", "",
    ]
    (SOURCE / "source-institution-platform-index.md").write_text("\n".join(lines), encoding="utf-8")
    return audit


def update_docs(count: int) -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = re.sub(r"\n## 正式落盘与来源登记（.*?(?=\n## |\Z)", "", readme, flags=re.S)
    readme += f"""

## 正式落盘与来源登记（{TODAY}）

- {count} 份唯一、可读 Markdown 均以 `status: review` 正式进入本地知识库。
- 用户确认本批资料来自其认可的权威来源集合并授权本地知识使用；逐文档仍保留机构、平台、年份与证据置信度。
- 逐文档登记：`source/source-attribution-register.csv`；汇总与复核队列：`source/source-institution-platform-index.md`；结构化审计：`source/source-attribution-audit.json`。
- 落盘硬校验：`source/knowledge-landing-validation.json`；4 个失败原件与同题可读版本映射：`source/failed-source-coverage-map.md`。
- 本地使用授权不自动等于商业转载、外部分发、会计确认或数据资产交易权。
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    gov = (ROOT / "governance.md").read_text(encoding="utf-8")
    gov = re.sub(r"\n## 来源归属与权利边界（.*?(?=\n## |\Z)", "", gov, flags=re.S)
    gov += f"""

## 来源归属与权利边界（{TODAY}）

- 每份 Markdown 必须携带治理字段以及发布机构、平台、年份和证据置信度。
- 自动抽取只能置于 `review`；未经页级人工复核不得升为 `active`。
- 发布机构、原始发布平台、二次分发平台与本地摄入路径分开记录。
- 用户确认的本地使用授权不外推为商业转载、对外分发、会计确认或数据资产交易权。
- 失败原件必须保留原错误；同题可读版本只能作为知识覆盖映射，不得改写为字节、版次或法律等同。
- `restricted` 及潜在个人信息文档先人工分级，禁止直接进入默认可检索投影。
"""
    (ROOT / "governance.md").write_text(gov, encoding="utf-8")


def main() -> int:
    paths = sorted(REPORTS.glob("*.md"))
    if len(paths) != 559:
        raise SystemExit(f"freeze gate failed: expected 559 Markdown reports, found {len(paths)}")
    now = datetime.now(timezone.utc).timestamp()
    recent_tmp = [p for p in (ROOT / "缓存/临时渲染/tmp").rglob("*") if p.is_file() and now - p.stat().st_mtime < 120] if (ROOT / "缓存/临时渲染/tmp").exists() else []
    if recent_tmp:
        raise SystemExit(f"freeze gate failed: converter temp activity detected ({len(recent_tmp)} files in last 120s)")
    freeze = {
        "report_count_before": len(paths), "manifest_sha256": file_hash(SOURCE / "conversion-manifest.csv"),
        "conversion_summary_sha256": file_hash(SOURCE / "conversion-summary.json"), "temporary_files_recent_120s": 0,
    }
    records: list[dict[str, object]] = []
    for path in paths:
        lines, fm, body = parse_doc(path.read_text(encoding="utf-8"))
        record = record_for(path, fm, body)
        update_doc(path, lines, body, record)
        record["markdown_sha256_after_enrichment"] = file_hash(path)
        records.append(record)
    if len({str(r["id"]) for r in records}) != 559:
        raise SystemExit("stable id uniqueness check failed")
    update_metadata()
    audit = write_registers(records, freeze)
    update_docs(len(records))
    print(json.dumps({
        "ok": True, "report_count": len(records), "bucket_counts": audit["bucket_counts"],
        "unknown_institution": audit["unknown_institution_count"],
        "unknown_platform": audit["unknown_platform_count"], "unknown_year": audit["unknown_publication_year_count"],
        "restricted": audit["restricted_count"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
