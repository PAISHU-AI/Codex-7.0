#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "needs-review", "ready"}


def non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["brief must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "search-content-brief/v1":
        errors.append("schema_version must be search-content-brief/v1")
    for field in ("asset", "audience", "primary_intent", "target_market", "source_date"):
        if not non_empty_string(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")

    sources = data.get("verified_sources")
    source_ids: set[str] = set()
    if not isinstance(sources, list):
        errors.append("verified_sources must be an array")
        sources = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append(f"verified_sources[{index}] must be an object")
            continue
        source_id = source.get("id")
        if not non_empty_string(source_id):
            errors.append(f"verified_sources[{index}].id must be a non-empty string")
        elif source_id in source_ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            source_ids.add(source_id)
        for field in ("reference", "last_checked"):
            if not non_empty_string(source.get(field)):
                errors.append(f"verified_sources[{index}].{field} must be a non-empty string")

    clusters = data.get("query_clusters")
    if not isinstance(clusters, list):
        errors.append("query_clusters must be an array")
        clusters = []
    for index, cluster in enumerate(clusters):
        if not isinstance(cluster, dict):
            errors.append(f"query_clusters[{index}] must be an object")
            continue
        for field in ("id", "intent"):
            if not non_empty_string(cluster.get(field)):
                errors.append(f"query_clusters[{index}].{field} must be a non-empty string")
        if not isinstance(cluster.get("questions"), list) or not cluster["questions"]:
            errors.append(f"query_clusters[{index}].questions must be a non-empty array")

    gaps = data.get("content_gaps")
    if not isinstance(gaps, list):
        errors.append("content_gaps must be an array")
        gaps = []
    for index, gap in enumerate(gaps):
        if not isinstance(gap, dict):
            errors.append(f"content_gaps[{index}] must be an object")
            continue
        if not non_empty_string(gap.get("id")) or not non_empty_string(gap.get("gap")):
            errors.append(f"content_gaps[{index}] requires non-empty id and gap")
        linked = gap.get("source_ids")
        if not isinstance(linked, list):
            errors.append(f"content_gaps[{index}].source_ids must be an array")
        elif any(item not in source_ids for item in linked):
            errors.append(f"content_gaps[{index}] references an unknown source id")

    page_plan = data.get("page_plan")
    if not isinstance(page_plan, list):
        errors.append("page_plan must be an array")
        page_plan = []
    for index, section in enumerate(page_plan):
        if not isinstance(section, dict):
            errors.append(f"page_plan[{index}] must be an object")
            continue
        if not non_empty_string(section.get("section")) or not non_empty_string(section.get("purpose")):
            errors.append(f"page_plan[{index}] requires non-empty section and purpose")
        linked = section.get("source_ids")
        if not isinstance(linked, list):
            errors.append(f"page_plan[{index}].source_ids must be an array")
        elif any(item not in source_ids for item in linked):
            errors.append(f"page_plan[{index}] references an unknown source id")

    for field in (
        "entities",
        "internal_links",
        "structured_data_candidates",
        "technical_handoff",
        "measurement_plan",
        "risks",
    ):
        if not isinstance(data.get(field), list):
            errors.append(f"{field} must be an array")

    serialized = json.dumps(data, ensure_ascii=False).lower()
    if "guaranteed ranking" in serialized or "guarantee rankings" in serialized:
        errors.append("brief must not guarantee rankings")
    if status == "ready":
        if not sources:
            errors.append("ready briefs require at least one verified source")
        if not clusters:
            errors.append("ready briefs require at least one query cluster")
        if not gaps:
            errors.append("ready briefs require at least one evidence-backed content gap")
        if not page_plan:
            errors.append("ready briefs require a page plan")
        if not data.get("measurement_plan"):
            errors.append("ready briefs require a measurement plan")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Search Content Brief v1 JSON file.")
    parser.add_argument("brief", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.brief.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(payload)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

