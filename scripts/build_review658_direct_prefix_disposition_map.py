#!/usr/bin/env python3
"""Build one hash-bound, non-ready disposition map for current direct prefixes."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "knowledge-retrieval"
G = BASE / "10_GOVERNANCE/global-markdown-first-catalog"
DATE = "2026-09-29"
INPUT = {
    "FULL_LIBRARY_CLOSURE_CONTROL__20260929.md": "30a636af9a342a12ebfad7bc027c6e7efa6f38a165290282c276dfe24f274687",
    "FULL_CORPUS_DISPOSITION_LEDGER__r28__20260929.json": "a98fad313f78fbb8189a191ab14ac9dd2ca9a407a629d381b6cca2b0274f3694",
    "REVIEW658_SINGLE_PASS_TASK_QUEUE__r13__20260929.json": "40dc0089221229547216c271631929eeb834eb5d2f48d1f6e51324a3da08a942",
    "REVIEW658_CORE_FORMAT_AUDIT__r12__20260929.json": "dbebb0ec696f76c0c820794fa539b487a54abe85663e780e6400eda39cf0011d",
    "review658-semantic-triage/HEALTH49_REVIEW_RECEIPT__20260929.json": "3ecb14bfb9c8ef6907492c68b419618e3790e9f519d55d3ace816f322fa7b3c3",
    "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__r02__20260929.json": "4b0c850a3d9e8ffb4662bf339acdcc2cc24d71c5f9c14dc22a1b116edd2ed7c3",
    "review658-semantic-triage/HEALTH42_REVIEW_RECEIPT__20260929.json": "fe77dffb4990471b519504987464403c62d52bf4071e58d4b33a0375a9d4fa9e",
    "review658-health485-currentness/HEALTH24_DEDUP_EVIDENCE__20260929.json": "aab2f64a4c280883238984b70cb2728765cbbc11452d450d967367e3d783fd45",
    "review658-other-currentness/OTHER3_NATIVE_DISPOSITION__20260929.md": "200a32bc2902f8a43bb36b3947aabe8dffd9dcde49326beecc520bb82012484f",
    "review658-safety68/SAFETY68_INTEGRATED__20260929.md": "90cbcde2d809114f202bbacc87dc50d3193f1cdde7b2feca92126ad33443a279",
    "HEALTH_R23_REMAINING115_SELECTION__20260927.json": "788111b2834c191dc6998622656b18208494213a980e8787d81e88c547a00168",
    "HEALTH_R23_REMAINING115_A_IDENTITY_TRIAGE__20260927.md": "50be3736cb97096468a99b5a8fd70483e812962a0ad08faf1ba3b7eef461b29e",
    "HEALTH_R23_REMAINING115_B_IDENTITY_TRIAGE__20260927.md": "c494f7c625d1f559878610f8473717e3c62a2433f724e78aaa663c3fb779ea77",
    "HEALTH_R23_REMAINING115_C_IDENTITY_TRIAGE__20260927.md": "21eeac8e73f33c7359d5a657dcc6e8da6ff01b47352d377eeb4c51adcee9b2bc",
    "HEALTH_559_EVIDENCE_COVERAGE__r23__20260927.json": "91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed",
    "review658-semantic-triage/REVIEW658_PATTERN299_REDACTED_TRIAGE__r02__20260929.json": "5887f8d72a4707beeea73b832adf912a03c68aff156d37b91824ccd1cfd7d017",
    "review658-semantic-triage/REVIEW658_SAFE119_SEMANTIC_TRIAGE__r02__20260928.json": "2f70961ccdf45ae2a336960b4a976bd15137ea384dd250ba8e22e991c9d2a221",
    "review658-semantic-triage/REVIEW658_NATIVE7_TRIAGE__20260929.json": "579471d291e66fce948162ab4df59b6ac60515d969345cfbd851a3f2cfbfd2c6",
    "OTHER99_R08_OUTER27_TRIAGE__r02__20260927.json": "bc53cb33c55a959c3e500fa906e34152eebd0c6ba5de6fb8590448633c7dce56",
}
OUT_JSON = G / "REVIEW658_DIRECT_PREFIX_DISPOSITION_MAP__20260929.json"
OUT_MD = G / "REVIEW658_DIRECT_PREFIX_DISPOSITION_MAP__20260929.md"
PROTECTED = [
    ".paishu-knowledge-root.json",
    "10_GOVERNANCE/global-markdown-first-catalog/catalog.json",
    "10_GOVERNANCE/global-markdown-first-catalog/KNOWLEDGE_INDEX.md",
    "10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md",
    "10_GOVERNANCE/global-markdown-first-catalog/VERSION_INDEX.md",
    "10_GOVERNANCE/global-markdown-first-catalog/TAG_INDEX.md",
]


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def sha(path: Path) -> str:
    require(path.is_file() and not path.is_symlink(), "missing_or_symlink:" + str(path))
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def read_json(rel: str) -> dict:
    return json.loads((G / rel).read_text(encoding="utf-8"))


def pointer(rel: str, role: str) -> dict:
    return {"path": "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/" + rel,
            "sha256": "sha256:" + INPUT[rel], "role": role}


def current_business_time() -> datetime:
    return datetime.now(ZoneInfo("Asia/Shanghai"))


def build(stamp: str, allow_control_navigation_change: bool = False) -> tuple[bytes, bytes, dict]:
    saved_at = datetime.fromisoformat(stamp)
    require(saved_at.tzinfo is not None and saved_at.utcoffset() is not None and
            saved_at.astimezone(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_invalid")
    if not allow_control_navigation_change:
        require(current_business_time().date().isoformat() == DATE,
                "business_date_invalid")
    for rel, expected in INPUT.items():
        if allow_control_navigation_change and rel == "FULL_LIBRARY_CLOSURE_CONTROL__20260929.md":
            continue
        require(sha(G / rel) == expected, "input_drift:" + rel)
    queue = {r["knowledge_id"]: r for r in read_json(
        "REVIEW658_SINGLE_PASS_TASK_QUEUE__r13__20260929.json")["records"]}
    fmt = {r["knowledge_id"]: r for r in read_json(
        "REVIEW658_CORE_FORMAT_AUDIT__r12__20260929.json")["records"]}
    ledger = {r["knowledge_id"]: r for r in read_json(
        "FULL_CORPUS_DISPOSITION_LEDGER__r28__20260929.json")["records"]}
    ids = sorted(k for k, r in fmt.items() if r["format_signal"] ==
                 "direct_source_yaml_prefix")
    require(len(ids) == len(set(ids)) == 201 and all(k in queue and k in ledger for k in ids),
            "201_population_drift")
    receipt_names = (
        "review658-semantic-triage/HEALTH49_REVIEW_RECEIPT__20260929.json",
        "review658-semantic-triage/HEALTH60_REVIEW_RECEIPT__r02__20260929.json",
        "review658-semantic-triage/HEALTH42_REVIEW_RECEIPT__20260929.json",
    )
    receipts = [read_json(name) for name in receipt_names]
    holds: dict[str, tuple[str, dict]] = {}
    for name, receipt in zip(receipt_names, receipts):
        for row in receipt["records"]:
            if row["decision"] == "hold":
                require(row["knowledge_id"] not in holds, "duplicate_batch_hold")
                holds[row["knowledge_id"]] = (name, row)
    rights = {"KB-71-HEALTH-REPORT-63B72A2B83D6": receipt_names[1]}
    rights.update({kid: receipt_names[2] for kid in receipts[2]["read_stop_exclusions"]})
    prior24_name = "review658-health485-currentness/HEALTH24_DEDUP_EVIDENCE__20260929.json"
    prior24 = {r["knowledge_id"]: r for r in read_json(prior24_name)["records"]}
    coverage_name = "HEALTH_559_EVIDENCE_COVERAGE__r23__20260927.json"
    coverage = {r["knowledge_id"] for r in read_json(coverage_name)["records"]}
    triage_names = {
        "prior_pattern299": "review658-semantic-triage/REVIEW658_PATTERN299_REDACTED_TRIAGE__r02__20260929.json",
        "prior_safe119": "review658-semantic-triage/REVIEW658_SAFE119_SEMANTIC_TRIAGE__r02__20260928.json",
        "prior_native7": "review658-semantic-triage/REVIEW658_NATIVE7_TRIAGE__20260929.json",
        "prior_other99": "OTHER99_R08_OUTER27_TRIAGE__r02__20260927.json",
    }
    triage_text = {tag: (G / name).read_text(encoding="utf-8")
                   for tag, name in triage_names.items()}
    other_name = "review658-other-currentness/OTHER3_NATIVE_DISPOSITION__20260929.md"
    safety_name = "review658-safety68/SAFETY68_INTEGRATED__20260929.md"
    identity_names = [
        "HEALTH_R23_REMAINING115_A_IDENTITY_TRIAGE__20260927.md",
        "HEALTH_R23_REMAINING115_B_IDENTITY_TRIAGE__20260927.md",
        "HEALTH_R23_REMAINING115_C_IDENTITY_TRIAGE__20260927.md",
    ]
    evidence_text = {name: (G / name).read_text(encoding="utf-8")
                     for name in (other_name, safety_name, *identity_names)}
    protected = {rel: "sha256:" + sha(BASE / rel) for rel in PROTECTED}
    catalog = json.loads((G / "catalog.json").read_text(encoding="utf-8"))
    require(len(catalog["sources"]) == 853 and len(catalog["versions"]) == 1186,
            "protected_tree_population_drift")
    def tree_digest(rows: list[dict], field: str) -> str:
        item_hashes = [(row["asset_path"] + "/" + row[field],
                        sha(BASE / row["asset_path"] / row[field])) for row in rows]
        require(len(item_hashes) == len({path for path, _ in item_hashes}),
                "duplicate_protected_path")
        material = "".join(path + "\0" + value + "\n"
                           for path, value in sorted(item_hashes)).encode("utf-8")
        return "sha256:" + hashlib.sha256(material).hexdigest()
    protected_source_tree = tree_digest(catalog["sources"], "relative_path")
    protected_knowledge_tree = tree_digest(catalog["versions"], "file")
    records = []
    counts: Counter[str] = Counter()
    for kid in ids:
        q, f, l = queue[kid], fmt[kid], ledger[kid]
        full_path = q["current_md"]["path"]
        require(full_path.startswith("knowledge-retrieval/") and
                full_path.removeprefix("knowledge-retrieval/") == l["current_document_path"] and
                q["current_md"]["sha256"] == f["current_md_sha256"] ==
                l["current_document_sha256"] and
                sha(ROOT / full_path) == q["current_md"]["sha256"].removeprefix("sha256:") and
                q["status"] == "review" and q["access_tier"] == "internal",
                "current_md_or_governance_drift:" + kid)
        tags = ["direct_source_yaml_prefix", "review_internal"]
        refs = [pointer("REVIEW658_SINGLE_PASS_TASK_QUEUE__r13__20260929.json", "current_queue"),
                pointer("REVIEW658_CORE_FORMAT_AUDIT__r12__20260929.json", "format_signal")]
        if kid in rights:
            tags.append("source_distribution_rights_stop")
            refs.append(pointer(rights[kid], "read_stop_receipt"))
        if kid in holds:
            name, _ = holds[kid]
            tags.append("prior_batch_hold:" + name.split("/")[-1].split("_")[0])
            refs.append(pointer(name, "prior_batch_hold"))
        if q["current_third_party_insert_flagged"]:
            tags.append("third_party_insert_flagged")
            if kid in evidence_text[safety_name]:
                refs.append(pointer(safety_name, "third_party_risk_audit"))
        if kid in prior24:
            tags.append("prior24_bounded_review")
            refs.append(pointer(prior24_name, "prior24_exact_id"))
        if kid in coverage:
            tags.append("historical_health559_coverage")
            refs.append(pointer(coverage_name, "historical_health559_coverage"))
        for tag, name in triage_names.items():
            if kid in triage_text[tag]:
                tags.append(tag + "_mentioned")
                refs.append(pointer(name, tag + "_mentioned"))
        if q["partition"] == "other99" and kid in evidence_text[other_name]:
            tags.append("other99_bounded_noop")
            refs.append(pointer(other_name, "other99_exact_id"))
        if q["prior_evidence_layers"]:
            tags.extend("prior_layer:" + value for value in q["prior_evidence_layers"])
            selection = "HEALTH_R23_REMAINING115_SELECTION__20260927.json"
            if kid in (G / selection).read_text(encoding="utf-8"):
                refs.append(pointer(selection, "prior_identity_selection"))
            for name in identity_names:
                if kid in evidence_text[name]:
                    refs.append(pointer(name, "prior_identity_entry"))
        if kid in rights:
            primary = "rights_stop"
            next_evidence = "source_owner_permission_and_distribution_scope"
        elif kid in holds:
            primary = "prior_batch_hold"
            next_evidence = "resolve_receipt_specific_gap_then_original_version_rights_and_currentness"
        elif q["current_third_party_insert_flagged"]:
            primary = "third_party_insert"
            next_evidence = "isolate_insert_then_verify_original_version_and_reuse_rights"
        elif kid in prior24:
            primary = "prior24_bounded_evidence"
            next_evidence = "review_prior_exact_id_findings_and_obtain_missing_original_or_owner_decision"
        elif q["partition"] == "other99" or q["prior_evidence_layers"] and q[
                "local_next_action"] != "resolve_source_identity_or_legibility_before_claim_review":
            primary = "other_bounded_evidence"
            next_evidence = "resolve_prior_scope_and_underlying_source_rights_currentness"
        elif q["local_next_action"] == "resolve_source_identity_or_legibility_before_claim_review":
            primary = "identity_legibility"
            next_evidence = "first_party_original_identity_and_legible_version"
        else:
            primary = "genuine_unresolved"
            next_evidence = "new_independent_source_and_owner_bounded_review"
        counts[primary] += 1
        # One pointer per path; every pointer is checked against a real byte hash above.
        refs = list({ref["path"]: ref for ref in refs}.values())
        records.append({
            "knowledge_id": kid, "current_md_path": full_path,
            "current_md_sha256": q["current_md"]["sha256"],
            "status": q["status"], "access_tier": q["access_tier"],
            "primary_disposition": primary, "evidence_tags": sorted(set(tags)),
            "evidence_pointers": refs,
            "evidence_gap": "whole_document_original_version_rights_privacy_currentness_owner_acceptance_unverified",
            "next_evidence_needed": next_evidence,
            "activation_ready": False, "mutation_authority": False,
        })
    require(sum(counts.values()) == len(records) == 201 and
            len({r["knowledge_id"] for r in records}) == 201,
            "classification_coverage_drift")
    payload = {
        "schema_version": "paishu/review658-direct-prefix-disposition-map-v1",
        "owner": "PAISHU", "authority_scope": "project-knowledge-governance",
        "generated_at": stamp, "business_date": DATE,
        "supersedes": None,
        "derived_from": [pointer(name, "frozen_input") for name in INPUT],
        "mutation_authority": False, "activation_ready": False,
        "target_count": 201, "summary": dict(sorted(counts.items())),
        "protected_bytes": protected,
        "protected_source_tree": {"files": 853, "digest": protected_source_tree},
        "protected_knowledge_tree": {"files": 1186, "digest": protected_knowledge_tree},
        "interpretation": "Format prefix is a triage signal, not proof of invalidity, infringement, or readiness.",
        "records": records,
    }
    json_bytes = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    lines = ["# REVIEW658 当前 201 项直贴前缀非就绪处置图", "",
             f"- 生成时间：{stamp}；负责人：PAISHU；正式知识、来源与索引均未修改。",
             "- 本图是首次同类处置导航，`supersedes=null`；保留 r28/r13/格式 r12 的各自权威用途。",
             f"- JSON 真 SHA-256：`sha256:{hashlib.sha256(json_bytes).hexdigest()}`；完整 201 行和逐项证据指针见同名 JSON。", "",
             "| 互斥处置 | 项数 | 下一项安全动作 |",
             "| --- | ---: | --- |"]
    actions = {
        "rights_stop": "先厘清来源分发许可；保持停读",
        "prior_batch_hold": "只针对既有收据缺口补新证据",
        "third_party_insert": "隔离插页并核原发版本及权利",
        "prior24_bounded_evidence": "复用既有逐ID专项结论",
        "other_bounded_evidence": "核先前有界证据的适用范围",
        "identity_legibility": "取得一方原件身份及可读版本",
        "genuine_unresolved": "新增独立来源后再启动定向复核",
    }
    for key in actions:
        lines.append(f"| {key} | {counts[key]} | {actions[key]} |")
    lines += ["", "- 每项均 `review/internal`、`activation_ready=false`；重叠风险保留在 `evidence_tags`。直贴格式不等于失效、侵权或整文通过。",
              "- 限用四项仅引用旧收据的最小风险标记；未扩读来源正文。旧 `78828578DD37` 不在此 201 项。",
              "- 只有新原件、权利、隐私、现时适用或负责人明确决定可改变对应 hold；不得以重复格式审计激活。", "",
              f"<!-- PAISHU_META created_at={stamp} updated_at={stamp} last_verified_at={stamp} "
              f"authority_scope=project-knowledge-governance source_hash=sha256:{hashlib.sha256(json_bytes).hexdigest()} "
              "freshness_status=current supersedes=none superseded_by=none -->", ""]
    return json_bytes, "\n".join(lines).encode("utf-8"), payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    require(not (args.write and args.verify), "mode_conflict")
    stamp = (json.loads(OUT_JSON.read_text(encoding="utf-8"))["generated_at"]
             if args.verify and OUT_JSON.exists() else
             current_business_time().isoformat(timespec="seconds"))
    json_bytes, md_bytes, payload = build(stamp, args.verify)
    if args.verify:
        require(OUT_JSON.read_bytes() == json_bytes and OUT_MD.read_bytes() == md_bytes,
                "output_byte_drift")
    elif args.write:
        require(not OUT_JSON.exists() and not OUT_MD.exists(), "output_exists")
        with OUT_JSON.open("xb") as stream:
            stream.write(json_bytes)
        with OUT_MD.open("xb") as stream:
            stream.write(md_bytes)
    print(json.dumps({"ok": True, "mode": "verify" if args.verify else
                      "write" if args.write else "dry_run",
                      "target_count": payload["target_count"],
                      "summary": payload["summary"],
                      "json_sha256": "sha256:" + hashlib.sha256(json_bytes).hexdigest(),
                      "md_sha256": "sha256:" + hashlib.sha256(md_bytes).hexdigest()},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        raise SystemExit(1)
