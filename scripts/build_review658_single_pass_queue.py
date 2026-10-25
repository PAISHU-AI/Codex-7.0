#!/usr/bin/env python3
"""Build a complete, read-only execution queue from the current KB ledger.

This deliberately verifies local bytes, not source identity, rights, or current
applicability. It never changes formal knowledge, source, status, or projection.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
LEDGER = CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r17__20260928.json"
MATRIX = CATALOG / "REVIEW658_UNIFIED_CLOSURE_MATRIX__20260927.json"
SOURCE_INDEX = CATALOG / "SOURCE_INDEX.md"
HEALTH = CATALOG / "HEALTH_559_EVIDENCE_COVERAGE__r23__20260927.json"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def checked_knowledge_file(relative: str) -> Path:
    member = Path(relative)
    if member.is_absolute() or not member.parts or member.parts[0] != "knowledge-retrieval" or ".." in member.parts:
        raise ValueError(f"unsafe knowledge path: {relative}")
    path = ROOT / member
    if not path.is_file() or not path.resolve().is_relative_to((ROOT / "knowledge-retrieval").resolve()):
        raise ValueError(f"missing/out-of-root knowledge file: {relative}")
    if any(part.is_symlink() for part in (path, *path.parents[: len(member.parts) - 1])):
        raise ValueError(f"symlink in knowledge path: {relative}")
    return path


def load(name: str) -> dict:
    return json.loads((CATALOG / name).read_text(encoding="utf-8"))


def ids_from(name: str, field: str = "items") -> set[str]:
    data = load(name)
    if field == "groups":
        return {kid for group in data[field] for kid in group["knowledge_ids"]}
    if field == "knowledge_ids":
        return set(data[field])
    return {item["knowledge_id"] for item in data[field]}


def source_rows() -> dict[tuple[str, str], dict]:
    rows = {}
    for line in SOURCE_INDEX.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("| ---") or "global_source_key" in line:
            continue
        parts = [part.strip() for part in line.strip("|").split("|")]
        if len(parts) != 8:
            raise ValueError(f"SOURCE_INDEX malformed row: {line[:100]}")
        _, asset, source_id, relative, sha, source_date, access, status = parts
        key = (asset, source_id)
        if key in rows:
            raise ValueError(f"duplicate SOURCE key: {key}")
        rows[key] = {
            "path": f"knowledge-retrieval/{asset}/{relative}",
            "sha256": sha.removeprefix("sha256:"),
            "access_tier": access,
            "source_date": source_date,
            "status": status,
        }
    return rows


def generate(generated_at: str | None = None) -> tuple[dict, str]:
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
    current = {r["knowledge_id"]: r for r in ledger["records"] if r["status"] == "review"}
    prior = {r["knowledge_id"]: r for r in matrix["records"]}
    if len(current) != 658 or set(current) != set(prior) or len(prior) != 658:
        raise ValueError("658-ID membership drift; no queue written")
    if len(ledger["records"]) != 763:
        raise ValueError("current-ledger population drift")

    health_data = json.loads(HEALTH.read_text(encoding="utf-8"))
    health_ids = {r["knowledge_id"] for r in health_data["records"]}
    health_bounded = set(health_data["next_selection_baseline"]["exclude_bounded_audit_ids"])
    health_bounded |= ids_from("HEALTH8_PDF_VERSION_SELECTION__20260928.json")
    health_bounded |= ids_from("HEALTH_R24_SHORT12_SELECTION__20260928.json", "knowledge_ids")
    health_bounded |= ids_from("HEALTH_R25_DUPLICATE_TRANSCRIPTION_SELECTION__20260928.json", "groups")
    other_bounded = (
        ids_from("OTHER99_OUTER27_SUBSTANTIVE_SELECTION__20260928.json")
        | ids_from("OTHER72_NEXT36_SELECTION__20260928.json")
        | ids_from("OTHER72_REMAIN36_SELECTION__r02__20260928.json")
    )
    other_excluded = {
        item["knowledge_id"]
        for item in load("OTHER72_REMAIN36_SELECTION__r02__20260928.json")["exclusions"]
    }
    if len(health_ids) != 559 or len(health_bounded) != 420 or len(other_bounded) != 72:
        raise ValueError("bounded-audit population drift")
    if len(other_excluded) != 27 or other_bounded & other_excluded:
        raise ValueError("OTHER99 selection/exclusion overlap")
    if health_ids | other_bounded | other_excluded != set(current):
        raise ValueError("partition coverage drift")

    sources = source_rows()
    source_hash_cache = {}
    records = []
    counts = Counter()
    source_access_differences = []
    source_access_flagged = []
    for kid in sorted(current):
        row = current[kid]
        historical = prior[kid]
        rel_doc = "knowledge-retrieval/" + row["current_document_path"]
        doc = checked_knowledge_file(rel_doc)
        current_sha = row["current_document_sha256"].removeprefix("sha256:")
        if not doc.is_file() or digest(doc) != current_sha:
            raise ValueError(f"current MD hash mismatch: {kid}")
        # Byte integrity is sufficient here. Do not decode review bodies in
        # this queue builder; privacy/sensitivity holds may be metadata-only.
        asset = row["current_document_path"].split("/10_知识文档_KB/", 1)[0]
        linked_sources = []
        if row["flags"]["source_access_mismatch"]:
            source_access_flagged.append(kid)
        for sid in row["source_ids"]:
            entry = sources.get((asset, sid))
            if entry is None:
                raise ValueError(f"current SOURCE link missing: {kid} {sid}")
            spath = checked_knowledge_file(entry["path"])
            if not spath.is_file():
                raise ValueError(f"registered SOURCE missing: {kid} {sid}")
            if entry["path"] not in source_hash_cache:
                source_hash_cache[entry["path"]] = digest(spath)
            actual = source_hash_cache[entry["path"]]
            if actual != entry["sha256"]:
                raise ValueError(f"registered SOURCE hash mismatch: {kid} {sid}")
            linked_sources.append({"source_id": sid, **entry, "byte_match": True})
            if entry["access_tier"] != row["access_tier"]:
                source_access_differences.append(kid)

        if kid in health_ids:
            partition = "health559"
            bounded = kid in health_bounded
            local_next = "representative_claim_and_source_scope_review" if not bounded else "whole_document_current_applicability_and_rights_review"
        elif kid in other_bounded:
            partition = "other99"
            bounded = True
            local_next = "whole_document_current_applicability_and_rights_review"
        else:
            partition = "other99"
            bounded = False
            local_next = "confidential_or_sensitive_local_review" if row["access_tier"] != "internal" else "multimodal_privacy_and_rights_review"
        if row["access_tier"] == "confidential":
            local_next = "confidential_local_review_only"
        if row["access_tier"] == "public":
            local_next = "sensitive_personal_memory_hold_review"

        records.append({
            "knowledge_id": kid,
            "partition": partition,
            "disposition": row["disposition"],
            "access_tier": row["access_tier"],
            "status": "review",
            "current_md": {"path": rel_doc, "sha256": "sha256:" + current_sha, "byte_match": True},
            "registered_sources": linked_sources,
            "source_access_mismatch_flagged_in_r17": kid in source_access_flagged,
            "source_access_mismatch_in_current_source_index": kid in source_access_differences,
            "bounded_claim_or_scope_audit_recorded": bounded,
            "historical_matrix_blocker_codes": historical["blocker_codes"],
            "historical_matrix_evidence_only": True,
            "local_next_action": local_next,
            "whole_document_current_applicability": "not_accepted",
            "reuse_rights": "not_confirmed",
            "owner_acceptance_of_current_version": "not_recorded",
            "formal_activation": "not_ready",
            "external_projection": "not_ready",
        })
        counts[(partition, "bounded" if bounded else "not_bounded")] += 1

    timestamp = generated_at or datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="minutes")
    business_date = timestamp[:10]
    queue = {
        "schema_version": "paishu/review658-single-pass-task-queue-v1",
        "owner": "PAISHU",
        "authority_scope": "project-knowledge-governance",
        "business_date": business_date,
        "generated_at": timestamp,
        "mutation_authority": False,
        "prestate": {
            "current_ledger": str(LEDGER.relative_to(ROOT)),
            "current_ledger_sha256": "sha256:" + digest(LEDGER),
            "historical_matrix": str(MATRIX.relative_to(ROOT)),
            "historical_matrix_sha256": "sha256:" + digest(MATRIX),
            "current_source_index": str(SOURCE_INDEX.relative_to(ROOT)),
            "current_source_index_sha256": "sha256:" + digest(SOURCE_INDEX),
        },
        "summary": {
            "review_ids": len(records),
            "health": len(health_ids),
            "other": len(other_bounded | other_excluded),
            "health_bounded": counts[("health559", "bounded")],
            "health_not_bounded": counts[("health559", "not_bounded")],
            "other_bounded": counts[("other99", "bounded")],
            "other_safety_excluded": counts[("other99", "not_bounded")],
            "current_md_hash_matched": len(records),
            "registered_source_links_hash_matched": sum(len(r["registered_sources"]) for r in records),
            "unique_registered_source_files_hash_matched": len(source_hash_cache),
            "r17_source_access_mismatch_flag_ids": sorted(set(source_access_flagged)),
            "current_source_index_access_mismatch_ids": sorted(set(source_access_differences)),
            "formal_activation_ready": 0,
            "external_projection_ready": 0,
        },
        "interpretation": [
            "The queue is exhaustive for r17 review IDs, not a declaration that all 658 documents were substantively verified.",
            "Current MD and registered SOURCE byte matches do not establish missing historical original PDF identity or edition.",
            "Bounded prior claim checks do not establish full-document current applicability, redistribution rights, privacy clearance, or PAISHU acceptance.",
            "No formal KB, SOURCE, access tier, status, database, vector, Provider, Portable, Live, or Current mutation is authorized by this queue.",
        ],
        "records": records,
    }
    report = f"""# 658 项 review 一次性完整任务队列 — {business_date}

