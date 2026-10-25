#!/usr/bin/env python3
"""Validate hash-bound review receipts and fail closed on incomplete acceptance."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_review_receipt_templates as templates
from scripts import validate_markdown_first_knowledge_assets as validator


DECISIONS = {"pending", "keep_review", "accept_active", "deprecate", "request_source"}


class ReceiptValidationError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReceiptValidationError(message)


def valid_date(value: object) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try: date.fromisoformat(value)
    except ValueError: return False
    return True


def validate(root: Path, receipt_root: Path, catalog_path: Path) -> dict:
    manifest = json.loads((receipt_root / "manifest.json").read_text(encoding="utf-8"))
    require(manifest.get("schema_version") == "paishu/markdown-first-review-receipt-template-manifest-v1",
            "manifest schema mismatch")
    catalog_hash = validator.sha256_file(catalog_path)
    ids, decisions, errors = set(), Counter(), []
    source_indexes: dict[str, dict[str, dict[str, str]]] = {}
    for item in manifest["templates"]:
        path = receipt_root / item["file"]
        try:
            receipt = json.loads(path.read_text(encoding="utf-8"))
            require(receipt.get("schema_version") == templates.SCHEMA and receipt.get("mutation_authority") is False,
                    "receipt schema or mutation boundary mismatch")
            require(receipt.get("expected_catalog_sha256") == catalog_hash, "catalog hash drift")
            for row in receipt["documents"]:
                kid = row["knowledge_id"]
                require(kid not in ids, "duplicate knowledge ID")
                ids.add(kid)
                document = root / row["document_path"]
                require(document.is_file() and validator.sha256_file(document) == row["expected_document_sha256"],
                        "document hash drift")
                require(row.get("required_owner") == templates.KNOWLEDGE_BASE_OWNER,
                        "required owner contract mismatch")
                require(validator.parse_frontmatter(document).get("owner") == row["required_owner"],
                        "knowledge document owner drift")
                for source in row["expected_sources"]:
                    asset_path, source_id = source["global_source_key"].rsplit("#", 1)
                    if asset_path not in source_indexes:
                        index = validator.parse_markdown_table(
                            root / asset_path / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md",
                            validator.INDEX_COLUMNS["SOURCE_INDEX.md"])
                        source_indexes[asset_path] = {validator.clean_cell(entry["source_id"]): entry for entry in index}
                    source_row = source_indexes[asset_path].get(source_id)
                    require(source_row is not None, "source binding missing")
                    source_path = root / asset_path / validator.clean_cell(source_row["relative_path"])
                    require(source_path.is_file() and validator.sha256_file(source_path) == source["expected_sha256"],
                            "source hash drift")
                decision = row["decision"]
                require(decision in DECISIONS, "invalid decision")
                decisions[decision] += 1
                if decision == "accept_active":
                    require(isinstance(row["reviewer"], str) and row["reviewer"].strip(), "active decision lacks reviewer")
                    require(valid_date(row["reviewed_at"]), "active decision lacks review date")
                    require(row["source_verified"] is True and row["applicability_verified"] is True,
                            "active decision lacks source/applicability verification")
                    require(valid_date(row["approved_source_date"]), "active decision lacks approved source date")
                    require(all(value in {True, "not_required"} for value in row["required_resolutions"].values()),
                            "active decision has unresolved diagnostic gate")
        except (OSError, UnicodeError, ValueError, KeyError, TypeError, ReceiptValidationError) as exc:
            errors.append(item.get("batch_id", "unknown") + ":" + str(exc))
    require(len(ids) == manifest["document_count"], "receipt coverage mismatch")
    ready = decisions["accept_active"] if not errors else 0
    return {"schema_version": "paishu/markdown-first-review-receipt-validation-v1",
            "ok": not errors, "document_count": len(ids), "decision_counts": dict(decisions),
            "accept_active_ready": ready, "errors": errors, "mutation_authority": False,
            "boundary": "receipt validation only; no knowledge/current/vector mutation"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--receipts", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = validate(args.root.resolve(), args.receipts.resolve(), args.catalog.resolve())
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0 if result["ok"] else 1
    except (ReceiptValidationError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("review receipt validation refused: " + str(exc), file=sys.stderr); return 2


if __name__ == "__main__":
    raise SystemExit(main())
