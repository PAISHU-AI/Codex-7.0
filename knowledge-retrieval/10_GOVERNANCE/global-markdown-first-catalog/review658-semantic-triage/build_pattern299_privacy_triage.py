#!/usr/bin/env python3
"""Create a redacted, local-only locator audit for 299 SOURCE pattern holds.

No matched value, person name, source excerpt, or extracted text is serialized.
Every record remains on hold. This is not a privacy clearance or semantic audit.
"""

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
PRIOR = EVIDENCE / "REVIEW658_DIRECT_PREFIX_SEMANTIC_TRIAGE__20260928.json"
LEDGER = CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r19__20260929.json"
QUEUE = CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r04__20260929.json"
FORMAT = CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r03__20260929.json"
EXPECTED = {
    PRIOR: "97a03a89240318e76f524418e225d054986845d335ea2e38f8c40cec9f188f0d",
    LEDGER: "cda99791b3b9430723448831980b1ed76873db2d84d8004c0445c1f01e579c6b",
    QUEUE: "ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168",
    FORMAT: "591529698b57d7fcc7beeaea76a8c9ee3d40f5d0e8e37aff590572ed0a71c2eb",
}
EMAIL = re.compile(r"(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![\w.-])")
PHONE_SHAPE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
HEX_DIGEST = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])")
CONTACT_CUE = re.compile(r"联系人|联系方式|分析师|邮箱|邮件|电话|手机|电子信箱|contact|e-?mail|tel\.?|mobile", re.I)
PAGE = re.compile(r"^## 第\s*\d+\s*页")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def member(relative: str) -> Path:
    target = (ROOT / relative).resolve()
    if not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError(f"missing workspace member: {relative}")
    return target


def source_line_zones(lines: list[str]) -> tuple[int, int]:
    yaml_end = 0
    if lines and lines[0].strip() == "---":
        yaml_end = next((i + 1 for i, line in enumerate(lines[1:], start=1) if line.strip() == "---"), 0)
    first_page = next((i + 1 for i, line in enumerate(lines) if PAGE.match(line)), 0)
    return yaml_end, first_page


def classify(lines: list[str]) -> dict:
    yaml_end, first_page = source_line_zones(lines)
    exact_email_lines = []
    phone_shape_lines = []
    digest_phone_shape_count = 0
    zone_counts: Counter[str] = Counter()
    cue_count = 0
    for i, line in enumerate(lines):
        email_count = len(EMAIL.findall(line))
        digest_spans = [match.span() for match in HEX_DIGEST.finditer(line)]
        phone_matches = list(PHONE_SHAPE.finditer(line))
        digest_matches = [
            match
            for match in phone_matches
            if any(start <= match.start() and match.end() <= end for start, end in digest_spans)
        ]
        digest_phone_shape_count += len(digest_matches)
        phone_count = len(phone_matches) - len(digest_matches)
        if not email_count and not phone_count:
            continue
        if email_count:
            exact_email_lines.extend([i + 1] * email_count)
        if phone_count:
            phone_shape_lines.extend([i + 1] * phone_count)
        if yaml_end and i + 1 <= yaml_end:
            zone = "frontmatter"
        elif first_page and i + 1 < first_page:
            zone = "source_card_or_preamble"
        elif i + 1 >= len(lines) * 0.8:
            zone = "tail_fifth"
        else:
            zone = "page_body"
        zone_counts[zone] += email_count + phone_count
        neighborhood = " ".join(lines[max(0, i - 2) : min(len(lines), i + 3)])
        if CONTACT_CUE.search(neighborhood):
            cue_count += email_count + phone_count
    total = len(exact_email_lines) + len(phone_shape_lines)
    zones = set(zone_counts)
    if total == 0 and digest_phone_shape_count:
        category = "digest_digit_shape_only_not_contact_evidence_hold"
    elif total == 0:
        category = "metadata_pattern_not_reproduced_or_ocr_uncertain_hold"
    elif zones.issubset({"frontmatter", "source_card_or_preamble"}):
        category = "frontmatter_or_preamble_pattern_hold"
    elif zones == {"tail_fifth"} and cue_count:
        category = "tail_contact_labelled_pattern_hold"
    elif zones == {"tail_fifth"}:
        category = "tail_unlabelled_pattern_hold"
    elif "page_body" in zones and "tail_fifth" in zones:
        category = "mixed_body_and_tail_pattern_hold"
    elif "page_body" in zones and cue_count:
        category = "body_contact_labelled_pattern_hold"
    else:
        category = "body_or_mixed_unlabelled_pattern_hold"
    return {
        "category": category,
        "email_shape_count": len(exact_email_lines),
        "phone_digit_shape_count": len(phone_shape_lines) + digest_phone_shape_count,
        "non_digest_phone_digit_shape_count": len(phone_shape_lines),
        "digest_hex_digit_shape_count": digest_phone_shape_count,
        "contact_cue_neighborhood_match_count": cue_count,
        "zone_counts": dict(zone_counts),
        "first_pattern_line": min(exact_email_lines + phone_shape_lines) if total else None,
        "last_pattern_line": max(exact_email_lines + phone_shape_lines) if total else None,
        "line_count": len(lines),
        "raw_values_serialized": False,
    }


