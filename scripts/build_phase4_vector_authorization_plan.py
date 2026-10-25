#!/usr/bin/env python3
"""Freeze the no-write Phase-4 vector authorization plan for nine internal docs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def digest(value: object) -> str:
    return digest_bytes(
        (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
    )


def build(root: Path, catalog: dict, owner_plan: dict, current_manifest: dict) -> tuple[dict, dict]:
    health = json.loads(subprocess.run(["paishu-kb", "health"], check=True, capture_output=True, text=True).stdout)
    if not (
        health.get("status") == "ok"
        and health.get("default_collection") == COLLECTION
        and health.get("embedding_provider") == "siliconflow"
        and health.get("embedding_model") == "Qwen/Qwen3-Embedding-0.6B"
        and health.get("embedding_dimensions") == 768
        and health.get("storage", {}).get("document_count") == 60
    ):
        raise ValueError("service prestate drift")
    if current_manifest.get("collection") != COLLECTION or current_manifest.get("document_count") != 60:
        raise ValueError("current manifest drift")
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    targets = []
    excluded_confidential = []
    for review in owner_plan["documents"]:
        if review["recommendation"] != "accept_active":
            continue
        row = documents[review["knowledge_id"]]
        if row["status"] != "active" or row["freshness_status"] != "current" or row["owner"] != "PAISHU":
            raise ValueError("local activation drift: " + review["knowledge_id"])
        if row["access_tier"] == "confidential":
            excluded_confidential.append(review["knowledge_id"])
            continue
        if row["access_tier"] != "internal":
            raise ValueError("access tier drift")
        path = root / row["document_path"]
        targets.append({
            "knowledge_id": row["knowledge_id"],
            "external_id": row["knowledge_id"] + ".md",
            "canonical_document": row["document_path"],
            "sha256": "sha256:" + digest_bytes(path.read_bytes()),
            "owner": "PAISHU",
            "access_tier": "internal",
            "status": "active",
            "freshness_status": "current",
            "source_ids": row["source_ids"],
        })
    targets.sort(key=lambda row: row["knowledge_id"])
    excluded_confidential.sort()
    if len(targets) != 9 or len(excluded_confidential) != 3:
        raise ValueError("phase4 vector access lanes drift")
    current_ids = {row["external_id"] for row in current_manifest["documents"]}
    if current_ids & {row["external_id"] for row in targets}:
        raise ValueError("a target is already in the current manifest")
    combined = list(current_manifest["documents"])
    for row in targets:
        combined.append({
            "external_id": row["external_id"],
            "knowledge_id": row["knowledge_id"],
            "canonical_document": row["canonical_document"],
            "sha256": row["sha256"],
            "status": "active",
            "access_tier": "internal",
        })
    combined.sort(key=lambda row: row["external_id"])
    if len(combined) != 69 or len({row["external_id"] for row in combined}) != 69:
        raise ValueError("combined manifest coverage drift")
    post_manifest = {
        "schema_version": "paishu/vector-audit-manifest-v1",
        "collection": COLLECTION,
        "owner": "PAISHU",
        "access_tier": "internal",
        "document_count": 69,
        "documents": combined,
    }
    post_manifest_bytes = (json.dumps(post_manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    contract = {
        "operation": "backup_then_upsert_and_enable_exact_new_documents_then_update_audit_manifest",
        "expected_pre_enabled": 60,
        "expected_added": 9,
        "expected_post_enabled": 69,
        "preconditions": [
            "fresh validated PostgreSQL CUSTOM backup",
            "pg_restore --list passes",
            "service health ok and enabled count exactly 60",
            "G10 60-document audit has zero findings",
            "all nine canonical SHA-256 values match",
            "all nine external IDs are absent from the database",
        ],
        "forbidden": [
            "confidential document projection",
            "disable or delete any existing document",
            "collection rebuild or rename",
            "provider/model/dimension/schema change",
            "source knowledge or governance index mutation",
            "Portable/Live/Current change",
        ],
        "acceptance": [
            "enabled count exactly 69",
            "nine targets present with owner PAISHU, access internal, status active and enabled true",
            "existing 60 remain enabled and unchanged",
            "audit manifest contains 69 unique external IDs, knowledge IDs and canonical paths",
            "G10 missing=0 changed=0 enabled_extras=0 unknown=0 and findings=0",
            "exact, hybrid and semantic retrieval pass without fallback and return source_uri",
        ],
    }
    plan_base = {
        "schema_version": "paishu/phase4-vector-authorization-plan-v1",
        "owner": "PAISHU",
        "collection": COLLECTION,
        "embedding_provider": "siliconflow",
        "embedding_model": "Qwen/Qwen3-Embedding-0.6B",
        "embedding_dimensions": 768,
        "access_tier": "internal",
        "target_count": 9,
        "targets": targets,
        "excluded_confidential": excluded_confidential,
        "service_prestate": health,
        "audit_manifest": {
            "path": "knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json",
            "pre_sha256": digest_bytes((root / "10_GOVERNANCE/vector-publish-current-manifest.json").read_bytes()),
            "post_sha256": digest_bytes(post_manifest_bytes),
            "pre_document_count": 60,
            "post_document_count": 69,
        },
        "contract": contract,
        "mutation_authority": False,
    }
    plan = dict(plan_base)
    plan["plan_digest"] = digest(plan_base)
    plan.update({"provider_called": False, "vector_changed": False, "database_changed": False})
    return plan, post_manifest


def render(plan: dict) -> str:
    lines = [
        "# 第四阶段 9 份 Internal 知识向量授权计划",
        "",
        f"- 计划摘要：`{plan['plan_digest']}`",
        f"- 目标集合：`{plan['collection']}`",
        f"- Provider / 模型 / 维度：`{plan['embedding_provider']}` / `{plan['embedding_model']}` / `{plan['embedding_dimensions']}`",
        "- 前态：enabled 60",
        "- 精确新增：9 份 internal",
        "- 预期后态：enabled 69",
        "- 明确排除：3 份 confidential",
        "- 当前权限：仅冻结计划；未调用 Provider、未写向量或数据库。",
        "",
        "| knowledge_id | external_id | SHA-256 |",
        "|---|---|---|",
    ]
    for row in plan["targets"]:
        lines.append(f"| {row['knowledge_id']} | {row['external_id']} | `{row['sha256']}` |")
    lines.extend(["", "禁止把 confidential 项混入当前 internal 集合；禁止禁用、删除或改写既有 60 份。", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--catalog", required=True, type=Path)
    parser.add_argument("--owner-plan", required=True, type=Path)
    parser.add_argument("--current-manifest", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    parser.add_argument("--post-manifest", required=True, type=Path)
    args = parser.parse_args()
    if args.output_json.exists() or args.output_md.exists() or args.post_manifest.exists():
        raise SystemExit("outputs must be new")
    plan, manifest = build(
        args.root.resolve(),
        json.loads(args.catalog.read_text(encoding="utf-8")),
        json.loads(args.owner_plan.read_text(encoding="utf-8")),
        json.loads(args.current_manifest.read_text(encoding="utf-8")),
    )
    args.output_json.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(plan), encoding="utf-8")
    args.post_manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "targets": 9, "plan_digest": plan["plan_digest"], "vector_changed": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