- 负责人：PAISHU；状态：`mutation_authority=false`；当前前态：`{queue['prestate']['current_ledger_sha256']}`。
- 当前 r17 的 **658/658** 个 review 完整 ID 已逐一入列，零重复；现行正式 MD **658/658** 实算 SHA 相符，登记 SOURCE 关联 **{queue['summary']['registered_source_links_hash_matched']}** 次、去重文件 **{len(source_hash_cache)}** 份实算 SHA 相符。
- 健康区 **559**：既有有界核查 **{counts[('health559', 'bounded')]}**、尚未进入有界选批 **{counts[('health559', 'not_bounded')]}**。其他区 **99**：有界代表主张审查 **{counts[('other99', 'bounded')]}**、安全排除/待专门处理 **{counts[('other99', 'not_bounded')]}**。
- r17 保留来源访问级别差异标记 **{len(set(source_access_flagged))}** 项；本次仅对现行 SOURCE_INDEX 表层字段直比，发现 **{len(set(source_access_differences))}** 项。两口径不同，标记项仍待来源级裁定。可直接正式激活 **0**；可直接向量或外发 **0**。现有 93 active、12 deprecated 与 80 向量文档未改。

## 同一队列内的执行顺序

1. **已完成的机械门**：固定 r17 当前路径，逐条核对 UTF-8 正式 MD 与现行 SOURCE_INDEX 的真实登记来源字节；旧矩阵只保留历史阻碍说明，绝不当当前写入前态。
2. **内容与权利门**：对未有界审查的 139 个健康 ID 和安全排除的 27 个其他 ID 按保密/隐私范围处理；对已有有界审查的 492 个 ID，不重复记作首次审查，继续补齐整文现时适用性、来源版次及再用权利。历史原 PDF 缺失与当前新来源可得分别记录；现有转写的真 SHA 不证明原 PDF 同版。
3. **正式接受门**：只有具体当前版本的来源、逐项事实/适用范围、权利、隐私及 PAISHU 责任人验收齐备，才建立绑定 ID、路径、SHA 和排除项的状态变更计划。复核日到期只表示待复核。
4. **投影门**：只有正式状态与访问级别许可、精确发布目标/前态、备份及平台权限均满足，才单独考虑向量或外部发布；confidential 保持本地。

