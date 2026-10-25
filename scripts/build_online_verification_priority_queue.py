#!/usr/bin/env python3
"""Prioritize online verification leads without treating URLs as evidence."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from urllib.parse import urlparse

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as atomic


SCHEMA = "paishu/online-verification-priority-queue-v1"

GOVERNMENT_OR_INTERGOVERNMENTAL = {
    "www.gov.cn", "gov.cn", "www.samr.gov.cn", "samr.gov.cn",
    "www.stats.gov.cn", "stats.gov.cn", "www.who.int", "who.int",
}
FIRST_PARTY_METHOD_OR_PUBLISHER = {
    "fortelabs.com", "www.fortelabs.com", "www.buildingasecondbrain.com",
    "buildingasecondbrain.com", "www.simonandschuster.com", "simonandschuster.com",
}
FIRST_PARTY_ORGANIZATION = {
    "worldaic.com.cn", "www.worldaic.com.cn", "www.10086.cn", "10086.cn",
    "www.chinatelecom.com.cn", "chinatelecom.com.cn", "www.chinatower.com",
    "chinatower.com", "www.c114.com.cn", "c114.com.cn",
}
RESEARCH_PUBLISHER = {
    "www.cindasc.com", "cindasc.com", "www.clsa.com", "clsa.com",
    "www.nesc.cn", "nesc.cn", "research.cicc.com", "www.foundersc.com",
    "foundersc.com",
}
SECONDARY_MEDIA = {
    "www.sohu.com", "sohu.com", "news.sohu.com", "baijiahao.baidu.com",
    "ex.chinadaily.com.cn", "finance.eastmoney.com", "fortune.com",
    "news.qq.com", "news.youth.cn", "paper.xinmin.cn", "www.gongkong.com",
    "www.leiphone.com", "www.smartcity.team", "diatribe.org", "techcrunch.com",
}


def normalize_domain(value: str) -> str:
    value = value.strip().casefold().rstrip(".")
    if "://" in value:
        value = (urlparse(value).hostname or "").casefold()
    return value


def domain_class(domain: str) -> str:
    domain = normalize_domain(domain)
    if domain in GOVERNMENT_OR_INTERGOVERNMENTAL or domain.endswith(".gov.cn"):
        return "government_or_intergovernmental"
    if domain in FIRST_PARTY_METHOD_OR_PUBLISHER:
        return "first_party_method_or_publisher"
    if domain in FIRST_PARTY_ORGANIZATION:
        return "first_party_organization"
    if domain in RESEARCH_PUBLISHER:
        return "research_publisher"
    if domain in SECONDARY_MEDIA:
        return "secondary_media"
    return "unclassified_lead"


def priority(classes: set[str], access_tier: str) -> str:
    if access_tier != "internal":
        return "P5_separate_access_review"
    if "government_or_intergovernmental" in classes:
        return "P1_official_authority"
    if classes.intersection({"first_party_method_or_publisher", "first_party_organization"}):
        return "P2_first_party"
    if "research_publisher" in classes:
        return "P3_research_publisher"
    if classes == {"secondary_media"}:
        return "P4_secondary_only"
    return "P4_mixed_or_unclassified"


def build(workset: dict, checked_at: str) -> dict:
    rows = []
    for document in workset["documents"]:
        if not document["online_leads_present"]:
            continue
        domains = sorted({normalize_domain(value) for value in document["domains"] if value})
        classes = {domain_class(value) for value in domains}
        rows.append({
            "knowledge_id": document["knowledge_id"],
            "title": document["title"],
            "document_path": document["document_path"],
            "asset_path": document["asset_path"],
            "access_tier": document["access_tier"],
            "priority": priority(classes, document["access_tier"]),
            "domains": domains,
            "domain_classes": sorted(classes),
            "urls": document["urls"],
            "invalid_urls": document["invalid_urls"],
            "decision": "verification_leads_only",
            "activation_authority": False,
            "required_action": "read_primary_source_and_verify_claim_scope",
        })
    rows.sort(key=lambda row: (row["priority"], row["knowledge_id"].encode("utf-8")))
    if len(rows) != workset["documents_with_online_leads"]:
        raise ValueError("online lead population drift")
    priority_counts = Counter(row["priority"] for row in rows)
    class_counts = Counter(value for row in rows for value in row["domain_classes"])
    by_asset = defaultdict(list)
    for row in rows:
        by_asset[row["asset_path"]].append(row["knowledge_id"])
    batches = []
    for asset, ids in by_asset.items():
        asset_rows = [row for row in rows if row["asset_path"] == asset]
        counts = Counter(row["priority"] for row in asset_rows)
        batches.append({
            "asset_path": asset,
            "lead_priority": min(counts),
            "priority_counts": dict(sorted(counts.items())),
            "knowledge_ids": sorted(ids),
            "document_count": len(ids),
        })
    batches.sort(key=lambda row: (row["lead_priority"], row["asset_path"].encode("utf-8")))
    return {
        "schema_version": SCHEMA,
        "checked_at": checked_at,
        "owner": "PAISHU",
        "mutation_authority": False,
        "knowledge_mutated": False,
        "provider_called": False,
        "vector_changed": False,
        "document_count": len(rows),
        "batch_count": len(batches),
        "priority_counts": dict(sorted(priority_counts.items())),
        "domain_class_counts": dict(sorted(class_counts.items())),
        "documents": rows,
        "batches": batches,
        "boundary": (
            "Domain classes are routing priorities only. A URL, domain, HTTP 200, "
            "or search snippet is not evidence and grants no activation authority."
        ),
    }


def markdown(result: dict) -> str:
    lines = [
        "# 在线核验优先队列",
        "",
        f"- 核验日期：`{result['checked_at']}`",
        "- 知识库负责人：`PAISHU`",
        f"- 有联网线索文档：`{result['document_count']}`",
        f"- 资产批次：`{result['batch_count']}`",
        "- 知识修改：`false`",
        "- 向量修改：`false`",
        "",
        "## 优先级统计",
        "",
    ]
    for key, value in result["priority_counts"].items():
        lines.append(f"- `{key}`：`{value}`")
    lines.extend([
        "",
        "## 执行边界",
        "",
        "域名只用于决定先读谁，不等于来源已经支持知识主张。每一份文档仍须读取原文、核对发布日期、适用范围、版权、冲突和当前效力。二手媒体只能作为线索，不能单独批准 active。",
        "",
        "## 资产批次",
        "",
        "| 最高线索优先级 | 资产 | 文档数 | 文档级优先级分布 |",
        "| --- | --- | ---: | --- |",
    ])
    for row in result["batches"]:
        breakdown = ", ".join(f"{key}:{value}" for key, value in row["priority_counts"].items())
        lines.append(
            f"| {row['lead_priority']} | {row['asset_path']} | {row['document_count']} | {breakdown} |"
        )
    lines.extend([
        "",
        "<!-- PAISHU_META updated_at=2026-09-22 last_verified_at=2026-09-22 authority_scope=project source_hash=derived freshness_status=current supersedes=none superseded_by=none -->",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workset", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    parser.add_argument("--checked-at", required=True)
    args = parser.parse_args()
    result = build(json.loads(args.workset.read_text(encoding="utf-8")), args.checked_at)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    atomic.atomic_write(args.output_json, (
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode())
    atomic.atomic_write(args.output_md, markdown(result).encode())
    print(json.dumps({
        "ok": True,
        "documents": result["document_count"],
        "batches": result["batch_count"],
        "priority_counts": result["priority_counts"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
