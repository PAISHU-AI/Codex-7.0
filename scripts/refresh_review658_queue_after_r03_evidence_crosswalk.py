#!/usr/bin/env python3
"""Project historical review evidence onto the R03 review queue, without KB writes."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
INPUTS = {
    "FULL_CORPUS_DISPOSITION_LEDGER__r29__20260930.json": "47fe767a53753b1f45d03c70977e6f7bb08b53506138cff362ee69d51d574ec7",
    "REVIEW658_SINGLE_PASS_TASK_QUEUE__r14__20260930.json": "5227cf92107e433e988b5d5108479ca98f636b376e92b8381f8cf430743fd1fc",
    "REVIEW658_PRIOR_EVIDENCE_GAP_CROSSWALK__20260930.json": "17b5390e2144265be22d1e2360462677c9e6f6eb7b32becd42abfe4d80582367",
    "REVIEW658_PRIOR152_CURRENT_MD_BINDING__20260930.json": "d3a41d12288f4f7e3012d8b441659836aec0536afcc407347465cad5624ec927",
    "REVIEW658_TEMPORAL7_SOURCE_CLAIM_DISPOSITION__20260930.md": "6fb5e5e40d566ed652f8a27c8d204487557eb890a1882941075a24aca7ed5aa4",
}
QUEUE_NAME = "REVIEW658_SINGLE_PASS_TASK_QUEUE__r14__20260930.json"
JSON_OUT = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r15__20260930.json"
MD_OUT = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r15__20260930.md"


def sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def governed_path(relative: str, root: Path) -> Path:
    part = Path(relative)
    if part.is_absolute() or ".." in part.parts or not part.parts:
        raise ValueError(f"unsafe evidence path: {relative}")
    path = ROOT / part
    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"missing/out-of-scope evidence path: {relative}")
    return path


def indexed(records: list[dict], label: str) -> dict[str, dict]:
    result = {item["knowledge_id"]: item for item in records}
    if len(result) != len(records):
        raise ValueError(f"duplicate knowledge_id: {label}")
    return result


def cited_line(path: Path, number: int, knowledge_id: str, cache: dict[Path, list[str]]) -> None:
    lines = cache.setdefault(path, path.read_text(encoding="utf-8").splitlines())
    if not isinstance(number, int) or number < 1 or number > len(lines):
        raise ValueError(f"invalid report line: {path}:{number}")
    # Some older tables identify a row by its stable ID suffix or source filename.
    marker = knowledge_id.rsplit("-", 1)[-1].lower()
    window = "\n".join(lines[max(0, number - 2):min(len(lines), number + 2)]).lower()
    if marker not in window:
        raise ValueError(f"report line does not bind ID: {path}:{number} {knowledge_id}")


def build(generated_at: str) -> tuple[dict, str]:
    if not generated_at.startswith("2026-09-30T") or not generated_at.endswith("+08:00"):
        raise ValueError("generated_at must be an exact 2026-09-30 Asia/Shanghai timestamp")
    for name, expected in INPUTS.items():
        if sha256(CATALOG / name) != expected:
            raise ValueError(f"frozen input drift: {name}")
    old = json.loads((CATALOG / QUEUE_NAME).read_text(encoding="utf-8"))
    ledger = json.loads((CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r29__20260930.json").read_text(encoding="utf-8"))
    cross = json.loads((CATALOG / "REVIEW658_PRIOR_EVIDENCE_GAP_CROSSWALK__20260930.json").read_text(encoding="utf-8"))
    binding = json.loads((CATALOG / "REVIEW658_PRIOR152_CURRENT_MD_BINDING__20260930.json").read_text(encoding="utf-8"))
    old_by = indexed(old["records"], "r14")
    ledger_by = indexed(ledger["records"], "r29")
    cross_by = indexed(cross["records"], "crosswalk")
    binding_by = indexed(binding["records"], "current MD binding")
    review_ids = {key for key, row in ledger_by.items() if row["status"] == "review"}
    empty_ids = {key for key, row in old_by.items() if row["prior_evidence_layers"] == []}
    if (len(old_by), len(ledger_by), len(cross_by), len(binding_by)) != (658, 763, 159, 152):
        raise ValueError("population drift")
    if set(old_by) != review_ids or empty_ids != set(cross_by):
        raise ValueError("review or empty-layer ID set drift")
    if old["prestate"]["current_ledger_sha256"] != "sha256:" + INPUTS["FULL_CORPUS_DISPOSITION_LEDGER__r29__20260930.json"]:
        raise ValueError("r14 is not bound to r29")
    levels = Counter(item["evidence_level"] for item in cross_by.values())
    if levels != {"source_claim_audit": 152, "temporal_triage_only": 7}:
        raise ValueError("historical evidence level drift")
    if set(binding_by) != {key for key, item in cross_by.items() if item["evidence_level"] == "source_claim_audit"}:
        raise ValueError("152 binding set drift")

    report_cache: dict[Path, list[str]] = {}
    hash_cache: dict[Path, str] = {}
    rows = []
    bind_counts: Counter[str] = Counter()
    temporal_disposition = (CATALOG / "REVIEW658_TEMPORAL7_SOURCE_CLAIM_DISPOSITION__20260930.md").read_text(encoding="utf-8")
    for knowledge_id in sorted(old_by):
        previous = old_by[knowledge_id]
        current = ledger_by[knowledge_id]
        md = governed_path(previous["current_md"]["path"], ROOT / "knowledge-retrieval")
        md_sha = "sha256:" + hash_cache.setdefault(md, sha256(md))
        if md_sha != previous["current_md"]["sha256"] or md_sha != current["current_document_sha256"]:
            raise ValueError(f"current MD SHA drift: {knowledge_id}")
        row = copy.deepcopy(previous)
        if knowledge_id in cross_by:
            evidence = cross_by[knowledge_id]
            if evidence["current_md_sha256"] != md_sha:
                raise ValueError(f"crosswalk current MD SHA drift: {knowledge_id}")
            report = governed_path(evidence["report_path"], CATALOG)
            if "sha256:" + hash_cache.setdefault(report, sha256(report)) != evidence["report_sha256"]:
                raise ValueError(f"historical report SHA drift: {knowledge_id}")
            cited_line(report, evidence["report_line"], knowledge_id, report_cache)
            historical = {
                "level": evidence["evidence_level"],
                "historical_review_only": True,
                "current_version_full_document_acceptance": False,
                "report_path": evidence["report_path"],
                "report_sha256": evidence["report_sha256"],
                "report_line": evidence["report_line"],
                "current_md_sha256": md_sha,
            }
            if knowledge_id in binding_by:
                bound = binding_by[knowledge_id]
                if bound["current_md"] != {"path": previous["current_md"]["path"], "sha256": md_sha}:
                    raise ValueError(f"binding current MD drift: {knowledge_id}")
                relation = bound["binding"]
                if relation not in {"exact_current_md_hash_match", "historical_md_hash_mismatch"}:
                    raise ValueError(f"unexpected binding: {knowledge_id}")
                if (bound["historical_audit_md_sha256"] == md_sha) != (relation == "exact_current_md_hash_match"):
                    raise ValueError(f"incorrect historical MD relation: {knowledge_id}")
                for ref in bound["report_evidence"]:
                    path = governed_path(ref["path"], CATALOG)
                    if "sha256:" + hash_cache.setdefault(path, sha256(path)) != ref["sha256"]:
                        raise ValueError(f"binding report SHA drift: {knowledge_id}")
                    cited_line(path, ref["knowledge_id_line"], knowledge_id, report_cache)
                    md_line = ref["md_hash_line"]
                    if md_line is None and bound["binding_evidence_mode"] == "indirect":
                        continue
                    if not isinstance(md_line, int) or not 1 <= md_line <= len(report_cache[path]):
                        raise ValueError(f"binding MD hash line drift: {knowledge_id}")
                    historical_hash = bound["historical_audit_md_sha256"].removeprefix("sha256:")
                    if historical_hash not in report_cache[path][md_line - 1]:
                        raise ValueError(f"binding MD hash absent at reported line: {knowledge_id}")
                historical["md_binding"] = relation
                historical["historical_audit_md_sha256"] = bound["historical_audit_md_sha256"]
                historical["binding_evidence_mode"] = bound["binding_evidence_mode"]
                row["prior_evidence_layers"] = ["historical_source_claim_audit"]
                bind_counts[relation] += 1
            else:
                if knowledge_id not in temporal_disposition:
                    raise ValueError(f"temporal disposition omits ID: {knowledge_id}")
                historical["md_binding"] = "temporal_triage_only"
                historical["temporal7_disposition_path"] = (
                    "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/"
                    "REVIEW658_TEMPORAL7_SOURCE_CLAIM_DISPOSITION__20260930.md"
                )
                row["prior_evidence_layers"] = ["historical_temporal_triage", "temporal7_bounded_disposition"]
                bind_counts["temporal_triage_only"] += 1
            row["prior_bounded_evidence"] = historical
        if row["status"] != "review" or row["formal_activation"] != "not_ready" or row["external_projection"] != "not_ready":
            raise ValueError(f"review or activation state drift: {knowledge_id}")
        rows.append(row)
    if bind_counts != {"exact_current_md_hash_match": 145, "historical_md_hash_mismatch": 7, "temporal_triage_only": 7}:
        raise ValueError("binding classification drift")
    for before, after in zip(old["records"], rows):
        kept = {key: value for key, value in after.items() if key not in {"prior_evidence_layers", "prior_bounded_evidence"}}
        baseline = {key: value for key, value in before.items() if key != "prior_evidence_layers"}
        if kept != baseline:
            raise ValueError("non-evidence core field changed")

    result = copy.deepcopy(old)
    result.update({
        "schema_version": "paishu/review658-single-pass-task-queue-v15",
        "generated_at": generated_at,
        "supersedes": {"path": str((CATALOG / QUEUE_NAME).relative_to(ROOT)), "sha256": "sha256:" + INPUTS[QUEUE_NAME]},
        "evidence_inputs": {name: "sha256:" + value for name, value in INPUTS.items()},
        "records": rows,
    })
    result["summary"].update({
        "prior_evidence_layers_empty_before": 159,
        "prior_evidence_layers_empty_after": 0,
        "historical_source_claim_audit": 152,
        "historical_current_md_hash_match": 145,
        "historical_md_hash_mismatch": 7,
        "historical_temporal_triage": 7,
    })
    result["interpretation"] = old["interpretation"] + [
        "The 159 formerly empty historical-evidence layers now point to bounded reports; none is a first review or current-version whole-document acceptance.",
        "Of 152 source/claim audits, 145 bind the current MD bytes and 7 bind older MD revisions; 7 other IDs have temporal triage and a later bounded disposition.",
        "All 658 status, access, owner acceptance, current applicability, rights and next-action fields are unchanged; activation and external projection remain zero.",
    ]
    report = f"""# 658 项 review 队列 r15：R03 后历史证据排重导航

