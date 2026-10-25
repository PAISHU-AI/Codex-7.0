#!/usr/bin/env python3
"""Build one bounded, read-only semantic triage receipt from reviewed line notes.

This script only creates a new governance evidence JSON. It never edits a
knowledge document, registered source, index, or vector projection.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[4]
CATALOG = Path(__file__).resolve().parent.parent
EVIDENCE = Path(__file__).resolve().parent
QUEUE = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__20260928.json"
AUDIT = CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__20260928.json"
CURATED = EVIDENCE / "REVIEW658_DIRECT_PREFIX_CURATED_CLAIMS__20260928.tsv"
OUTPUT = EVIDENCE / "REVIEW658_DIRECT_PREFIX_SEMANTIC_TRIAGE__20260928.json"
EXPECTED_QUEUE = "4b9c346bd8fefec5d9f2a0d383fb2c9c9c1a42a22e86b4440457424106743fcd"
EXPECTED_AUDIT = "7e4e4621a7bb9a63217bd894d7300ef1ae784eecc4257b322a744adab4527c95"
PARTITIONS = {"primary": 0, "mod1": 1, "mod2": 2}
DISPOSITIONS = {"add", "supplement", "replace", "coexist", "conflict", "no_retain", "unknown"}
CONTACT = re.compile(r"@|\b1[3-9]\d{9}\b|微信|扫码|联系方式|电话号码|电子邮箱")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def workspace_path(relative: str) -> Path:
    target = (ROOT / relative).resolve()
    if not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError(f"missing or outside workspace: {relative}")
    return target


def safety_signal(source: dict) -> str:
    path = workspace_path(source["path"])
    if path.suffix.lower() != ".md":
        return "non_markdown_source_requires_native_review"
    with path.open(encoding="utf-8") as handle:
        preamble = []
        for line in handle:
            if line.startswith("## 第 "):
                break
            preamble.append(line)
    match = re.search(r"^sensitive_data_screening:\s*(.*)$", "".join(preamble), re.M)
    if not match:
        return "screening_metadata_absent"
    value = match.group(1)
    if "email_pattern_detected" in value or "phone_pattern_detected" in value:
        return "detected_pattern_hold"
    if value == '["no_pattern_detected_by_basic_scan"]':
        return "basic_scan_no_pattern_not_privacy_clearance"
    return "other_screening_metadata_requires_review"


def main() -> None:
    if sha(QUEUE) != EXPECTED_QUEUE or sha(AUDIT) != EXPECTED_AUDIT:
        raise ValueError("frozen queue or audit input drifted")
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    ledger = workspace_path(queue["prestate"]["current_ledger"])
    source_index = workspace_path(queue["prestate"]["current_source_index"])
    if "sha256:" + sha(ledger) != queue["prestate"]["current_ledger_sha256"]:
        raise ValueError("r17 ledger prestate drifted")
    if "sha256:" + sha(source_index) != queue["prestate"]["current_source_index_sha256"]:
        raise ValueError("SOURCE_INDEX prestate drifted")

    rows = sorted(
        (record for record in audit["records"] if record["format_signal"] == "direct_source_yaml_prefix"),
        key=lambda record: record["knowledge_id"],
    )
    if len(rows) != 491 or len({record["knowledge_id"] for record in rows}) != 491:
        raise ValueError("expected 491 unique direct-prefix records")
    queue_by_id = {record["knowledge_id"]: record for record in queue["records"]}
    if len(queue_by_id) != 658:
        raise ValueError("queue ID uniqueness drifted")

    with CURATED.open(encoding="utf-8", newline="") as handle:
        claims = list(csv.DictReader(handle, delimiter="|"))
    reviewed = []
    reviewed_indices = set()
    for claim in claims:
        index = int(claim["global_index"])
        if index in reviewed_indices or index < 0 or index >= 491:
            raise ValueError(f"duplicate or out-of-range reviewed index {index}")
        reviewed_indices.add(index)
        if index % 3 != PARTITIONS[claim["reviewer"]]:
            raise ValueError(f"partition mismatch {index}")
        if claim["disposition"] not in DISPOSITIONS:
            raise ValueError(f"unknown disposition {index}")
        audit_record = rows[index]
        record = queue_by_id[audit_record["knowledge_id"]]
        if record["status"] != "review" or record["access_tier"] != "internal":
            raise ValueError(f"review/internal boundary mismatch {index}")
        if (
            record["current_md"]["path"] != audit_record["current_md_path"]
            or record["current_md"]["sha256"] != audit_record["current_md_sha256"]
        ):
            raise ValueError(f"audit/queue MD mismatch {index}")
        md_path = workspace_path(record["current_md"]["path"])
        if "sha256:" + sha(md_path) != record["current_md"]["sha256"]:
            raise ValueError(f"current MD changed {index}")
        sources = [source for source in record["registered_sources"] if source["path"].lower().endswith(".md")]
        if len(sources) != 1:
            raise ValueError(f"expected one Markdown SOURCE for reviewed record {index}")
        source = sources[0]
        source_path = workspace_path(source["path"])
        if sha(source_path) != source["sha256"]:
            raise ValueError(f"registered SOURCE changed {index}")
        if safety_signal(source) != "basic_scan_no_pattern_not_privacy_clearance":
            raise ValueError(f"reviewed SOURCE has a risk signal {index}")
        source_lines = source_path.read_text(encoding="utf-8").splitlines()
        start, end = int(claim["line_start"]), int(claim["line_end"])
        if not (0 < start <= end <= len(source_lines)):
            raise ValueError(f"invalid SOURCE line range {index}")
        segment = " ".join(source_lines[start - 1 : end])
        if not segment.strip() or CONTACT.search(segment):
            raise ValueError(f"empty or contact-bearing reviewed line {index}")
        if not claim["short_claim_paraphrase"].strip():
            raise ValueError(f"missing paraphrase {index}")
        reviewed.append(
            {
                "global_index": index,
                "knowledge_id": record["knowledge_id"],
                "partition": record["partition"],
                "reviewer": claim["reviewer"],
                "current_md_path": record["current_md"]["path"],
                "current_md_sha256": record["current_md"]["sha256"],
                "source_id": source["source_id"],
                "source_path": source["path"],
                "source_sha256": "sha256:" + source["sha256"],
                "source_line_locator": f"{source['source_id']}:L{start}-L{end}",
                "other_registered_sources_not_semantically_reviewed": [
                    other["source_id"]
                    for other in record["registered_sources"]
                    if other["source_id"] != source["source_id"]
                ],
                "short_claim_paraphrase": claim["short_claim_paraphrase"],
                "historical_scope": claim["historical_scope"],
                "current_applicability": "unknown",
                "rights_privacy_original_limits": [
                    "local_internal_review_only",
                    "external_or_commercial_republication_rights_not_confirmed",
                    "basic_PII_scan_no_pattern_is_not_full_privacy_clearance",
                    "historical_original_pdf_same_version_not_established",
                    claim["special_limit"],
                ],
                "suggested_disposition": claim["disposition"],
                "disposition_scope": "fragment_only" if claim["disposition"] == "no_retain" else "limited_claim_only",
                "whole_document_reviewed": False,
                "activation_ready": False,
                "status_or_access_changed": False,
            }
        )

    signals = []
    for index, audit_record in enumerate(rows):
        record = queue_by_id[audit_record["knowledge_id"]]
        source_signals = [safety_signal(source) for source in record["registered_sources"]]
        if "detected_pattern_hold" in source_signals:
            signal = "detected_pattern_hold"
        elif "screening_metadata_absent" in source_signals:
            signal = "screening_metadata_absent"
        elif "non_markdown_source_requires_native_review" in source_signals:
            signal = "non_markdown_source_requires_native_review"
        elif all(value == "basic_scan_no_pattern_not_privacy_clearance" for value in source_signals):
            signal = "basic_scan_no_pattern_not_privacy_clearance"
        else:
            signal = "other_screening_metadata_requires_review"
        signals.append(signal)
        # A limited claim can cite a safe-screened transcription while another
        # separately registered PDF remains unopened and version-unsettled.

    uncovered_indices = [index for index in range(491) if index not in reviewed_indices]
    unresolved = [
        {
            "global_index": index,
            "knowledge_id": rows[index]["knowledge_id"],
            "reason": signals[index]
            if signals[index] != "basic_scan_no_pattern_not_privacy_clearance"
            else "safe_screened_but_semantic_line_not_yet_reviewed",
        }
        for index in uncovered_indices
    ]
    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    report = {
        "schema_version": "paishu/review658-direct-prefix-semantic-triage/v1",
        "generated_at": now.isoformat(timespec="seconds"),
        "owner": "PAISHU",
        "authority_scope": "knowledge-governance-evidence-only",
        "mutation_authority": False,
        "prestate": {
            "r17_ledger": queue["prestate"]["current_ledger"],
            "r17_ledger_sha256": queue["prestate"]["current_ledger_sha256"],
            "source_index_sha256": queue["prestate"]["current_source_index_sha256"],
            "r02_queue_sha256": "sha256:" + EXPECTED_QUEUE,
            "format_audit_sha256": "sha256:" + EXPECTED_AUDIT,
            "curated_claims_sha256": "sha256:" + sha(CURATED),
        },
        "method": {
            "partition": "491 direct_source_yaml_prefix IDs sorted by complete knowledge_id; global_index modulo 3; one Primary plus two read-only child agents",
            "reviewed_meaning": "Only the cited finite SOURCE line and short paraphrase were reviewed; no whole-document, current-applicability, original-PDF-version, privacy, or rights acceptance",
            "safety_rule": "email/phone pattern is an automatic risk signal, not proof of personal data; no-pattern is not privacy clearance",
            "unreviewed_ids_are_not_semantically_reviewed": True,
        },
        "summary": {
            "target_ids": 491,
            "target_health_ids": sum(row["partition"] == "health559" for row in rows),
            "target_other_ids": sum(row["partition"] == "other99" for row in rows),
            "reviewed_limited_claim_ids": len(reviewed),
            "reviewed_by_reviewer": dict(Counter(item["reviewer"] for item in reviewed)),
            "reviewed_dispositions": dict(Counter(item["suggested_disposition"] for item in reviewed)),
            "unreviewed_ids": len(unresolved),
            "unreviewed_by_reason": dict(Counter(item["reason"] for item in unresolved)),
            "automatic_pattern_hold_ids": sum(item["reason"] == "detected_pattern_hold" for item in unresolved),
            "whole_documents_accepted": 0,
            "formal_activations": 0,
            "vector_or_provider_writes": 0,
        },
        "reviewed_records": reviewed,
        "unreviewed_records": unresolved,
        "all_target_knowledge_ids": [row["knowledge_id"] for row in rows],
    }
    with OUTPUT.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps(report["summary"], ensure_ascii=False, sort_keys=True))
    print(OUTPUT)


if __name__ == "__main__":
    main()
