#!/usr/bin/env python3
"""Reconcile prior bounded evidence into the current 658-ID review queue.

This is a governance-only projection. Historical report paths and hashes are
evidence locators, never current formal-KB write prestates or semantic approval.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from build_review658_single_pass_queue import CATALOG, ROOT, digest, generate


BASE_NAME = "REVIEW658_SINGLE_PASS_TASK_QUEUE__20260928.json"
INPUT_NAMES = (
    "HEALTH_R23_FAMILY181_SOURCE_TRIAGE__r03__20260927.json",
    "HEALTH_R23_FAMILY181_BIBLIOGRAPHIC__r04__20260927.json",
    "HEALTH_R23_REMAINING115_SELECTION__20260927.json",
    "HEALTH_R23_FAMILY54_SELECTION__20260927.json",
    "HEALTH_R23_COVER38_FIRSTPARTY_SELECTION__20260927.json",
    "HEALTH_R23_U7_L12_SELECTION__20260927.json",
)


def load(name: str) -> dict:
    return json.loads((CATALOG / name).read_text(encoding="utf-8"))


def by_id(data: dict) -> dict[str, dict]:
    rows = data.get("rows", data.get("records"))
    result = {row["knowledge_id"]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError("duplicate knowledge_id in evidence")
    return result


def create(timestamp: str | None = None) -> tuple[dict, str]:
    old_path = CATALOG / BASE_NAME
    old = load(BASE_NAME)
    reconstructed, _ = generate(old["generated_at"])
    if reconstructed != old:
        raise ValueError("r01 queue or its current evidence has drifted")
    if digest(old_path) != "864aa814aa9eab11e4d34957a003da0f25a2eafb9283769866b06f2a33c75b18":
        raise ValueError("r01 queue SHA drift")

    layers = {name: by_id(load(name)) for name in INPUT_NAMES}
    family_source, family_biblio, remaining115, family54, cover38, u7l12 = (layers[name] for name in INPUT_NAMES)
    if len(family_source) != 181 or set(family_source) != set(family_biblio):
        raise ValueError("family181 lineage drift")
    if (len(remaining115), len(family54), len(cover38), len(u7l12)) != (115, 54, 38, 19):
        raise ValueError("bounded evidence population drift")

    current_ids = {record["knowledge_id"] for record in old["records"]}
    health_ids = {record["knowledge_id"] for record in old["records"] if record["partition"] == "health559"}
    if any(not set(layer) <= health_ids for layer in layers.values()):
        raise ValueError("evidence layer escapes health partition")
    outside_claim_union = {
        record["knowledge_id"] for record in old["records"]
        if record["partition"] == "health559" and not record["bounded_claim_or_scope_audit_recorded"]
    }
    if len(current_ids) != 658 or len(outside_claim_union) != 139:
        raise ValueError("r01 queue population drift")
    if not outside_claim_union <= set(family_source) or not outside_claim_union <= set(family_biblio):
        raise ValueError("the 139 are not completely represented in family181 evidence")
    if not outside_claim_union <= (set(remaining115) | set(family54) | set(cover38) | set(u7l12)):
        raise ValueError("the 139 lack a specific narrow audit layer")

    rows = []
    states = Counter()
    for prior in old["records"]:
        row = dict(prior)
        kid = row["knowledge_id"]
        if row["partition"] == "health559":
            triage = family_source.get(kid, {}).get("source_triage")
            bibliography = family_biblio.get(kid, {}).get("bibliographic_audit")
            layer_names = [
                label for name, label in (
                    (INPUT_NAMES[0], "family181_source_lineage"),
                    (INPUT_NAMES[1], "family181_bibliographic_lineage"),
                    (INPUT_NAMES[2], "remaining115_identity_triage"),
                    (INPUT_NAMES[3], "family54_adjudication"),
                    (INPUT_NAMES[4], "cover38_first_party_bibliography"),
                    (INPUT_NAMES[5], "u7_l12_local_recheck"),
                ) if kid in layers[name]
            ]
            identity_status = triage.get("identity_status") if isinstance(triage, dict) else None
            if identity_status:
                states[identity_status] += 1
            row["prior_evidence_layers"] = layer_names
            row["prior_identity_triage_status"] = identity_status
            row["prior_local_only_stop"] = bool(triage.get("audit_local_only_stop")) if isinstance(triage, dict) else False
            row["prior_bibliographic_audit_present"] = isinstance(bibliography, dict)
            row["claim_scope_selection_union_member"] = row.pop("bounded_claim_or_scope_audit_recorded")
            if kid in outside_claim_union:
                if row["prior_local_only_stop"] or row["source_access_mismatch_flagged_in_r17"]:
                    row["local_next_action"] = "local_privacy_and_access_resolution_before_any_body_or_external_use"
                elif identity_status in ("conflict", "unreadable"):
                    row["local_next_action"] = "resolve_source_identity_or_legibility_before_claim_review"
                elif kid == "KB-71-HEALTH-REPORT-047A28960710":
                    row["local_next_action"] = "reuse_existing_first_party_pdf_review_then_resolve_rights_currentness_owner_acceptance"
                else:
                    row["local_next_action"] = "reuse_prior_bibliography_then_review_claim_rights_currentness"
        else:
            row["claim_scope_selection_union_member"] = row.pop("bounded_claim_or_scope_audit_recorded")
            row["prior_evidence_layers"] = ["other99_bounded_claim_review"] if row["claim_scope_selection_union_member"] else ["other99_safety_hold_metadata_only"]
            row["prior_identity_triage_status"] = None
            row["prior_local_only_stop"] = row["access_tier"] != "internal"
            row["prior_bibliographic_audit_present"] = False
        rows.append(row)

    stamp = timestamp or datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    summary = dict(old["summary"])
    summary.pop("health_bounded")
    summary.pop("health_not_bounded")
    summary.update({
        "health_explicit_claim_scope_selection_union": 420,
        "health_outside_that_union": 139,
        "health_outside_union_in_family181_lineage": 139,
        "health_outside_union_in_remaining115_identity_triage": len(outside_claim_union & set(remaining115)),
        "health_outside_union_in_other_narrow_audits": len(outside_claim_union - set(remaining115)),
        "health_outside_union_without_any_narrow_lineage": 0,
        "remaining115_sensitive_stop_all_health": states["sensitive_stop"],
    })
    queue = {
        "schema_version": "paishu/review658-single-pass-task-queue-v2",
        "owner": "PAISHU",
        "authority_scope": "project-knowledge-governance",
        "generated_at": stamp,
        "business_date": stamp[:10],
        "mutation_authority": False,
        "supersedes": {"path": str(old_path.relative_to(ROOT)), "sha256": "sha256:" + digest(old_path)},
        "prestate": old["prestate"],
        "evidence_inputs": {name: "sha256:" + digest(CATALOG / name) for name in INPUT_NAMES},
        "summary": summary,
        "interpretation": [
            "The 139 are outside one explicit claim/scope selection union, not 139 untouched documents.",
            "All 139 have prior family181 source/bibliographic lineage; 96 belong to the remaining115 identity triage, the other 43 have another narrow audit layer.",
            "Historical evidence layers may carry stale MD paths or hashes; r17 and this queue alone provide current formal-MD prestates.",
            "Identity, bibliographic, and narrow representative-claim checks do not establish full-document current applicability, rights, privacy release, or owner acceptance.",
            "No status, access tier, SOURCE, formal KB, index, vector, database, Provider, Portable, Live, or Current mutation is authorized by this queue.",
        ],
        "records": rows,
    }
    report = f"""# 658 项 review 现行队列：既有证据层排重纠正 — {stamp[:10]}

