#!/usr/bin/env python3
"""Recheck direct transcription prefixes after the 66-document review switch."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from audit_review658_core_format import classify
from build_review658_single_pass_queue import CATALOG, ROOT, checked_knowledge_file, digest


QUEUE = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r03__20260928.json"
QUEUE_SHA = "7d6476e77e670058344e1e08490941756c4a58467692977ec7af625c975bb8bf"
OLD_AUDIT = CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__20260928.json"
OLD_AUDIT_SHA = "7e4e4621a7bb9a63217bd894d7300ef1ae784eecc4257b322a744adab4527c95"


def build(timestamp: str | None = None) -> tuple[dict, str]:
    if digest(QUEUE) != QUEUE_SHA or digest(OLD_AUDIT) != OLD_AUDIT_SHA:
        raise ValueError("frozen queue or prior audit drifted")
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    prior = json.loads(OLD_AUDIT.read_text(encoding="utf-8"))
    before = {r["knowledge_id"]: r for r in prior["records"]}
    if len(before) != len(queue["records"]) != 658:
        raise ValueError("population drift")
    records = []
    counts = Counter()
    changed = []
    for row in queue["records"]:
        kid = row["knowledge_id"]
        if kid not in before:
            raise ValueError(f"new review ID: {kid}")
        risk = (
            row["prior_local_only_stop"]
            or row["current_source_access_mismatch_flagged"]
            or (row["partition"] == "other99" and row["local_next_action"] == "multimodal_privacy_and_rights_review")
        )
        if risk:
            label = "body_not_read_safety_hold"
        else:
            path = checked_knowledge_file(row["current_md"]["path"])
            if "sha256:" + digest(path) != row["current_md"]["sha256"]:
                raise ValueError(f"current MD drift: {kid}")
            label = classify(path.read_text(encoding="utf-8"))
        counts[label] += 1
        previous = before[kid]
        if previous["current_md_path"] != row["current_md"]["path"]:
            changed.append(kid)
        else:
            if previous["current_md_sha256"] != row["current_md"]["sha256"] or previous["format_signal"] != label:
                raise ValueError(f"non-target format drift: {kid}")
        records.append({
            "knowledge_id": kid,
            "partition": row["partition"],
            "access_tier": row["access_tier"],
            "current_md_path": row["current_md"]["path"],
            "current_md_sha256": row["current_md"]["sha256"],
            "format_signal": label,
            "semantic_content_review": "limited_claim_only" if row["limited_claim_current_revision"] else "not_performed_by_this_audit",
            "status_change": False,
        })
    if len(set(changed)) != len(changed) or len(changed) != 66:
        raise ValueError("66 changed-current set drift")
    if any(r["format_signal"] != "not_direct_source_yaml_prefix" for r in records if r["knowledge_id"] in changed):
        raise ValueError("new limited card still has direct source prefix")
    stamp = timestamp or datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    summary = {
        "review_ids": 658,
        "body_not_read_known_safety_hold": counts["body_not_read_safety_hold"],
        "body_prefix_inspected_after_known_hold_exclusion": 658 - counts["body_not_read_safety_hold"],
        "direct_source_yaml_prefix": counts["direct_source_yaml_prefix"],
        "not_direct_source_yaml_prefix": counts["not_direct_source_yaml_prefix"],
        "core_heading_missing": counts["core_heading_missing"],
        "changed_current_md": len(changed),
        "formal_status_changes": 0,
    }
    result = {
        "schema_version": "paishu/review658-core-format-audit-v2",
        "owner": "PAISHU",
        "authority_scope": "project-knowledge-governance",
        "generated_at": stamp,
        "mutation_authority": False,
        "supersedes": {"path": str(OLD_AUDIT.relative_to(ROOT)), "sha256": "sha256:" + digest(OLD_AUDIT)},
        "input_queue": {"path": str(QUEUE.relative_to(ROOT)), "sha256": "sha256:" + digest(QUEUE)},
        "method": "Local current-version Core knowledge prefix check; known risk bodies not decoded for this audit; no-pattern is not privacy clearance, non-prefix is not semantic approval.",
        "summary": summary,
        "changed_current_ids": sorted(changed),
        "records": records,
    }
    md = f"""# 658 项当前知识正文格式审计 r02 — {stamp[:10]}

- 负责人 PAISHU；以[现行队列 r03](REVIEW658_SINGLE_PASS_TASK_QUEUE__r03__20260928.json)真 SHA `sha256:{digest(QUEUE)}` 为导航。本版取代[旧格式审计](REVIEW658_CORE_FORMAT_AUDIT__20260928.json)的当前路径结论，旧审计仍作 r17 前态证据。
- 66 份来源行位限定的 review MD 已换版，按现行字节实测：直接来源 YAML 前缀 **491→{summary['direct_source_yaml_prefix']}**，未命中前缀 **108→{summary['not_direct_source_yaml_prefix']}**；既有安全 hold **{summary['body_not_read_known_safety_hold']}** 份在本审计不读正文。其余 **{summary['body_prefix_inspected_after_known_hold_exclusion']}** 份只是前缀检查，不等于隐私清除或整文整理通过。
- 全 658 review ID 与现行队列精确同集；只有 66 个当前 MD 路径/指纹发生变化，其余记录仍指向同一文件。正式状态、访问级别、来源与活动向量未因本次格式复核变化。
- 剩余 {summary['direct_source_yaml_prefix']} 份直贴信号须按具体来源命题和安全边界治理；不能因为新卡未命中此模式就标为 active。

<!-- PAISHU_META updated_at={stamp} last_verified_at={stamp} authority_scope=project source_hash=sha256:{digest(QUEUE)} freshness_status=current supersedes=REVIEW658_CORE_FORMAT_AUDIT__20260928.json superseded_by=none -->
"""
    return result, md


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--business-date", help="YYYYMMDD output date; defaults to current Shanghai date")
    args = parser.parse_args()
    if args.write and args.verify:
        parser.error("choose one mode")
    today = args.business_date or datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d")
    if len(today) != 8 or not today.isdigit():
        parser.error("--business-date must be YYYYMMDD")
    jpath = CATALOG / f"REVIEW658_CORE_FORMAT_AUDIT__r02__{today}.json"
    mpath = CATALOG / f"REVIEW658_CORE_FORMAT_AUDIT__r02__{today}.md"
    recorded = json.loads(jpath.read_text(encoding="utf-8"))["generated_at"] if args.verify and jpath.exists() else None
    result, md = build(recorded)
    payloads = ((jpath, json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"), (mpath, md))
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
                raise ValueError(f"current format audit drift: {path}")
    print(json.dumps({"summary": result["summary"], "json": str(jpath), "markdown": str(mpath)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
