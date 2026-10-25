#!/usr/bin/env python3
"""Freeze a no-write vector authorization plan for nine Phase-2 internal docs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"


def digest(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def build(root: Path, catalog: dict, activation: dict, current_manifest: dict,
          service_snapshot: dict, generated_at: str) -> dict:
    if not activation.get("ok") or activation.get("activated_documents") != 13:
        raise ValueError("phase2 activation receipt mismatch")
    if current_manifest.get("collection") != COLLECTION or current_manifest.get("document_count") != 43:
        raise ValueError("current vector manifest drift")
    if service_snapshot.get("status") != "ok" or service_snapshot.get("default_collection") != COLLECTION:
        raise ValueError("service snapshot mismatch")
    if service_snapshot.get("storage", {}).get("document_count") != 43:
        raise ValueError("live enabled document count drift")
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    targets = []
    excluded_confidential = []
    for knowledge_id in activation["knowledge_ids"]:
        row = documents[knowledge_id]
        if row["status"] != "active" or row["freshness_status"] != "current" or row["owner"] != "PAISHU":
            raise ValueError("target governance drift: " + knowledge_id)
        if row["access_tier"] == "confidential":
            excluded_confidential.append(knowledge_id)
            continue
        if row["access_tier"] != "internal":
            raise ValueError("unexpected access tier: " + knowledge_id)
        path = root / row["document_path"]
        file_hash = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
        targets.append({
            "knowledge_id": knowledge_id,
            "external_id": knowledge_id + ".md",
            "canonical_document": row["document_path"],
            "sha256": file_hash,
            "owner": "PAISHU",
            "access_tier": "internal",
            "status": "active",
            "freshness_status": "current",
            "source_ids": row["source_ids"],
        })
    targets.sort(key=lambda row: row["knowledge_id"])
    excluded_confidential.sort()
    if len(targets) != 9 or len(excluded_confidential) != 4:
        raise ValueError("access lane counts drift")
    current_external_ids = {row["projection_file"] for row in current_manifest["documents"]}
    if current_external_ids & {row["external_id"] for row in targets}:
        raise ValueError("target already present in current manifest")
    contract = {
        "operation": "upsert_and_enable_exact_new_documents_only",
        "expected_pre_enabled": 43,
        "expected_added": 9,
        "expected_post_enabled": 52,
        "allowed_collection": COLLECTION,
        "allowed_owner": "PAISHU",
        "allowed_access_tier": "internal",
        "forbidden": [
            "confidential document projection",
            "disable or delete any existing document",
            "collection rebuild or rename",
            "provider/model/dimension/schema change",
            "source knowledge or index mutation",
        ],
        "preconditions": [
            "fresh validated database backup",
            "service health ok and enabled count exactly 43",
            "all nine canonical SHA-256 values match",
        ],
        "acceptance": [
            "enabled count exactly 52",
            "nine targets present with owner PAISHU and access internal",
            "missing=0 extra=0 hash_mismatch=0 metadata_mismatch=0",
            "existing 43 remain enabled and unchanged",
            "exact and hybrid/semantic smoke tests pass with source_uri",
        ],
    }
    digest_payload = {
        "collection": COLLECTION,
        "service_snapshot": service_snapshot,
        "current_manifest_sha256": digest(current_manifest),
        "activation_receipt_sha256": digest(activation),
        "targets": targets,
        "excluded_confidential": excluded_confidential,
        "contract": contract,
    }
    return {
        "schema_version": "paishu/phase2-vector-authorization-plan-v1",
        "generated_at": generated_at,
        "collection": COLLECTION,
        "embedding_provider": "siliconflow",
        "embedding_model": "Qwen/Qwen3-Embedding-0.6B",
        "embedding_dimensions": 768,
        "owner": "PAISHU",
        "access_tier": "internal",
        "target_count": 9,
        "targets": targets,
        "excluded_confidential_count": 4,
        "excluded_confidential": excluded_confidential,
        "service_prestate": service_snapshot,
        "current_manifest_sha256": digest(current_manifest),
        "activation_receipt_sha256": digest(activation),
        "contract": contract,
        "plan_digest": digest(digest_payload),
        "mutation_authority": False,
        "provider_called": False,
        "vector_changed": False,
        "database_changed": False,
    }


def render(plan: dict) -> str:
    lines = [
        "# 第二阶段 9 份 Internal 知识向量授权计划",
        "",
        f"- 计划摘要：`{plan['plan_digest']}`",
        f"- 目标集合：`{plan['collection']}`",
        f"- Provider / 模型 / 维度：`{plan['embedding_provider']}` / `{plan['embedding_model']}` / `{plan['embedding_dimensions']}`",
        f"- 前态：已启用 {plan['contract']['expected_pre_enabled']} 份",
        f"- 精确新增：{plan['target_count']} 份 `internal`",
        f"- 预期后态：已启用 {plan['contract']['expected_post_enabled']} 份",
        f"- 明确排除：{plan['excluded_confidential_count']} 份 `confidential`",
        "- 当前状态：仅冻结计划；未调用 Provider、未写向量、未改数据库。",
        "",
        "## 精确目标",
        "",
        "| knowledge_id | external_id | SHA-256 |",
        "|---|---|---|",
    ]
    for row in plan["targets"]:
        lines.append(f"| {row['knowledge_id']} | {row['external_id']} | `{row['sha256']}` |")
    lines.extend([
        "",
        "## 硬边界",
        "",
        "只允许向目标集合新增并启用上述 9 份文档。禁止投影 confidential 文档，禁止禁用或删除既有 43 份，禁止重建集合，禁止修改 Provider、模型、维度、Schema、知识源正文或治理索引。",
        "",
        "<!-- PAISHU_META updated_at=" + plan["generated_at"] + " last_verified_at=" + plan["generated_at"] + " authority_scope=knowledge-vector-plan source_hash=" + plan["plan_digest"] + " freshness_status=current supersedes=none superseded_by=none -->",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    for key in ("root", "catalog", "activation", "current-manifest", "service-snapshot", "output-json", "output-md"):
        parser.add_argument("--" + key, required=True, type=Path)
    parser.add_argument("--generated-at", required=True)
    args = parser.parse_args()
    plan = build(
        args.root.resolve(),
        json.loads(args.catalog.read_text(encoding="utf-8")),
        json.loads(args.activation.read_text(encoding="utf-8")),
        json.loads(args.current_manifest.read_text(encoding="utf-8")),
        json.loads(args.service_snapshot.read_text(encoding="utf-8")),
        args.generated_at,
    )
    if args.output_json.exists() or args.output_md.exists():
        raise SystemExit("outputs must be new")
    args.output_json.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.output_md.write_text(render(plan), encoding="utf-8")
    print(json.dumps({"ok": True, "target_count": 9, "plan_digest": plan["plan_digest"], "vector_changed": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
