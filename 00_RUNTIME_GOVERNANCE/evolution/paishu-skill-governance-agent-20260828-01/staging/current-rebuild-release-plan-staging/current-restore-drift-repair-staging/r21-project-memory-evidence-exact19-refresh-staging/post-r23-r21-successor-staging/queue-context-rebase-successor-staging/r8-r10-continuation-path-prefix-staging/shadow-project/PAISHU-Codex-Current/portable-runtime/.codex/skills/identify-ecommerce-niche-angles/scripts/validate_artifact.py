#!/usr/bin/env python3
"""Validate a niche-entry-map artifact and, when supplied, its review-pain-map."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "commerce-content-pipeline/v1"
ARTIFACT_TYPE = "niche-entry-map"
UPSTREAM_TYPE = "review-pain-map"
STATUSES = {"ready", "needs-input", "needs-review"}
CONFIDENCE = {"supported", "mixed", "insufficient"}
KEBAB_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
UUID_ID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)
ENVELOPE_KEYS = {
    "schema_version",
    "artifact_type",
    "artifact_id",
    "source_refs",
    "assumptions",
    "unknowns",
    "warnings",
    "status",
    "payload",
}


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _valid_artifact_id(value: Any) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= 128
        and bool(KEBAB_ID.fullmatch(value) or UUID_ID.fullmatch(value))
    )


def _string_list(
    value: Any, path: str, errors: list[str], *, allow_empty: bool = True
) -> list[str]:
    if not isinstance(value, list):
        errors.append(f"{path} must be an array")
        return []
    if not allow_empty and not value:
        errors.append(f"{path} must not be empty")
    valid: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            errors.append(f"{path}[{index}] must be a non-empty string")
        else:
            valid.append(item)
    if len(valid) != len(set(valid)):
        errors.append(f"{path} must not contain duplicates")
    return valid


def _upstream_reference(upstream: dict[str, Any]) -> str:
    return f"artifact:{UPSTREAM_TYPE}:{upstream.get('artifact_id', '')}"


def _validate_upstream(
    upstream: Any, errors: list[str]
) -> dict[str, dict[str, Any]]:
    if not isinstance(upstream, dict):
        errors.append("upstream artifact must be a JSON object")
        return {}
    if upstream.get("schema_version") != SCHEMA_VERSION:
        errors.append("upstream schema_version is incompatible")
    if upstream.get("artifact_type") != UPSTREAM_TYPE:
        errors.append(f"upstream artifact_type must equal {UPSTREAM_TYPE}")
    if not _valid_artifact_id(upstream.get("artifact_id")):
        errors.append(
            "upstream artifact_id must be lowercase kebab-case or RFC 4122 UUID"
        )
    if upstream.get("status") != "ready":
        errors.append("upstream status must be ready for composed execution")
    upstream_source_refs = set(
        _string_list(
            upstream.get("source_refs"),
            "upstream source_refs",
            errors,
            allow_empty=False,
        )
    )
    payload = upstream.get("payload")
    if not isinstance(payload, dict) or not isinstance(payload.get("themes"), list):
        errors.append("upstream payload.themes must be an array")
        return {}
    themes: dict[str, dict[str, Any]] = {}
    all_theme_sources: set[str] = set()
    for index, theme in enumerate(payload["themes"]):
        if not isinstance(theme, dict):
            errors.append(f"upstream payload.themes[{index}] must be an object")
            continue
        theme_id = theme.get("theme_id")
        if not isinstance(theme_id, str) or not theme_id.strip():
            errors.append(f"upstream payload.themes[{index}].theme_id is invalid")
        elif theme_id in themes:
            errors.append(f"upstream theme_id {theme_id} is duplicated")
        for key in ("frequency", "evidence_quotes", "source_refs"):
            if key not in theme:
                errors.append(f"upstream theme {theme_id!r} missing {key}")
        frequency = theme.get("frequency")
        if not _is_int(frequency) or frequency < 1:
            errors.append(f"upstream theme {theme_id!r} has invalid frequency")
        theme_sources = set(
            _string_list(
                theme.get("source_refs"),
                f"upstream payload.themes[{index}].source_refs",
                errors,
                allow_empty=False,
            )
        )
        all_theme_sources.update(theme_sources)
        evidence = theme.get("evidence_quotes")
        evidence_pairs: set[tuple[str, str]] = set()
        evidence_sources: set[str] = set()
        review_unit_ids: set[str] = set()
        if not isinstance(evidence, list) or not evidence:
            errors.append(
                f"upstream payload.themes[{index}].evidence_quotes must be a non-empty array"
            )
        else:
            for evidence_index, item in enumerate(evidence):
                path = (
                    f"upstream payload.themes[{index}].evidence_quotes"
                    f"[{evidence_index}]"
                )
                if not isinstance(item, dict):
                    errors.append(f"{path} must be an object")
                    continue
                quote = item.get("quote")
                source_ref = item.get("source_ref")
                review_unit_id = item.get("review_unit_id")
                if not isinstance(quote, str) or not quote.strip():
                    errors.append(f"{path}.quote must be a non-empty string")
                if not isinstance(source_ref, str) or not source_ref.strip():
                    errors.append(f"{path}.source_ref must be a non-empty string")
                if not isinstance(review_unit_id, str) or not review_unit_id.strip():
                    errors.append(f"{path}.review_unit_id must be a non-empty string")
                elif review_unit_id in review_unit_ids:
                    errors.append(
                        f"upstream theme {theme_id!r} repeats review_unit_id "
                        f"{review_unit_id}"
                    )
                else:
                    review_unit_ids.add(review_unit_id)
                if (
                    isinstance(quote, str)
                    and quote.strip()
                    and isinstance(source_ref, str)
                    and source_ref.strip()
                ):
                    evidence_pairs.add((quote, source_ref))
                    evidence_sources.add(source_ref)
        if not evidence_sources.issubset(theme_sources):
            errors.append(
                f"upstream theme {theme_id!r} source_refs must cover evidence sources"
            )
        if _is_int(frequency) and frequency != len(review_unit_ids):
            errors.append(
                f"upstream theme {theme_id!r} frequency must equal unique "
                "evidence review_unit_id count"
            )
        if (
            isinstance(theme_id, str)
            and theme_id.strip()
            and theme_id not in themes
            and _is_int(frequency)
            and frequency >= 1
        ):
            themes[theme_id] = {
                "frequency": frequency,
                "source_refs": theme_sources,
                "evidence_pairs": evidence_pairs,
            }
    if not all_theme_sources.issubset(upstream_source_refs):
        errors.append("upstream envelope source_refs must cover theme sources")
    return themes


def validate_document(data: Any, upstream: Any | None = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["artifact must be a JSON object"]

    missing = sorted(ENVELOPE_KEYS - data.keys())
    if missing:
        errors.append("missing envelope keys: " + ", ".join(missing))
    unexpected = sorted(data.keys() - ENVELOPE_KEYS)
    if unexpected:
        errors.append("unexpected envelope keys: " + ", ".join(unexpected))
    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must equal {SCHEMA_VERSION}")
    if data.get("artifact_type") != ARTIFACT_TYPE:
        errors.append(f"artifact_type must equal {ARTIFACT_TYPE}")
    if not _valid_artifact_id(data.get("artifact_id")):
        errors.append("artifact_id must be lowercase kebab-case or RFC 4122 UUID")
    status = data.get("status")
    if status not in STATUSES:
        errors.append("status is invalid")

    source_refs = _string_list(
        data.get("source_refs"),
        "source_refs",
        errors,
        allow_empty=status == "needs-input",
    )
    for field in ("assumptions", "unknowns", "warnings"):
        _string_list(data.get(field), field, errors)
    if status in {"needs-input", "needs-review"} and not (
        data.get("unknowns") or data.get("warnings")
    ):
        errors.append(f"{status} artifact must explain its limitation")

    upstream_themes: dict[str, dict[str, Any]] | None = None
    upstream_refs = [ref for ref in source_refs if ref.startswith(f"artifact:{UPSTREAM_TYPE}:")]
    if upstream is not None:
        upstream_themes = _validate_upstream(upstream, errors)
        expected_ref = _upstream_reference(upstream) if isinstance(upstream, dict) else ""
        if expected_ref and expected_ref not in source_refs:
            errors.append(f"source_refs must include upstream reference {expected_ref}")
    elif upstream_refs:
        errors.append("an upstream reference requires --upstream validation")

    payload = data.get("payload")
    if not isinstance(payload, dict):
        errors.append("payload must be an object")
        return errors
    required_payload = {
        "product_name",
        "audience_scope",
        "pain_concentration",
        "emotion_evidence",
        "competitor_scenes",
        "candidate_count",
        "entries",
    }
    missing_payload = sorted(required_payload - payload.keys())
    if missing_payload:
        errors.append("missing payload keys: " + ", ".join(missing_payload))

    for field in ("product_name", "audience_scope"):
        value = payload.get(field)
        if not isinstance(value, str):
            errors.append(f"payload.{field} must be a string")
        elif status != "needs-input" and not value.strip():
            errors.append(f"payload.{field} must not be empty")

    all_nested_sources: set[str] = set()

    concentration = payload.get("pain_concentration")
    if not isinstance(concentration, list):
        errors.append("payload.pain_concentration must be an array")
        concentration = []
    if status in {"ready", "needs-review"} and not concentration:
        errors.append(f"{status} artifact must include pain_concentration")
    concentration_ids: set[str] = set()
    has_unknown_frequency = False
    for index, item in enumerate(concentration):
        path = f"payload.pain_concentration[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{path} must be an object")
            continue
        missing_concentration = sorted(
            {"theme_id", "frequency", "observation", "source_refs"} - item.keys()
        )
        if missing_concentration:
            errors.append(
                f"{path} missing keys: " + ", ".join(missing_concentration)
            )
        theme_id = item.get("theme_id")
        if not isinstance(theme_id, str) or not theme_id.strip():
            errors.append(f"{path}.theme_id must be a non-empty string")
        elif theme_id in concentration_ids:
            errors.append(f"{path}.theme_id must be unique")
        else:
            concentration_ids.add(theme_id)
        frequency = item.get("frequency")
        if upstream_themes is not None:
            if not _is_int(frequency) or frequency < 1:
                errors.append(
                    f"{path}.frequency must be a positive integer in composed mode"
                )
        elif frequency is None:
            has_unknown_frequency = True
        elif not _is_int(frequency) or frequency < 1:
            errors.append(
                f"{path}.frequency must be null or a positive integer in standalone mode"
            )
        if not isinstance(item.get("observation"), str) or not item.get(
            "observation", ""
        ).strip():
            errors.append(f"{path}.observation must be a non-empty string")
        concentration_sources = set(
            _string_list(
                item.get("source_refs"),
                f"{path}.source_refs",
                errors,
                allow_empty=False,
            )
        )
        all_nested_sources.update(concentration_sources)
        if upstream_themes is not None and theme_id in upstream_themes:
            expected_sources = upstream_themes[theme_id]["source_refs"]
            if concentration_sources != expected_sources:
                errors.append(
                    f"{path}.source_refs must exactly match upstream theme sources"
                )
    if upstream_themes is not None and not concentration_ids.issubset(upstream_themes):
        errors.append("pain_concentration theme_id values must exist in upstream themes")
    if upstream_themes is not None:
        for item in concentration:
            if not isinstance(item, dict):
                continue
            theme_id = item.get("theme_id")
            if (
                theme_id in upstream_themes
                and item.get("frequency") != upstream_themes[theme_id]["frequency"]
            ):
                errors.append(
                    f"pain_concentration frequency for {theme_id} must match upstream"
                )
    frequency_disclosures = [
        item
        for field in (data.get("unknowns"), data.get("warnings"))
        if isinstance(field, list)
        for item in field
        if isinstance(item, str)
        and ("frequency" in item.lower() or "频次" in item)
    ]
    if has_unknown_frequency and not frequency_disclosures:
        errors.append(
            "standalone null frequency must be disclosed in unknowns or warnings"
        )

    emotion_evidence = payload.get("emotion_evidence")
    if not isinstance(emotion_evidence, list):
        errors.append("payload.emotion_evidence must be an array")
        emotion_evidence = []
    for index, item in enumerate(emotion_evidence):
        path = f"payload.emotion_evidence[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{path} must be an object")
            continue
        for field in ("theme_id", "quote", "signal", "source_ref"):
            if not isinstance(item.get(field), str) or not item.get(field, "").strip():
                errors.append(f"{path}.{field} must be a non-empty string")
        if item.get("theme_id") not in concentration_ids:
            errors.append(f"{path}.theme_id must exist in pain_concentration")
        if upstream_themes is not None and item.get("theme_id") not in upstream_themes:
            errors.append(f"{path}.theme_id must exist in upstream themes")
        source_ref = item.get("source_ref")
        if isinstance(source_ref, str) and source_ref.strip():
            all_nested_sources.add(source_ref)
        if upstream_themes is not None and item.get("theme_id") in upstream_themes:
            pair = (item.get("quote"), item.get("source_ref"))
            if pair not in upstream_themes[item["theme_id"]]["evidence_pairs"]:
                errors.append(
                    f"{path}.quote and source_ref must exactly match upstream evidence"
                )

    competitor_scenes = payload.get("competitor_scenes")
    if not isinstance(competitor_scenes, list):
        errors.append("payload.competitor_scenes must be an array")
        competitor_scenes = []
    if status in {"ready", "needs-review"} and not competitor_scenes:
        errors.append(f"{status} artifact must include competitor_scenes")
    for index, scene in enumerate(competitor_scenes):
        path = f"payload.competitor_scenes[{index}]"
        if not isinstance(scene, dict):
            errors.append(f"{path} must be an object")
            continue
        for field in ("competitor_ref", "scene"):
            if not isinstance(scene.get(field), str) or not scene.get(field, "").strip():
                errors.append(f"{path}.{field} must be a non-empty string")
        scene_sources = _string_list(
            scene.get("source_refs"), f"{path}.source_refs", errors, allow_empty=False
        )
        all_nested_sources.update(scene_sources)

    candidate_count = payload.get("candidate_count")
    if not _is_int(candidate_count) or candidate_count < 0:
        errors.append("payload.candidate_count must be a non-negative integer")
    entries = payload.get("entries")
    if not isinstance(entries, list):
        errors.append("payload.entries must be an array")
        return errors
    if len(entries) > 3:
        errors.append("payload.entries must contain at most three candidates")
    if _is_int(candidate_count) and candidate_count != len(entries):
        errors.append("payload.candidate_count must equal len(payload.entries)")
    if status in {"ready", "needs-review"} and not entries:
        errors.append(f"{status} artifact must contain at least one candidate")
    if status == "needs-input" and entries:
        errors.append("needs-input artifact must not contain asserted candidates")
    if status == "needs-input" and (concentration or emotion_evidence or competitor_scenes):
        errors.append("needs-input artifact must not contain asserted analysis")

    entry_ids: set[str] = set()
    for index, entry in enumerate(entries):
        path = f"payload.entries[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{path} must be an object")
            continue
        required = {
            "entry_id",
            "target_segment",
            "segment_dimensions",
            "core_pain",
            "evidence_theme_ids",
            "evidence_quotes",
            "competitor_reference",
            "differentiation",
            "source_refs",
            "confidence",
        }
        missing_entry = sorted(required - entry.keys())
        if missing_entry:
            errors.append(f"{path} missing keys: " + ", ".join(missing_entry))
        entry_id = entry.get("entry_id")
        if not isinstance(entry_id, str) or not entry_id.strip():
            errors.append(f"{path}.entry_id must be a non-empty string")
        elif entry_id in entry_ids:
            errors.append(f"{path}.entry_id must be unique")
        else:
            entry_ids.add(entry_id)
        for field in ("target_segment", "core_pain", "differentiation"):
            if not isinstance(entry.get(field), str) or not entry.get(field, "").strip():
                errors.append(f"{path}.{field} must be a non-empty string")
        dimensions = _string_list(
            entry.get("segment_dimensions"),
            f"{path}.segment_dimensions",
            errors,
            allow_empty=False,
        )
        if not 2 <= len(dimensions) <= 4:
            errors.append(f"{path}.segment_dimensions must contain 2 to 4 items")
        theme_ids = _string_list(
            entry.get("evidence_theme_ids"),
            f"{path}.evidence_theme_ids",
            errors,
            allow_empty=False,
        )
        if not set(theme_ids).issubset(concentration_ids):
            errors.append(f"{path}.evidence_theme_ids must exist in pain_concentration")
        if upstream_themes is not None and not set(theme_ids).issubset(upstream_themes):
            errors.append(f"{path}.evidence_theme_ids must exist in upstream themes")
        if entry.get("confidence") not in CONFIDENCE:
            errors.append(f"{path}.confidence is invalid")
        entry_sources = _string_list(
            entry.get("source_refs"), f"{path}.source_refs", errors, allow_empty=False
        )
        all_nested_sources.update(entry_sources)

        evidence = entry.get("evidence_quotes")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{path}.evidence_quotes must be a non-empty array")
            evidence = []
        evidence_sources: set[str] = set()
        for evidence_index, item in enumerate(evidence):
            evidence_path = f"{path}.evidence_quotes[{evidence_index}]"
            if not isinstance(item, dict):
                errors.append(f"{evidence_path} must be an object")
                continue
            for field in ("quote", "theme_id", "source_ref"):
                if not isinstance(item.get(field), str) or not item.get(field, "").strip():
                    errors.append(f"{evidence_path}.{field} must be a non-empty string")
            if item.get("theme_id") not in theme_ids:
                errors.append(f"{evidence_path}.theme_id must be listed in evidence_theme_ids")
            source_ref = item.get("source_ref")
            if isinstance(source_ref, str) and source_ref.strip():
                evidence_sources.add(source_ref)
            if upstream_themes is not None and item.get("theme_id") in upstream_themes:
                pair = (item.get("quote"), item.get("source_ref"))
                if pair not in upstream_themes[item["theme_id"]]["evidence_pairs"]:
                    errors.append(
                        f"{evidence_path}.quote and source_ref must exactly match upstream evidence"
                    )

        competitor = entry.get("competitor_reference")
        competitor_sources: set[str] = set()
        if not isinstance(competitor, dict):
            errors.append(f"{path}.competitor_reference must be an object")
        else:
            for field in ("scene", "coverage_gap"):
                if not isinstance(competitor.get(field), str) or not competitor.get(
                    field, ""
                ).strip():
                    errors.append(
                        f"{path}.competitor_reference.{field} must be a non-empty string"
                    )
            competitor_sources.update(
                _string_list(
                    competitor.get("source_refs"),
                    f"{path}.competitor_reference.source_refs",
                    errors,
                    allow_empty=False,
                )
            )
        if not (evidence_sources | competitor_sources).issubset(set(entry_sources)):
            errors.append(f"{path}.source_refs must cover evidence and competitor sources")

    if not all_nested_sources.issubset(set(source_refs)):
        errors.append("envelope source_refs must cover every nested source_ref")
    return errors


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--upstream", type=Path)
    args = parser.parse_args()
    try:
        data = _load(args.artifact)
        upstream = _load(args.upstream) if args.upstream else None
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    errors = validate_document(data, upstream)
    if errors:
        for error in errors:
            print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print(f"VALID {ARTIFACT_TYPE}: {data['artifact_id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
