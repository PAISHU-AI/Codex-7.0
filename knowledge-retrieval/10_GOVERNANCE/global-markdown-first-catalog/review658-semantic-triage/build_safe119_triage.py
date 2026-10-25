#!/usr/bin/env python3
"""Compile a new finite-claim evidence receipt for the prior safe-screened 119 IDs."""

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
PRIOR = EVIDENCE / "REVIEW658_DIRECT_PREFIX_SEMANTIC_TRIAGE__20260928.json"
LEDGER = CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.json"
QUEUE = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r03__20260928.json"
FORMAT = CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r02__20260928.json"
CURATED = EVIDENCE / "REVIEW658_SAFE119_CURATED_CLAIMS__20260928.tsv"
REJECTED_CANDIDATE = EVIDENCE / "REVIEW658_SAFE119_SEMANTIC_TRIAGE__20260928.json"
EXPECTED = {
    PRIOR: "97a03a89240318e76f524418e225d054986845d335ea2e38f8c40cec9f188f0d",
    LEDGER: "1e45077edcd2b77f36bec12db7fc6633387c9ab0387d9393beb965bf44162c7c",
    QUEUE: "7d6476e77e670058344e1e08490941756c4a58467692977ec7af625c975bb8bf",
    FORMAT: "29a2c0b5cc362b5771cda50253357dd748051d058d394bac1a942fe4327c5cf0",
}
PARTITIONS = {"primary": 0, "mod1": 1, "mod2": 2}
DISPOSITIONS = {"add", "supplement", "replace", "coexist", "conflict", "no_retain", "unknown"}
CONTACT = re.compile(r"@|\b1[3-9]\d{9}\b|微信|扫码|联系方式|电话号码|电子邮箱")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def member(relative: str) -> Path:
    target = (ROOT / relative).resolve()
    if not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError(f"unavailable workspace member: {relative}")
    return target


