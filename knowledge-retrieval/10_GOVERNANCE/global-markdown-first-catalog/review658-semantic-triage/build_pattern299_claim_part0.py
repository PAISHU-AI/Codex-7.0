#!/usr/bin/env python3
"""Build the Primary-owned finite-claim/hold partition without source leakage."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


EVIDENCE = Path(__file__).resolve().parent
CATALOG = EVIDENCE.parent
ROOT = EVIDENCE.parents[3]
RISK = EVIDENCE / "REVIEW658_PATTERN299_REDACTED_TRIAGE__r02__20260929.json"
LEDGER = CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r19__20260929.json"
QUEUE = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r04__20260929.json"
FORMAT = CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r03__20260929.json"
CURATED = EVIDENCE / "REVIEW658_PATTERN299_CLAIM_PART0_CURATED__20260929.tsv"
OUTPUT = EVIDENCE / "REVIEW658_PATTERN299_CLAIM_PART0__20260929.json"
EXPECTED = {
    RISK: "5887f8d72a4707beeea73b832adf912a03c68aff156d37b91824ccd1cfd7d017",
    LEDGER: "cda99791b3b9430723448831980b1ed76873db2d84d8004c0445c1f01e579c6b",
    QUEUE: "ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168",
    FORMAT: "591529698b57d7fcc7beeaea76a8c9ee3d40f5d0e8e37aff590572ed0a71c2eb",
}
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
SENSITIVE_CUE = re.compile(
    r"联系人|联系方式|分析师|研究员|电话|邮箱|电子信箱|微信|二维码|公众号|扫码|客服|专有|机密|保密|未经许可|禁止转载|免责声明|contact|e-?mail|tel\.?|mobile",
    re.I,
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def member(relative: str) -> Path:
    target = (ROOT / relative).resolve()
    if not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError(f"missing workspace member: {relative}")
    return target


def main() -> None:
    for path, expected in EXPECTED.items():
        if sha(path) != expected:
            raise ValueError(f"frozen input drift: {path.name}")
    risk = json.loads(RISK.read_text(encoding="utf-8"))
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    current = {record["knowledge_id"]: record for record in queue["records"]}
    with CURATED.open(encoding="utf-8", newline="") as handle:
        notes = list(csv.DictReader(handle, delimiter="|"))
    notes_by_index = {int(note["global_index"]): note for note in notes}
    if len(notes_by_index) != len(notes):
        raise ValueError("duplicate curated index")
    selected = [record for record in risk["records"] if record["partition_mod3"] == 0]
    if len(selected) != 100 or len(risk["records"]) != 299:
        raise ValueError("partition size drift")
    reviewed, held = [], []
    for pattern_record in selected:
        index = pattern_record["global_index"]
        knowledge_id = pattern_record["knowledge_id"]
        record = current[knowledge_id]
        if index % 3 != 0 or record["status"] != "review" or record["access_tier"] != "internal":
            raise ValueError(f"scope/status drift: {index}")
        md_path = member(record["current_md"]["path"])
        if "sha256:" + sha(md_path) != record["current_md"]["sha256"]:
            raise ValueError(f"current MD hash drift: {index}")
        sources = [source for source in record["registered_sources"] if source["source_id"] == pattern_record["source_id"]]
        if len(sources) != 1:
            raise ValueError(f"registered SOURCE identity drift: {index}")
        source = sources[0]
        source_path = member(source["path"])
        if "sha256:" + sha(source_path) != pattern_record["source_sha256"]:
            raise ValueError(f"SOURCE hash drift: {index}")
        common = {
            "global_index": index,
            "knowledge_id": knowledge_id,
            "current_md_path": record["current_md"]["path"],
            "current_md_sha256": record["current_md"]["sha256"],
            "source_id": source["source_id"],
            "source_path": source["path"],
            "source_sha256": "sha256:" + source["sha256"],
            "whole_document_reviewed": False,
            "activation_ready": False,
            "status_or_access_changed": False,
        }
        if index not in notes_by_index:
            if pattern_record["third_party_insert_flagged"]:
                reason = "third_party_insert_hold_no_body_read"
            elif pattern_record["source_pattern_result"]["category"] == "digest_digit_shape_only_not_contact_evidence_hold":
                reason = "digest_shape_noise_not_privacy_clearance_or_semantic_claim"
            elif pattern_record["source_pattern_result"]["category"] == "metadata_pattern_not_reproduced_or_ocr_uncertain_hold":
                reason = "pattern_not_reproduced_no_reliable_safe_claim"
            else:
                reason = "no_reliable_non_sensitive_finite_claim_selected_after_contact_exclusion"
            held.append({**common, "reason": reason, "classification": "hold"})
            continue
        if pattern_record["third_party_insert_flagged"]:
            raise ValueError(f"third-party insert cannot be a candidate: {index}")
        note = notes_by_index[index]
        lines = source_path.read_text(encoding="utf-8").splitlines()
        start, end = int(note["line_start"]), int(note["line_end"])
        if not (0 < start <= end <= len(lines)):
            raise ValueError(f"SOURCE line locator invalid: {index}")
        segment = "\n".join(lines[start - 1 : end])
        if not segment or segment not in md_path.read_text(encoding="utf-8"):
            raise ValueError(f"SOURCE segment not preserved in current MD: {index}")
        for line in lines[max(0, start - 3) : min(len(lines), end + 2)]:
            if EMAIL.search(line) or PHONE.search(line) or SENSITIVE_CUE.search(line):
                raise ValueError(f"contact/proprietary signal near selected SOURCE line: {index}")
        reviewed.append(
            {
                **common,
                "classification": "limited_claim_candidate",
                "source_line_locator": f"{source['source_id']}:L{start}-L{end}",
                "short_claim_paraphrase": note["short_claim_paraphrase"],
                "historical_scope": note["historical_scope"],
                "specific_unverified_points": note["specific_unverified_points"],
                "rights_privacy_original_limits": [
                    "local_internal_review_only",
                    "whole_source_privacy_not_cleared_despite_excluded_contact_lines",
                    "commercial_or_external_republication_rights_unknown",
                    "original_pdf_same_version_and_OCR_not_established",
                    "current_applicability_unknown",
                ],
                "suggested_disposition": "unknown",
                "current_applicability": "unknown",
            }
        )
    if set(notes_by_index) != {record["global_index"] for record in reviewed}:
        raise ValueError("curated index not exactly accepted")
    if len(reviewed) + len(held) != 100:
        raise ValueError("partition not exhausted")
    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    result = {
        "schema_version": "paishu/review658-pattern299-claim-partition/v1",
        "generated_at": now.isoformat(timespec="seconds"),
        "owner": "PAISHU",
        "partition_mod3": 0,
        "authority_scope": "knowledge-governance-evidence-only",
        "mutation_authority": False,
        "prestate": {str(path.relative_to(ROOT)): "sha256:" + expected for path, expected in EXPECTED.items()},
        "curated_notes_sha256": "sha256:" + sha(CURATED),
        "summary": {
            "partition_ids": 100,
            "limited_claim_candidate_ids": len(reviewed),
            "hold_ids": len(held),
            "third_party_insert_hold_ids": sum(row["reason"].startswith("third_party_insert") for row in held),
            "hold_reasons": dict(Counter(row["reason"] for row in held)),
            "whole_documents_accepted": 0,
            "formal_activations": 0,
        },
        "reviewed_records": reviewed,
        "unreviewed_records": held,
        "all_target_knowledge_ids": [row["knowledge_id"] for row in selected],
    }
    with OUTPUT.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps(result["summary"], ensure_ascii=False, sort_keys=True))
    print(OUTPUT)


if __name__ == "__main__":
    main()
