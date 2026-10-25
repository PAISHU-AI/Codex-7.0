#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "extracted", "needs-review", "verified"}
SOURCE_TYPES = {"scanned-pdf", "image-set", "mixed-pdf"}
REGION_STATUSES = {"accepted", "reviewed", "unresolved"}
QA_STATUSES = {"pass", "fail", "not-run"}


def non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def confidence(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= 1


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "scan-reconstruction-manifest/v1":
        errors.append("schema_version must be scan-reconstruction-manifest/v1")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    source = data.get("source")
    if not isinstance(source, dict):
        errors.append("source must be an object")
        source = {}
    for field in ("reference", "sha256"):
        if not non_empty_string(source.get(field)):
            errors.append(f"source.{field} must be a non-empty string")
    page_count = source.get("page_count")
    if not isinstance(page_count, int) or isinstance(page_count, bool) or page_count < 1:
        errors.append("source.page_count must be an integer >= 1")
        page_count = 0
    if source.get("source_type") not in SOURCE_TYPES:
        errors.append(f"source.source_type must be one of {sorted(SOURCE_TYPES)}")

    outputs = data.get("outputs")
    output_ids: set[str] = set()
    if not isinstance(outputs, list):
        errors.append("outputs must be an array")
        outputs = []
    for index, output in enumerate(outputs):
        if not isinstance(output, dict):
            errors.append(f"outputs[{index}] must be an object")
            continue
        output_id = output.get("id")
        if not non_empty_string(output_id):
            errors.append(f"outputs[{index}].id must be a non-empty string")
        elif output_id in output_ids:
            errors.append(f"duplicate output id: {output_id}")
        else:
            output_ids.add(output_id)
        for field in ("reference", "format"):
            if not non_empty_string(output.get(field)):
                errors.append(f"outputs[{index}].{field} must be a non-empty string")

    pages = data.get("pages")
    seen_pages: set[int] = set()
    unresolved = False
    if not isinstance(pages, list):
        errors.append("pages must be an array")
        pages = []
    for index, page in enumerate(pages):
        if not isinstance(page, dict):
            errors.append(f"pages[{index}] must be an object")
            continue
        number = page.get("page_number")
        if not isinstance(number, int) or isinstance(number, bool) or number < 1:
            errors.append(f"pages[{index}].page_number must be an integer >= 1")
        elif number in seen_pages:
            errors.append(f"duplicate page number: {number}")
        else:
            seen_pages.add(number)
        for field in ("text_confidence", "layout_confidence"):
            if not confidence(page.get(field)):
                errors.append(f"pages[{index}].{field} must be a number from 0 to 1")
        regions = page.get("regions")
        if not isinstance(regions, list):
            errors.append(f"pages[{index}].regions must be an array")
            regions = []
        has_review_region = False
        for region_index, region in enumerate(regions):
            if not isinstance(region, dict):
                errors.append(f"pages[{index}].regions[{region_index}] must be an object")
                continue
            for field in ("id", "type"):
                if not non_empty_string(region.get(field)):
                    errors.append(f"pages[{index}].regions[{region_index}].{field} must be a non-empty string")
            if not confidence(region.get("confidence")):
                errors.append(f"pages[{index}].regions[{region_index}].confidence must be a number from 0 to 1")
            region_status = region.get("status")
            if region_status not in REGION_STATUSES:
                errors.append(f"pages[{index}].regions[{region_index}].status must be one of {sorted(REGION_STATUSES)}")
            unresolved = unresolved or region_status == "unresolved"
            has_review_region = has_review_region or region_status in {"reviewed", "unresolved"}
            bbox = region.get("source_bbox")
            if not isinstance(bbox, list) or len(bbox) != 4 or not all(isinstance(item, (int, float)) for item in bbox):
                errors.append(f"pages[{index}].regions[{region_index}].source_bbox must contain four numbers")
            if region.get("output_ref") not in output_ids:
                errors.append(f"pages[{index}].regions[{region_index}] references an unknown output id")
        low_confidence = any(
            confidence(page.get(field)) and page[field] < 0.85
            for field in ("text_confidence", "layout_confidence")
        )
        if low_confidence and not has_review_region:
            errors.append(f"pages[{index}] is low confidence and requires a reviewed or unresolved region")

    visual_qa = data.get("visual_qa")
    qa_by_page: dict[int, str] = {}
    if not isinstance(visual_qa, list):
        errors.append("visual_qa must be an array")
        visual_qa = []
    for index, item in enumerate(visual_qa):
        if not isinstance(item, dict):
            errors.append(f"visual_qa[{index}] must be an object")
            continue
        number = item.get("page_number")
        if not isinstance(number, int) or isinstance(number, bool):
            errors.append(f"visual_qa[{index}].page_number must be an integer")
        else:
            qa_by_page[number] = item.get("status")
        if item.get("status") not in QA_STATUSES:
            errors.append(f"visual_qa[{index}].status must be one of {sorted(QA_STATUSES)}")
        if not non_empty_string(item.get("evidence")):
            errors.append(f"visual_qa[{index}].evidence must be a non-empty string")

    for field in ("omissions", "privacy_notes", "unknowns"):
        if not isinstance(data.get(field), list):
            errors.append(f"{field} must be an array")

    if status == "verified":
        expected_pages = set(range(1, page_count + 1))
        if seen_pages != expected_pages:
            errors.append("verified manifests must contain every source page exactly once")
        if not outputs:
            errors.append("verified manifests require at least one output")
        if unresolved:
            errors.append("verified manifests cannot contain unresolved regions")
        if data.get("omissions") or data.get("unknowns"):
            errors.append("verified manifests cannot contain omissions or unknowns")
        if set(qa_by_page) != expected_pages or any(value != "pass" for value in qa_by_page.values()):
            errors.append("verified manifests require passing visual QA for every page")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Scan Reconstruction Manifest v1 JSON file.")
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(payload)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

