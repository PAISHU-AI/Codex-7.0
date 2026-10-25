#!/usr/bin/env python3
"""Classify safe current review bodies for direct-source YAML transcription.

Never reads a body in the local-only safety hold set. This is a quality signal,
not a semantic review, source-rights check, or authorization to rewrite text.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from build_review658_single_pass_queue import CATALOG, ROOT, checked_knowledge_file, digest
from reconcile_review658_evidence_layers import create


QUEUE_NAME = "REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__20260928.json"
QUEUE_SHA = "4b9c346bd8fefec5d9f2a0d383fb2c9c9c1a42a22e86b4440457424106743fcd"


def classify(text: str) -> str:
    match = re.search(r"(?m)^## Core knowledge\s*$", text)
    if not match:
        return "core_heading_missing"
    rest = text[match.end():]
    next_heading = re.search(r"(?m)^## [^\n]+$", rest)
    core = rest[: next_heading.start()] if next_heading else rest
    lead = core.lstrip()[:350]
    if lead.startswith("---") and re.search(r"(?m)^title:", lead):
        return "direct_source_yaml_prefix"
    return "not_direct_source_yaml_prefix"


def build(timestamp: str | None = None) -> tuple[dict, str]:
    queue_path = CATALOG / QUEUE_NAME
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    regenerated, _ = create(queue["generated_at"])
    if queue != regenerated or digest(queue_path) != QUEUE_SHA:
        raise ValueError("current queue or its source evidence drifted")
    records = []
    counts = Counter()
    partitions = Counter()
    for row in queue["records"]:
        kid = row["knowledge_id"]
        risk = (
            row["prior_local_only_stop"]
            or row["source_access_mismatch_flagged_in_r17"]
            or (row["partition"] == "other99" and row["local_next_action"] == "multimodal_privacy_and_rights_review")
        )
        if risk:
            label = "body_not_read_safety_hold"
        else:
            path = checked_knowledge_file(row["current_md"]["path"])
            if "sha256:" + digest(path) != row["current_md"]["sha256"]:
                raise ValueError(f"current formal MD drift: {kid}")
            label = classify(path.read_text(encoding="utf-8"))
        counts[label] += 1
        partitions[(row["partition"], label)] += 1
        records.append({
            "knowledge_id": kid,
            "partition": row["partition"],
            "access_tier": row["access_tier"],
            "current_md_path": row["current_md"]["path"],
            "current_md_sha256": row["current_md"]["sha256"],
            "format_signal": label,
            "semantic_content_review": "not_performed_by_this_audit",
            "status_change": False,
        })
    if len(records) != 658 or len({r["knowledge_id"] for r in records}) != 658:
        raise ValueError("658-ID coverage drift")
    stamp = timestamp or datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    summary = {
        "review_ids": 658,
        "body_not_read_safety_hold": counts["body_not_read_safety_hold"],
        "safe_bodies_inspected": 658 - counts["body_not_read_safety_hold"],
        "direct_source_yaml_prefix": counts["direct_source_yaml_prefix"],
        "not_direct_source_yaml_prefix": counts["not_direct_source_yaml_prefix"],
        "core_heading_missing": counts["core_heading_missing"],
        "health_direct_source_yaml_prefix": partitions[("health559", "direct_source_yaml_prefix")],
        "other_direct_source_yaml_prefix": partitions[("other99", "direct_source_yaml_prefix")],
    }
    report = {
        "schema_version": "paishu/review658-core-format-audit-v1",
        "owner": "PAISHU",
        "authority_scope": "project-knowledge-governance",
        "generated_at": stamp,
        "mutation_authority": False,
        "input_queue": {"path": str(queue_path.relative_to(ROOT)), "sha256": "sha256:" + digest(queue_path)},
        "method": "Local read-only test of the first 350 characters in the current Core knowledge section; 59 risk bodies deliberately not read. A YAML prefix is a direct-transcription signal, not proof that every claim is wrong. Non-prefix is not proof of curation.",
        "summary": summary,
        "records": records,
    }
    md = f"""# 658 项当前知识正文格式质量审计 — {stamp[:10]}

- 负责人 PAISHU；现行输入为[队列 r02]({QUEUE_NAME})，真 SHA `sha256:{digest(queue_path)}`；只读、`mutation_authority=false`。
- 658 个 review 完整 ID 精确覆盖。按已知隐私/密级/附件风险，**{summary['body_not_read_safety_hold']}** 项只用元数据与指纹、不读正文；其余 **{summary['safe_bodies_inspected']}** 份当前 MD 在真 SHA 相符后做局部结构检查。
- **{summary['direct_source_yaml_prefix']}** 份（健康 {summary['health_direct_source_yaml_prefix']}、其他 {summary['other_direct_source_yaml_prefix']}）在 `## Core knowledge` 开头仍直接出现原转写 YAML `---` / `title:` 前缀。这是“PDF/其他来源转写直接贴入正式知识正文”的强格式质量信号；Markdown-first 结构验证器通过不代表这些正文已被知识整理。
- **{summary['not_direct_source_yaml_prefix']}** 份未命中此固定前缀，不据此宣称已完成整文语义、时效或权利审查。**{summary['core_heading_missing']}** 份缺 Core knowledge 标题。

机器版逐 ID 记录当前正式 MD 路径/真 SHA、格式信号与安全停读。该审计不摘录正文、不改变 SOURCE、KB、四索引、状态、访问级别或向量；不能用前缀检测自动删减原知识。对命中项的下一动作是按已有书目与来源证据，对实际命题逐项整理为历史知识或明确 hold，保留旧版本和登记 SOURCE；敏感停读项先解决权限/隐私边界。

<!-- PAISHU_META updated_at={stamp} last_verified_at={stamp} authority_scope=project source_hash=sha256:{digest(queue_path)} freshness_status=current supersedes=none superseded_by=none -->
"""
    return report, md


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.write and args.verify:
        parser.error("choose one mode")
    today = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d")
    jpath = CATALOG / f"REVIEW658_CORE_FORMAT_AUDIT__{today}.json"
    mpath = CATALOG / f"REVIEW658_CORE_FORMAT_AUDIT__{today}.md"
    recorded = json.loads(jpath.read_text(encoding="utf-8"))["generated_at"] if args.verify and jpath.exists() else None
    result, md = build(recorded)
    payloads = ((jpath, json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"), (mpath, md))
    if args.write:
        for path, content in payloads:
            if path.exists() and path.read_text(encoding="utf-8") != content:
                raise ValueError(f"refuse overwrite: {path}")
        for path, content in payloads:
            if not path.exists():
                path.write_text(content, encoding="utf-8")
    if args.verify:
        for path, content in payloads:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise ValueError(f"format audit mismatch: {path}")
    print(json.dumps({"summary": result["summary"], "json": str(jpath), "markdown": str(mpath)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