- 负责人 PAISHU；`mutation_authority=false`。现行全库台账 [r29](FULL_CORPUS_DISPOSITION_LEDGER__r29__20260930.json) SHA-256 `{INPUTS['FULL_CORPUS_DISPOSITION_LEDGER__r29__20260930.json']}`；旧 [r14 队列]({QUEUE_NAME}) SHA-256 `{INPUTS[QUEUE_NAME]}`。本版仅补历史证据定位，不修订正式知识。
- r14 空 `prior_evidence_layers` 的 159 个完整 ID 与 [排重交叉表](REVIEW658_PRIOR_EVIDENCE_GAP_CROSSWALK__20260930.json) 完全同集，159/159 现版 MD 指纹一致；152 项历史来源／主张专项中，145 项与现版 MD 同字节，7 项绑定旧版；另 7 项为时态分流，已另有 [有界处置](REVIEW658_TEMPORAL7_SOURCE_CLAIM_DISPOSITION__20260930.md)。机器版逐 ID 保留报告路径、真 SHA、行位和版本关系。
- 658/658 项的核心治理字段与 r14 相同；`prior_evidence_layers` 空值从 159 降到 0。正式状态仍 93 active／658 review／12 deprecated，激活就绪和外部投影就绪均 0，活动向量仍 80。历史审查只支持所列窄命题与排重，不是现版整文适用、权利、隐私或负责人接受的证明；旧版绑定的 7 项尤其不能继承整文结论。
- 新证据只能按完整 ID、现版 SHA、报告定位及权利／适用性边界定向重开。未改 r14、r29、交叉表、旧专项、正式 KB、SOURCE、四索引、数据库、向量或服务。