## 不能由本次机械批处理自动消除的最小阻碍

- 658 项均缺当前版本整文现时适用性与 PAISHU 对该版本的正式验收；代表主张级有界审查不能替代它们。
- 第三方资料的原件身份/版次、转载或 Provider 使用权、隐私边界需要逐来源证据；当前登记 SOURCE 可能是历史转写，不能反推已删除的原 PDF。
- 8 个本地复核日差异尚无确认排期；1 个来源访问级别差异仍待裁定。不能静默取较新日期或更宽访问级别。
- 任何状态、访问级别、数据库、向量、Provider、Portable、Live 或 Current 写入都须新的精确前态与适用的授权/平台权限；本队列不自我授权。

机器版 `REVIEW658_SINGLE_PASS_TASK_QUEUE__{business_date.replace('-', '')}.json` 按完整 `knowledge_id` 列出全部 658 个当前 MD/来源路径与真实指纹、历史有界核查、下一动作及未通过的门。

<!-- PAISHU_META updated_at={timestamp} last_verified_at={timestamp} authority_scope=project source_hash={queue['prestate']['current_ledger_sha256']} freshness_status=current supersedes=none superseded_by=none -->
"""
    return queue, report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.write and args.verify:
        parser.error("choose one mode")
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d")
    existing = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__{stamp}.json"
    prior_timestamp = json.loads(existing.read_text(encoding="utf-8"))["generated_at"] if args.verify and existing.is_file() else None
    queue, report = generate(prior_timestamp)
    stamp = queue["business_date"].replace("-", "")
    jpath = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__{stamp}.json"
    mpath = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__{stamp}.md"
    payloads = ((jpath, json.dumps(queue, ensure_ascii=False, indent=2, sort_keys=True) + "\n"), (mpath, report))
    if args.write:
        for path, payload in payloads:
            if path.exists() and path.read_text(encoding="utf-8") != payload:
                raise ValueError(f"refuse overwrite: {path}")
        for path, payload in payloads:
            if not path.exists():
                path.write_text(payload, encoding="utf-8")
    if args.verify:
        for path, payload in payloads:
            if not path.is_file() or path.read_text(encoding="utf-8") != payload:
                raise ValueError(f"queue validation mismatch: {path}")
    print(json.dumps({"summary": queue["summary"], "json": str(jpath), "markdown": str(mpath)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