def main() -> None:
    for path, expected in EXPECTED.items():
        if sha(path) != expected:
            raise ValueError(f"frozen prestate drift: {path.name}")
    prior = json.loads(PRIOR.read_text(encoding="utf-8"))
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    audit = json.loads(FORMAT.read_text(encoding="utf-8"))
    ids = sorted(
        record["knowledge_id"]
        for record in prior["unreviewed_records"]
        if record["reason"] == "detected_pattern_hold"
    )
    if len(ids) != 299 or len(set(ids)) != 299:
        raise ValueError("expected 299 unique pattern-hold IDs")
    direct = {record["knowledge_id"] for record in audit["records"] if record["format_signal"] == "direct_source_yaml_prefix"}
    if not set(ids).issubset(direct):
        raise ValueError("pattern-hold target no longer direct-prefix")
    current = {record["knowledge_id"]: record for record in queue["records"]}
    if len(current) != 658:
        raise ValueError("r04 queue uniqueness changed")

    records = []
    for index, knowledge_id in enumerate(ids):
        record = current[knowledge_id]
        if record["status"] != "review" or record["access_tier"] != "internal":
            raise ValueError(f"status/access changed: index {index}")
        md = member(record["current_md"]["path"])
        if "sha256:" + sha(md) != record["current_md"]["sha256"]:
            raise ValueError(f"current MD hash drift: index {index}")
        sources = [source for source in record["registered_sources"] if source["path"].endswith(".md")]
        if len(sources) != 1:
            # Do not open a mixed-format source as text or infer that a
            # transcription belongs to a separately registered original.
            result = {
                "category": "mixed_or_no_markdown_source_hold",
                "email_shape_count": None,
                "phone_digit_shape_count": None,
                "non_digest_phone_digit_shape_count": None,
                "digest_hex_digit_shape_count": None,
                "contact_cue_neighborhood_match_count": None,
                "zone_counts": {},
                "first_pattern_line": None,
                "last_pattern_line": None,
                "line_count": None,
                "raw_values_serialized": False,
            }
            source_id = None
            source_path = None
            source_sha = None
        else:
            source = sources[0]
            source_file = member(source["path"])
            if sha(source_file) != source["sha256"]:
                raise ValueError(f"registered SOURCE hash drift: index {index}")
            lines = source_file.read_text(encoding="utf-8").splitlines()
            result = classify(lines)
            source_id = source["source_id"]
            source_path = source["path"]
            source_sha = "sha256:" + source["sha256"]
        records.append(
            {
                "global_index": index,
                "knowledge_id": knowledge_id,
                "partition_mod3": index % 3,
                "current_md_path": record["current_md"]["path"],
                "current_md_sha256": record["current_md"]["sha256"],
                "source_id": source_id,
                "source_path": source_path,
                "source_sha256": source_sha,
                "source_pattern_result": result,
                "third_party_insert_flagged": bool(record.get("current_third_party_insert_flagged")),
                "disposition": "hold_for_privacy_rights_and_semantic_review",
                "actual_personal_information_confirmed": "unknown",
                "privacy_clearance": "not_granted",
                "current_applicability": "unknown",
                "reuse_rights": "unknown",
                "limited_non_sensitive_claim_reviewed": False,
                "whole_document_reviewed": False,
                "activation_ready": False,
            }
        )
    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    categories = Counter(record["source_pattern_result"]["category"] for record in records)
    report = {
        "schema_version": "paishu/review658-pattern299-redacted-locator-triage/v1",
        "generated_at": now.isoformat(timespec="seconds"),
        "owner": "PAISHU",
        "authority_scope": "knowledge-governance-evidence-only",
        "mutation_authority": False,
        "prestate": {str(path.relative_to(ROOT)): "sha256:" + expected for path, expected in EXPECTED.items()},
        "rejected_candidate": {
            "path": str((EVIDENCE / "REVIEW658_PATTERN299_REDACTED_TRIAGE__20260929.json").relative_to(ROOT)),
            "sha256": "sha256:" + sha(EVIDENCE / "REVIEW658_PATTERN299_REDACTED_TRIAGE__20260929.json"),
            "reason": "two IDs had phone-shaped digits only inside registered 64-character SHA-256 digests; r02 separates digest noise from non-digest patterns",
        },
        "method": {
            "scope": "exact prior 299 detected_pattern_hold IDs, sorted complete knowledge_id, index modulo 3",
            "regex_and_zone_classification_only": True,
            "no_raw_email_phone_person_name_secret_or_source_excerpt_serialized": True,
            "metadata_hit_is_not_confirmed_personal_information": True,
            "no_reproduced_exact_match_is_not_privacy_clearance": True,
            "third_party_insert_always_hold": True,
        },
        "summary": {
            "target_ids": len(ids),
            "risk_locator_classified_ids": len(records),
            "categories": dict(categories),
            "third_party_insert_hold_ids": sum(record["third_party_insert_flagged"] for record in records),
            "exact_email_shape_ids": sum((record["source_pattern_result"]["email_shape_count"] or 0) > 0 for record in records),
            "phone_digit_shape_ids": sum((record["source_pattern_result"]["phone_digit_shape_count"] or 0) > 0 for record in records),
            "non_digest_phone_digit_shape_ids": sum((record["source_pattern_result"]["non_digest_phone_digit_shape_count"] or 0) > 0 for record in records),
            "digest_only_noise_hold_ids": categories["digest_digit_shape_only_not_contact_evidence_hold"],
            "exact_pattern_not_reproduced_ids": categories["metadata_pattern_not_reproduced_or_ocr_uncertain_hold"],
            "privacy_cleared_ids": 0,
            "limited_claim_reviewed_ids": 0,
            "whole_documents_accepted": 0,
            "formal_activations": 0,
            "vector_or_provider_writes": 0,
        },
        "records": records,
        "all_target_knowledge_ids": ids,
    }
    output = EVIDENCE / f"REVIEW658_PATTERN299_REDACTED_TRIAGE__r02__{now:%Y%m%d}.json"
    with output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps(report["summary"], ensure_ascii=False, sort_keys=True))
    print(output)


if __name__ == "__main__":
    main()
