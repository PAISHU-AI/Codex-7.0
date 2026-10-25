#!/usr/bin/env python3
"""Recheck the 658 current Core prefixes after the 50-document review switch."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from audit_review658_core_format import classify
from build_review658_single_pass_queue import CATALOG, ROOT, checked_knowledge_file, digest


QUEUE = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r04__20260929.json"
QUEUE_SHA = "ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168"
OLD = CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r02__20260928.json"
OLD_SHA = "29a2c0b5cc362b5771cda50253357dd748051d058d394bac1a942fe4327c5cf0"


def build(timestamp: str | None = None) -> tuple[dict, str]:
    if digest(QUEUE) != QUEUE_SHA or digest(OLD) != OLD_SHA:
        raise ValueError("frozen queue or previous audit drift")
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    prior = json.loads(OLD.read_text(encoding="utf-8"))
    before = {r["knowledge_id"]: r for r in prior["records"]}
    if len(before) != len(queue["records"]) != 658:
        raise ValueError("population drift")
    records = []
    counts = Counter()
    changed = []
    for row in queue["records"]:
        kid = row["knowledge_id"]
        if kid not in before:
            raise ValueError("new review ID: " + kid)
        risk = (row["prior_local_only_stop"] or
                row["current_source_access_mismatch_flagged"] or
                (row["partition"] == "other99" and
                 row["local_next_action"] == "multimodal_privacy_and_rights_review"))
        if risk:
            label = "body_not_read_safety_hold"
        else:
            path = checked_knowledge_file(row["current_md"]["path"])
            if "sha256:" + digest(path) != row["current_md"]["sha256"]:
                raise ValueError("current MD drift: " + kid)
            label = classify(path.read_text(encoding="utf-8"))
        counts[label] += 1
        previous = before[kid]
        if previous["current_md_path"] != row["current_md"]["path"]:
            changed.append(kid)
        elif previous["current_md_sha256"] != row["current_md"]["sha256"] or previous["format_signal"] != label:
            raise ValueError("non-target format drift: " + kid)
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
    if len(set(changed)) != len(changed) or len(changed) != 50:
        raise ValueError("50 changed-current set drift")
    if any(r["format_signal"] != "not_direct_source_yaml_prefix" for r in records
           if r["knowledge_id"] in changed):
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
        "schema_version": "paishu/review658-core-format-audit-v3",
        "owner": "PAISHU", "authority_scope": "project-knowledge-governance",
        "generated_at": stamp, "mutation_authority": False,
        "supersedes": {"path": str(OLD.relative_to(ROOT)), "sha256": "sha256:" + digest(OLD)},
        "input_queue": {"path": str(QUEUE.relative_to(ROOT)), "sha256": "sha256:" + digest(QUEUE)},
        "method": "Local current-version Core prefix check; known-risk bodies not decoded; no-pattern is not privacy clearance or semantic approval.",
        "summary": summary,
        "changed_current_ids": sorted(changed),
        "records": records,
    }
    md = f"""# 658 项当前知识正文格式审计 r03 — {stamp[:10]}

- 负责人 PAISHU；以[现行队列 r04](REVIEW658_SINGLE_PASS_TASK_QUEUE__r04__20260929.json)真 SHA `sha256:{digest(QUEUE)}` 为导航。旧 r02 审计保留为历史前态。
- 按现行字节实测：直接 SOURCE YAML 前缀 **425→{summary['direct_source_yaml_prefix']}**；未命中 **174→{summary['not_direct_source_yaml_prefix']}**；既有安全 hold **{summary['body_not_read_known_safety_hold']}** 份不读正文。
- 精确 50 个当前 MD 路径/哈希发生变化；其余 608 个 review 路径/哈希未变。未命中前缀不等于整文、隐私、权利或现时适用性通过。
- 正式状态、访问级别、SOURCE、活动向量未因本次格式复核变化。剩余 {summary['direct_source_yaml_prefix']} 份直贴信号待具体来源与风险治理。

<!-- PAISHU_META updated_at={stamp} last_verified_at={stamp} authority_scope=project source_hash=sha256:{digest(QUEUE)} freshness_status=current supersedes={OLD.name} superseded_by=none -->
"""
    return result, md


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.write and args.verify:
        parser.error("choose one mode")
    jpath = CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r03__20260929.json"
    mpath = CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r03__20260929.md"
    recorded = json.loads(jpath.read_text(encoding="utf-8"))["generated_at"] if args.verify and jpath.exists() else None
    result, md = build(recorded)
    payloads = ((jpath, json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"),
                (mpath, md))
    if args.write:
        for path, content in payloads:
            if path.exists() and path.read_text(encoding="utf-8") != content:
                raise ValueError("refuse overwrite: " + str(path))
        for path, content in payloads:
            if not path.exists():
                path.write_text(content, encoding="utf-8")
    if args.verify:
        for path, content in payloads:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise ValueError("current format audit drift: " + str(path))
    print(json.dumps({"summary": result["summary"], "json": str(jpath),
                      "markdown": str(mpath)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