<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} last_verified_at={generated_at} authority_scope=project-knowledge-governance source_hash=sha256:{INPUTS[QUEUE_NAME]} freshness_status=current supersedes={QUEUE_NAME} superseded_by=none -->
"""
    return result, report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--generated-at", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    result, markdown = build(args.generated_at)
    payloads = (
        (JSON_OUT, json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"),
        (MD_OUT, markdown),
    )
    if args.apply:
        if any(path.exists() for path, _ in payloads):
            raise ValueError("candidate destination already exists")
        created = []
        try:
            for path, content in payloads:
                with path.open("x", encoding="utf-8") as stream:
                    created.append(path)
                    stream.write(content)
            for path, content in payloads:
                if path.read_text(encoding="utf-8") != content:
                    raise ValueError(f"candidate write mismatch: {path}")
        except Exception:
            for path in created:
                path.unlink()
            raise
    if args.verify:
        for path, content in payloads:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise ValueError(f"candidate drift: {path}")
    print(json.dumps({
        "mode": "apply" if args.apply else "verify" if args.verify else "dry-run",
        "records": len(result["records"]),
        "historical_evidence_bound": 159,
        "current_md_matches": 145,
        "historical_md_mismatches": 7,
        "temporal_triage": 7,
        "json_sha256": hashlib.sha256(payloads[0][1].encode("utf-8")).hexdigest(),
        "markdown_sha256": hashlib.sha256(payloads[1][1].encode("utf-8")).hexdigest(),
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