- 知识库负责人：PAISHU；`mutation_authority=false`。本版取代[r01 完整队列]({BASE_NAME})的**审查覆盖解释**，不改其 658 个 ID、现行 MD/SOURCE 路径、真实指纹、正式状态或访问级别。r01 真 SHA：`{digest(old_path)}`。
- r17 前态真 SHA：`{old['prestate']['current_ledger_sha256']}`。健康区 **559**；原队列的 **420** 是“特定代表主张/适用范围选批并集”，其外 **139** 并非从未处理：**139/139** 已在家族 181 的来源谱系和书目记录中，**96** 在 115 项身份初筛内，其他 **43** 至少进入家族 54、首方书目 38 或 U7/L12 的窄审之一。不能再把 139 项当作零审查重新选批。
- 上述层次只处理了可核的来源身份、书目、版次线索或局部主张；不等于 139 项整文现时适用、转载权、隐私放行或 PAISHU 对现行版本的验收。该 139 中已有 AIA 2021 正式 v1.1 摘要及现存 PDF 的先前专审，亦不能再从零重复读成“缺全部原件”。
- 其他区维持 72 项有界代表主张审查、27 项安全排除。r17 的来源访问级别风险标记 1 项仍在；8 格复核日差异未裁定。可直接激活/新投影仍为 **0**；全库正式状态仍为 **93 active / 658 review / 12 deprecated**，活动向量 **80**。

## 下一动作按证据门而非“又选一批”

1. 对敏感停读、权限风险和归属冲突，先走本地限制与准确身份裁定；不外送原文、不凭文本相似继承结论。`prior_evidence_layers` 和 `prior_identity_triage_status` 在机器版逐 ID 标明既有工作，避免重复。
2. 对其余 review，复用已有书目/版次/局部主张证据，只补当前知识正文实际使用的命题、时点、适用范围和再用许可；旧 PDF 缺失与可得新版分开记录。
3. 状态与投影变更必须另以精确目标、现时 SHA、隐私/权利、负责人验收及平台权限收口；本次不自我授权。

<!-- PAISHU_META updated_at={stamp} last_verified_at={stamp} authority_scope=project source_hash={old['prestate']['current_ledger_sha256']} freshness_status=current supersedes={BASE_NAME} superseded_by=none -->
"""
    return queue, report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.write and args.verify:
        parser.error("choose one mode")
    suffix = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d")
    jpath = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__{suffix}.json"
    mpath = CATALOG / f"REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__{suffix}.md"
    recorded = json.loads(jpath.read_text(encoding="utf-8"))["generated_at"] if args.verify and jpath.exists() else None
    queue, report = create(recorded)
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
            if not path.exists() or path.read_text(encoding="utf-8") != payload:
                raise ValueError(f"r02 queue mismatch: {path}")
    print(json.dumps({"summary": queue["summary"], "json": str(jpath), "markdown": str(mpath)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
