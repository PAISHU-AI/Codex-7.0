#!/usr/bin/env python3
"""Merge three disjoint finite-claim triage partitions after source-bound QA."""

from __future__ import annotations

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
PARTS = [EVIDENCE / f"REVIEW658_PATTERN299_CLAIM_PART{i}__20260929.json" for i in range(3)]
OUTPUT = EVIDENCE / "REVIEW658_PATTERN299_CLAIM_TRIAGE__20260929.json"
EXPECTED = {
    RISK: "5887f8d72a4707beeea73b832adf912a03c68aff156d37b91824ccd1cfd7d017",
    LEDGER: "cda99791b3b9430723448831980b1ed76873db2d84d8004c0445c1f01e579c6b",
    QUEUE: "ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168",
    FORMAT: "591529698b57d7fcc7beeaea76a8c9ee3d40f5d0e8e37aff590572ed0a71c2eb",
}
LOCATOR = re.compile(r"(?:[^:]+:)?L(\d+)(?:-L(\d+))?")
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


def limits(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, str):
        return [value]
    return []


def main() -> None:
    for path, digest in EXPECTED.items():
        if sha(path) != digest:
            raise ValueError(f"frozen prestate drift: {path.name}")
    risk = json.loads(RISK.read_text(encoding="utf-8"))
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    current = {row["knowledge_id"]: row for row in queue["records"]}
    if len(current) != 658 or len(risk["records"]) != 299:
        raise ValueError("current queue or target cardinality drift")
    part_data = [json.loads(path.read_text(encoding="utf-8")) for path in PARTS]
    part_hashes = {str(path.relative_to(ROOT)): "sha256:" + sha(path) for path in PARTS}
    accepted, held = [], []
    all_indices = set()

    for part_no, part in enumerate(part_data):
        expected_indices = {i for i in range(299) if i % 3 == part_no}
        combined = part["reviewed_records"] + part["unreviewed_records"]
        actual_indices = {int(row["global_index"]) for row in combined}
        if len(combined) != len(expected_indices) or actual_indices != expected_indices:
            raise ValueError(f"partition {part_no} incomplete or duplicate")
        if all_indices.intersection(actual_indices):
            raise ValueError("partition overlap")
        all_indices.update(actual_indices)

        for row in part["reviewed_records"]:
            i = int(row["global_index"])
            risk_row = risk["records"][i]
            knowledge_id = risk_row["knowledge_id"]
            record = current[knowledge_id]
            if row["knowledge_id"] != knowledge_id or risk_row["third_party_insert_flagged"]:
                raise ValueError(f"candidate identity or third-party hold failure: {i}")
            if record["status"] != "review" or record["access_tier"] != "internal":
                raise ValueError(f"candidate status/access failure: {i}")
            if row.get("whole_document_reviewed") is not False or row.get("activation_ready") is not False:
                raise ValueError(f"candidate overclaims verification: {i}")
            if row.get("suggested_disposition", "unknown") != "unknown":
                raise ValueError(f"candidate unsupported disposition: {i}")
            md_path = record["current_md"]["path"]
            md = member(md_path)
            if row["current_md_path"] != md_path or row["current_md_sha256"] != record["current_md"]["sha256"]:
                raise ValueError(f"candidate MD binding failure: {i}")
            if "sha256:" + sha(md) != row["current_md_sha256"]:
                raise ValueError(f"candidate MD byte drift: {i}")
            source_matches = [source for source in record["registered_sources"] if source["source_id"] == row["source_id"]]
            if len(source_matches) != 1:
                raise ValueError(f"candidate SOURCE identity failure: {i}")
            source = source_matches[0]
            source_path = source["path"]
            source_file = member(source_path)
            if row["source_path"] != source_path or row["source_sha256"] != "sha256:" + source["sha256"]:
                raise ValueError(f"candidate SOURCE binding failure: {i}")
            if "sha256:" + sha(source_file) != row["source_sha256"]:
                raise ValueError(f"candidate SOURCE byte drift: {i}")
            locator = LOCATOR.fullmatch(str(row["source_line_locator"]))
            if not locator:
                raise ValueError(f"candidate SOURCE locator failure: {i}")
            start, end = int(locator.group(1)), int(locator.group(2) or locator.group(1))
            lines = source_file.read_text(encoding="utf-8").splitlines()
            if not (0 < start <= end <= len(lines)):
                raise ValueError(f"candidate SOURCE line range failure: {i}")
            excerpt = "\n".join(lines[start - 1 : end])
            if not excerpt or excerpt not in md.read_text(encoding="utf-8"):
                raise ValueError(f"candidate excerpt absent from MD: {i}")
            for line in lines[max(0, start - 3) : min(len(lines), end + 2)]:
                if EMAIL.search(line) or PHONE.search(line) or SENSITIVE_CUE.search(line):
                    raise ValueError(f"candidate contact/proprietary neighbor failure: {i}")
            paraphrase = str(row.get("short_claim_paraphrase", "")).strip()
            historical = str(row.get("historical_scope", "")).strip()
            if not paraphrase or not historical or len(paraphrase) > 240:
                raise ValueError(f"candidate finite scope failure: {i}")
            accepted.append(
                {
                    "global_index": i,
                    "knowledge_id": knowledge_id,
                    "classification": "limited_claim_candidate",
                    "current_md_path": md_path,
                    "current_md_sha256": row["current_md_sha256"],
                    "source_id": source["source_id"],
                    "source_path": source_path,
                    "source_sha256": row["source_sha256"],
                    "source_line_locator": f"{source['source_id']}:L{start}-L{end}",
                    "short_claim_paraphrase": paraphrase,
                    "historical_scope": historical,
                    "specific_unverified_points": str(
                        row.get("specific_unverified_points")
                        or row.get("unverified_points")
                        or "原始 PDF 同版、第一方当前依据、再版权利、完整隐私与现时适用性未核"
                    ),
                    "rights_privacy_original_limits": limits(row.get("rights_privacy_original_limits")),
                    "suggested_disposition": "unknown",
                    "current_applicability": "unknown",
                    "privacy_clearance": "not_granted",
                    "whole_document_reviewed": False,
                    "activation_ready": False,
                    "status_or_access_changed": False,
                }
            )

        for row in part["unreviewed_records"]:
            i = int(row["global_index"])
            risk_row = risk["records"][i]
            knowledge_id = risk_row["knowledge_id"]
            record = current[knowledge_id]
            if row["knowledge_id"] != knowledge_id:
                raise ValueError(f"hold identity failure: {i}")
            if risk_row["third_party_insert_flagged"] and "third_party" not in str(row.get("reason", "")):
                raise ValueError(f"third-party hold reason missing: {i}")
            md_path = record["current_md"]["path"]
            md = member(md_path)
            if row["current_md_path"] != md_path or row["current_md_sha256"] != record["current_md"]["sha256"]:
                raise ValueError(f"hold MD binding failure: {i}")
            if "sha256:" + sha(md) != row["current_md_sha256"]:
                raise ValueError(f"hold MD byte drift: {i}")
            source_matches = [source for source in record["registered_sources"] if source["source_id"] == row["source_id"]]
            if len(source_matches) != 1:
                raise ValueError(f"hold SOURCE identity failure: {i}")
            source = source_matches[0]
            source_file = member(source["path"])
            if row["source_path"] != source["path"] or row["source_sha256"] != "sha256:" + source["sha256"]:
                raise ValueError(f"hold SOURCE binding failure: {i}")
            if "sha256:" + sha(source_file) != row["source_sha256"]:
                raise ValueError(f"hold SOURCE byte drift: {i}")
            held.append(
                {
                    "global_index": i,
                    "knowledge_id": knowledge_id,
                    "classification": "hold",
                    "reason": str(row.get("reason", "no_reliable_safe_finite_claim_selected")),
                    "current_md_path": md_path,
                    "current_md_sha256": row["current_md_sha256"],
                    "source_id": source["source_id"],
                    "source_path": source["path"],
                    "source_sha256": row["source_sha256"],
                    "whole_document_reviewed": False,
                    "activation_ready": False,
                    "status_or_access_changed": False,
                }
            )
    if all_indices != set(range(299)):
        raise ValueError("integrated target set incomplete")
    accepted.sort(key=lambda row: row["global_index"])
    held.sort(key=lambda row: row["global_index"])
    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    report = {
        "schema_version": "paishu/review658-pattern299-finite-claim-triage/v1",
        "generated_at": now.isoformat(timespec="seconds"),
        "owner": "PAISHU",
        "authority_scope": "knowledge-governance-evidence-only",
        "mutation_authority": False,
        "prestate": {str(path.relative_to(ROOT)): "sha256:" + digest for path, digest in EXPECTED.items()},
        "partition_evidence_sha256": part_hashes,
        "summary": {
            "target_ids": 299,
            "limited_claim_candidate_ids": len(accepted),
            "hold_ids": len(held),
            "third_party_insert_hold_ids": sum(risk["records"][row["global_index"]]["third_party_insert_flagged"] for row in held),
            "hold_reasons": dict(Counter(row["reason"] for row in held)),
            "whole_documents_accepted": 0,
            "formal_activations": 0,
            "vector_or_provider_writes": 0,
        },
        "method": {
            "target": "r02 redacted-locator exact 299 sorted complete knowledge IDs",
            "partition": "global_index modulo 3; three non-overlapping writer files",
            "candidate": "at most one finite historical claim outside contact/proprietary lines and two-line neighbors",
            "hold": "no safe reliable claim or explicit third-party insertion signal",
            "no_currentness_rights_privacy_or_original_version_acceptance": True,
        },
        "reviewed_records": accepted,
        "unreviewed_records": held,
        "all_target_knowledge_ids": risk["all_target_knowledge_ids"],
    }
    with OUTPUT.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps(report["summary"], ensure_ascii=False, sort_keys=True))
    print(OUTPUT)


if __name__ == "__main__":
    main()