def main() -> None:
    for path, expected in EXPECTED.items():
        if sha(path) != expected:
            raise ValueError(f"frozen input drift: {path.name}")
    prior = json.loads(PRIOR.read_text(encoding="utf-8"))
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    fmt = json.loads(FORMAT.read_text(encoding="utf-8"))
    ids = sorted(
        row["knowledge_id"]
        for row in prior["unreviewed_records"]
        if row["reason"] == "safe_screened_but_semantic_line_not_yet_reviewed"
    )
    if len(ids) != 119 or len(set(ids)) != 119:
        raise ValueError("safe-screened 119 target drift")
    prior_reviewed = {row["knowledge_id"] for row in prior["reviewed_records"]}
    if prior_reviewed.intersection(ids):
        raise ValueError("prior reviewed IDs overlap new scope")
    current = {row["knowledge_id"]: row for row in queue["records"]}
    direct = {row["knowledge_id"] for row in fmt["records"] if row["format_signal"] == "direct_source_yaml_prefix"}
    if not set(ids).issubset(direct) or not set(ids).issubset(current):
        raise ValueError("119 no longer in current direct-prefix scope")
    with CURATED.open(encoding="utf-8", newline="") as handle:
        claims = list(csv.DictReader(handle, delimiter="|"))

    reviewed = []
    used = set()
    for claim in claims:
        index = int(claim["global_index"])
        if not (0 <= index < 119) or index in used:
            raise ValueError(f"out-of-range or duplicate target index {index}")
        used.add(index)
        if index % 3 != PARTITIONS[claim["reviewer"]]:
            raise ValueError(f"partition mismatch {index}")
        if claim["disposition"] not in DISPOSITIONS:
            raise ValueError(f"unknown disposition {index}")
        record = current[ids[index]]
        if record["status"] != "review" or record["access_tier"] != "internal":
            raise ValueError(f"current status or access drift {index}")
        if record.get("current_third_party_insert_flagged"):
            raise ValueError(f"third-party insert hold cannot be accepted as reviewed {index}")
        md = member(record["current_md"]["path"])
        if "sha256:" + sha(md) != record["current_md"]["sha256"]:
            raise ValueError(f"current MD hash drift {index}")
        source_list = [source for source in record["registered_sources"] if source["path"].endswith(".md")]
        if len(source_list) != 1:
            raise ValueError(f"no unique registered Markdown source {index}")
        source = source_list[0]
        path = member(source["path"])
        if sha(path) != source["sha256"]:
            raise ValueError(f"current SOURCE hash drift {index}")
        lines = path.read_text(encoding="utf-8").splitlines()
        pre = "\n".join(lines[: min(len(lines), 90)])
        if 'sensitive_data_screening: ["no_pattern_detected_by_basic_scan"]' not in pre:
            raise ValueError(f"new SOURCE safety signal or missing metadata {index}")
        start, end = int(claim["line_start"]), int(claim["line_end"])
        if not (0 < start <= end <= len(lines)):
            raise ValueError(f"SOURCE line locator invalid {index}")
        segment = "\n".join(lines[start - 1 : end])
        if not segment or CONTACT.search(segment) or segment not in md.read_text(encoding="utf-8"):
            raise ValueError(f"SOURCE line not accepted or not in current MD {index}")
        if not claim["short_claim_paraphrase"].strip():
            raise ValueError(f"missing finite paraphrase {index}")
        reviewed.append(
            {
                "global_index": index,
                "knowledge_id": record["knowledge_id"],
                "reviewer": claim["reviewer"],
                "current_md_path": record["current_md"]["path"],
                "current_md_sha256": record["current_md"]["sha256"],
                "source_id": source["source_id"],
                "source_path": source["path"],
                "source_sha256": "sha256:" + source["sha256"],
                "source_line_locator": f"{source['source_id']}:L{start}-L{end}",
                "short_claim_paraphrase": claim["short_claim_paraphrase"],
                "historical_scope": claim["historical_scope"],
                "current_applicability": "unknown",
                "rights_privacy_original_limits": [
                    "local_internal_review_only",
                    "commercial_or_external_republication_rights_not_confirmed",
                    "basic_scan_no_pattern_is_not_privacy_clearance",
                    "historical_original_pdf_same_version_not_established",
                    claim["special_limit"],
                ],
                "suggested_disposition": claim["disposition"],
                "whole_document_reviewed": False,
                "activation_ready": False,
                "status_or_access_changed": False,
            }
        )

    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    remaining = [
        {
            "global_index": i,
            "knowledge_id": ids[i],
            "reason": "third_party_insert_hold"
            if current[ids[i]].get("current_third_party_insert_flagged")
            else "finite_claim_not_reviewed_in_this_wave",
        }
        for i in range(119)
        if i not in used
    ]
    result = {
        "schema_version": "paishu/review658-safe119-finite-claim-triage/v1",
        "generated_at": now.isoformat(timespec="seconds"),
        "owner": "PAISHU",
        "authority_scope": "knowledge-governance-evidence-only",
        "mutation_authority": False,
        "prestate": {
            "prior_triage_sha256": "sha256:" + EXPECTED[PRIOR],
            "r18_ledger_sha256": "sha256:" + EXPECTED[LEDGER],
            "r03_queue_sha256": "sha256:" + EXPECTED[QUEUE],
            "format_audit_r02_sha256": "sha256:" + EXPECTED[FORMAT],
            "curated_claims_sha256": "sha256:" + sha(CURATED),
        },
        "rejected_candidate": {
            "path": str(REJECTED_CANDIDATE.relative_to(ROOT)),
            "sha256": "sha256:" + sha(REJECTED_CANDIDATE),
            "reason": "seven finite-claim rows overlapped r03 current_third_party_insert_flagged; this corrected r02 supersedes that unaccepted candidate",
        },
        "method": {
            "scope": "exact prior safe_screened_but_semantic_line_not_yet_reviewed 119 IDs, complete-ID sort, index modulo 3",
            "excluded": "prior 66 reviewed, 299 auto-pattern hold, 7 native/mixed-format, and 59 known safety-hold assets",
            "reviewed_meaning": "one finite SOURCE claim and line, not a whole-document or current-applicability acceptance",
        },
        "summary": {
            "target_ids": 119,
            "reviewed_limited_claim_ids": len(reviewed),
            "reviewed_by_reviewer": dict(Counter(row["reviewer"] for row in reviewed)),
            "unreviewed_ids": len(remaining),
            "third_party_insert_hold_ids": sum(row["reason"] == "third_party_insert_hold" for row in remaining),
            "whole_documents_accepted": 0,
            "formal_activations": 0,
            "vector_or_provider_writes": 0,
        },
        "reviewed_records": reviewed,
        "unreviewed_records": remaining,
        "all_target_knowledge_ids": ids,
    }
    output = EVIDENCE / f"REVIEW658_SAFE119_SEMANTIC_TRIAGE__r02__{now:%Y%m%d}.json"
    with output.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps(result["summary"], ensure_ascii=False, sort_keys=True))
    print(output)


if __name__ == "__main__":
    main()
