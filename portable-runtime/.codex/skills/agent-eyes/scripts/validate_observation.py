#!/usr/bin/env python3
"""Validate Agent Eyes snapshots offline. Does not observe, fetch evidence or act.

Exit codes: 0 valid; 1 contract invalid; 2 input/dependency/schema/runtime error.
Only reads the explicitly supplied JSON files and the bundled local schema.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

MAX_BYTES = 2 * 1024 * 1024
MAX_DEPTH = 64
SCHEMA_PATH = Path(__file__).resolve().parents[1] / "assets" / "observation.schema.json"
TIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})$")


def timestamp(value: str | None) -> datetime | None:
    if value is None:
        return None
    if not isinstance(value, str) or not TIME_RE.fullmatch(value):
        raise ValueError("Timestamp requires an explicit timezone and canonical ISO syntax")
    if not value.endswith("Z"):
        offset_hours, offset_minutes = int(value[-5:-3]), int(value[-2:])
        if offset_hours > 23 or offset_minutes > 59:
            raise ValueError("Timestamp timezone offset is out of range")
    if value.endswith("-00:00"):
        raise ValueError("Unknown local timezone offset is not supported; use null")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise ValueError("Timestamp timezone is missing")
    return result


def _check_tree(value: Any, depth: int = 0) -> None:
    if depth > MAX_DEPTH:
        raise ValueError("JSON exceeds maximum nesting depth")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Non-finite numbers are not permitted")
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str):
                raise ValueError("JSON object keys must be strings")
            _check_tree(child, depth + 1)
    elif isinstance(value, list):
        for child in value:
            _check_tree(child, depth + 1)
    elif value is not None and not isinstance(value, (str, int, float, bool)):
        raise ValueError("Unsupported non-JSON value")


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object key")
        result[key] = value
    return result


def _constant(_: str) -> None:
    raise ValueError("Non-standard JSON numeric constant")


def load_document(path: Path) -> Any:
    """Read a bounded UTF-8 JSON regular file; never follow an evidence reference."""
    path = Path(path)
    if path.is_symlink():
        raise ValueError("Direct input symlinks are not accepted")
    if not path.is_file():
        raise OSError("Input must be an existing regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("JSON exceeds 2 MiB input limit")
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_object, parse_constant=_constant)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("Input is not valid bounded UTF-8 JSON") from exc
    _check_tree(data)
    return data


def _schema_validator():
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError as exc:
        raise RuntimeError("Missing dependency: install requirements.txt in an authorized environment") from exc
    schema = load_document(SCHEMA_PATH)
    Draft202012Validator.check_schema(schema)
    checker = FormatChecker()

    @checker.checks("date-time", raises=(ValueError, TypeError, OverflowError))
    def valid_timestamp(value):
        return not isinstance(value, str) or timestamp(value) is not None

    return Draft202012Validator(schema, format_checker=checker)


def _index(entries: list[dict[str, Any]], label: str, errors: list[str]) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for item in entries:
        if item["id"] in indexed:
            errors.append(f"{label}: duplicate id")
        indexed[item["id"]] = item
    return indexed


def _key(fact: dict[str, Any]) -> tuple[str, str]:
    return fact["subject"], fact["predicate"]


def _core(data: Any, validator) -> list[str]:
    try:
        _check_tree(data)
    except (ValueError, RecursionError) as exc:
        return [str(exc)]
    # Avoid echoing instance values; validation errors may otherwise leak secrets.
    errors = [f"schema:/{'/'.join(map(str, e.absolute_path))}: {e.validator}" for e in validator.iter_errors(data)]
    if errors:
        return errors[:100]
    maps = {name: _index(data[name], name, errors) for name in ("capabilities", "sources", "evidence", "facts", "inferences")}
    sources, evidence, facts = maps["sources"], maps["evidence"], maps["facts"]
    if len({_key(f) for f in data["facts"]}) != len(data["facts"]):
        errors.append("facts: duplicate subject/predicate; qualify conflicting source reports")
    for cap in data["capabilities"]:
        if cap["availability"] == "available" and (not cap["tool"] or cap["read_only"] is not True):
            errors.append("capabilities: available requires an actual binding and read_only=true")
    generated = timestamp(data["generated_at"])
    age = data["scope"]["max_age_seconds"]
    if data["scope"]["time_mode"] == "current" and age is None:
        errors.append("scope: current time mode requires max_age_seconds")
    for source in data["sources"]:
        acquired, content = timestamp(source["acquired_at"]), timestamp(source["content_at"])
        if acquired and generated and acquired > generated:
            errors.append("sources: acquired_at is after generated_at")
        if content and acquired and content > acquired:
            errors.append("sources: content_at is after acquired_at")
        if content and generated and content > generated:
            errors.append("sources: content_at is after generated_at")
        if source["freshness"] == "current":
            if not all((generated, acquired, content)) or age is None:
                errors.append("sources: current freshness requires known times and an age policy")
            elif not 0 <= (generated - content).total_seconds() <= age:
                errors.append("sources: current source is outside freshness window")
    for ev in data["evidence"]:
        if ev["source_id"] not in sources:
            errors.append("evidence: missing source_id")
        box = ev["bbox"]
        if box is not None:
            if sources.get(ev["source_id"], {}).get("kind") != "screenshot":
                errors.append("evidence: bbox requires a screenshot source")
            if box["x"] + box["width"] > box["image_width"] or box["y"] + box["height"] > box["image_height"]:
                errors.append("evidence: bbox exceeds image bounds")
    for fact in data["facts"]:
        for eid in fact["evidence_ids"]:
            if eid not in evidence:
                errors.append("facts: missing evidence id")
            elif data["status"] == "observed" and data["scope"]["time_mode"] == "current":
                src = sources.get(evidence[eid]["source_id"], {})
                if src.get("freshness") != "current":
                    errors.append("facts: complete current observation requires current supporting evidence")
    for inference in data["inferences"]:
        if any(fid not in facts for fid in inference["based_on"]):
            errors.append("inferences: missing supporting fact id")
    for risk in data["risks"]:
        if any(eid not in evidence for eid in risk["evidence_ids"]):
            errors.append("risks: missing evidence id")
    blocker = any(u["blocks_goal"] for u in data["unknowns"]) or any(r["severity"] == "blocking" for r in data["risks"])
    status = data["status"]
    if status == "observed" and (not facts or blocker):
        errors.append("status: observed requires facts and no unresolved goal blocker")
    if status == "partial" and (not facts or not blocker):
        errors.append("status: partial requires facts and an explicit unresolved blocker")
    if status == "blocked" and (facts or data["inferences"] or data["delta"]["changes"] or not blocker):
        errors.append("status: blocked requires no target facts/inferences/changes and an explicit blocker")
    delta = data["delta"]
    if delta["baseline_id"] is None and (delta["comparable"] or delta["changes"]):
        errors.append("delta: a comparison requires baseline_id")
    if not delta["comparable"] and delta["changes"]:
        errors.append("delta: incomparable observations cannot assert changes")
    keys = [_key(c) for c in delta["changes"]]
    if len(set(keys)) != len(keys):
        errors.append("delta: duplicate change key")
    return errors


def _equal(a: Any, b: Any) -> bool:
    # JSON booleans are not numbers, but 1 and 1.0 have the same numeric value.
    if isinstance(a, bool) != isinstance(b, bool):
        return False
    return a == b


def _support_times(document: dict[str, Any], fact: dict[str, Any], field: str) -> list[datetime]:
    evidence = {e["id"]: e for e in document["evidence"]}
    sources = {s["id"]: s for s in document["sources"]}
    result: list[datetime] = []
    for eid in fact["evidence_ids"]:
        value = timestamp(sources[evidence[eid]["source_id"]][field])
        if value is not None:
            result.append(value)
    return result


def _compare(current: dict[str, Any], previous: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    delta = current["delta"]
    if current["observation_id"] == previous["observation_id"]:
        errors.append("delta: current observation must have a new observation_id")
    if delta["baseline_id"] != previous["observation_id"]:
        errors.append("delta: baseline_id does not match supplied baseline")
    for field in ("targets", "exclusions"):
        if set(current["scope"][field]) != set(previous["scope"][field]):
            errors.append(f"delta: scope.{field} differs; observations are not comparable")
    if current["scope"]["time_mode"] != previous["scope"]["time_mode"]:
        errors.append("delta: time modes differ")
    now, before = timestamp(current["generated_at"]), timestamp(previous["generated_at"])
    if not now or not before or now <= before:
        errors.append("delta: known increasing observation timestamps are required")
    new = {f["id"]: f for f in current["facts"]}
    old = {f["id"]: f for f in previous["facts"]}
    new_keys, old_keys = {_key(f) for f in new.values()}, {_key(f) for f in old.values()}
    for change in delta["changes"]:
        key = _key(change)
        nf, of = new.get(change["current_fact_id"]), old.get(change["previous_fact_id"])
        kind = change["kind"]
        if kind == "value_changed":
            if not nf or not of or _key(nf) != key or _key(of) != key:
                errors.append("delta: value_changed requires matching old and current fact references")
            else:
                if _equal(nf["value"], of["value"]):
                    errors.append("delta: value_changed requires different values")
                for field in ("acquired_at", "content_at"):
                    new_times = _support_times(current, nf, field)
                    old_times = _support_times(previous, of, field)
                    if new_times and old_times and min(new_times) < max(old_times):
                        errors.append(f"delta: {field} for changed evidence goes backwards")
        elif kind == "newly_observed":
            if not nf or _key(nf) != key or change["previous_fact_id"] is not None or key in old_keys:
                errors.append("delta: newly_observed requires a current fact and no baseline key")
        elif kind == "not_observed":
            if not of or _key(of) != key or change["current_fact_id"] is not None or key in new_keys:
                errors.append("delta: not_observed requires a baseline fact and no current key")
    return errors


def validate(snapshot: Any, previous: Any = None) -> list[str]:
    """Return contract violations. Empty list is not proof of observational truth."""
    validator = _schema_validator()
    errors = _core(snapshot, validator)
    if errors:
        return errors
    delta = snapshot["delta"]
    if delta["comparable"]:
        if previous is None:
            return ["delta: comparable=true requires --previous with the actual baseline JSON"]
        baseline_errors = _core(previous, validator)
        if baseline_errors:
            return ["baseline: " + e for e in baseline_errors]
        errors.extend(_compare(snapshot, previous))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Snapshot JSON to validate (read only)")
    parser.add_argument("--previous", type=Path, help="Actual prior snapshot for a comparable delta")
    args = parser.parse_args(argv)
    try:
        current = load_document(args.snapshot)
        previous = load_document(args.previous) if args.previous else None
        errors = validate(current, previous)
    except (OSError, ValueError, RuntimeError, RecursionError) as exc:
        # Do not leak arbitrary source content, file paths or credentials in errors.
        print(json.dumps({"ok": False, "category": "input_or_environment", "errors": [str(exc) if isinstance(exc, (ValueError, RuntimeError)) else type(exc).__name__]}, ensure_ascii=False))
        return 2
    except Exception:
        print(json.dumps({"ok": False, "category": "validator_runtime", "errors": ["Validator or bundled schema failed; inspect the trusted package locally"]}))
        return 2
    print(json.dumps({"ok": not errors, "category": "observation_contract", "errors": errors, "limits": "Structure and consistency only; evidence truth, permissions and host behavior are not verified"}, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
