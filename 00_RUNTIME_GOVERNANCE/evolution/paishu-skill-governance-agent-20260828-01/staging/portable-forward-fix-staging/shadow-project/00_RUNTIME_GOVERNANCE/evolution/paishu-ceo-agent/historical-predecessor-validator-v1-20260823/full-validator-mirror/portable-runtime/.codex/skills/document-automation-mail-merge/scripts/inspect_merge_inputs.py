#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path


PLACEHOLDER = re.compile(r"{{\s*([A-Za-z_][A-Za-z0-9_.-]*)\s*}}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def inspect(template: Path, data_source: Path, key_field: str, required: list[str], classification: str) -> dict:
    template_text = template.read_text(encoding="utf-8")
    placeholders = sorted(set(PLACEHOLDER.findall(template_text)))
    with data_source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = list(reader)

    required_fields = sorted(set([key_field, *required]))
    errors: list[str] = []
    missing_template_fields = sorted(set(placeholders) - set(fields))
    missing_required_headers = sorted(set(required_fields) - set(fields))
    if missing_template_fields:
        errors.append(f"template fields absent from CSV: {missing_template_fields}")
    if missing_required_headers:
        errors.append(f"required headers absent from CSV: {missing_required_headers}")

    keys: list[str] = []
    for row_number, row in enumerate(rows, start=2):
        key = (row.get(key_field) or "").strip()
        if not key:
            errors.append(f"row {row_number}: empty key_field {key_field}")
        else:
            keys.append(key)
        for field in required_fields:
            if field in fields and not (row.get(field) or "").strip():
                errors.append(f"row {row_number}: empty required field {field}")

    counts: dict[str, int] = {}
    for key in keys:
        counts[key] = counts.get(key, 0) + 1
    duplicate_keys = sorted(key for key, count in counts.items() if count > 1)
    if duplicate_keys:
        errors.append(f"duplicate keys: {duplicate_keys}")

    return {
        "schema_version": "document-merge-plan/v1",
        "status": "blocked" if errors else "validated",
        "batch_id": f"{data_source.stem}-{template.stem}",
        "template": {"reference": str(template), "sha256": sha256(template), "format": template.suffix.lstrip(".") or "text"},
        "data_source": {"reference": str(data_source), "sha256": sha256(data_source), "format": "csv"},
        "key_field": key_field,
        "record_count": len(rows),
        "available_fields": fields,
        "placeholders": placeholders,
        "required_fields": required_fields,
        "output_pattern": "{key}-merged" + (template.suffix or ".txt"),
        "sample_ids": keys[:5],
        "duplicate_keys": duplicate_keys,
        "validation_errors": errors,
        "outputs": [],
        "privacy": {"classification": classification, "allowed_fields": fields, "retention": "define-before-generation"},
        "delivery": {"mode": "local-files", "authorized": False, "provider": "", "recipient_field": "", "idempotency_key": ""},
        "receipt_count": 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect a UTF-8 text template and CSV merge source.")
    parser.add_argument("template", type=Path)
    parser.add_argument("data_source", type=Path)
    parser.add_argument("--key-field", required=True)
    parser.add_argument("--required", action="append", default=[])
    parser.add_argument("--classification", default="internal")
    args = parser.parse_args()
    try:
        result = inspect(args.template, args.data_source, args.key_field, args.required, args.classification)
    except (OSError, UnicodeError, csv.Error) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "validated" else 1


if __name__ == "__main__":
    raise SystemExit(main())

