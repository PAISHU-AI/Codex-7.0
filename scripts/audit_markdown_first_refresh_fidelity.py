#!/usr/bin/env python3
"""Prove legacy Markdown body fidelity for the accepted refresh mapping."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_knowledge_refresh_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/markdown-first-refresh-fidelity-v1"
PILOT_IDS = {
    "KB-65-AGENT-PROMPT-INTAKE-SOP",
    "KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP",
    "KB-51-AI-PROJECT-REVIEW-CARDS",
    "KB-53-ECOMMERCE-OPERATIONS-FAQ",
}

MIGRATION_CANDIDATE_BLOCK = """\n\n## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh."""
HISTORICAL_UNKNOWN_HASH_META = "<!-- PAISHU_META updated_at=2026-08-05T23:04:36+08:00 last_verified_at=2026-08-05T23:04:36+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->"


class FidelityError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise FidelityError(message)


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def load(path: Path) -> dict:
    require(path.is_file() and not path.is_symlink(), "mapping missing or symlinked")
    raw = path.read_bytes()
    value = json.loads(raw.decode("utf-8"))
    require(isinstance(value, dict), "mapping must be an object")
    return value


def extract_core(text: str) -> str:
    marker = "## Core knowledge\n\n"
    boundary = "\n\n## Evidence and source mapping"
    require(text.count(marker) == 1, "knowledge document requires one Core knowledge section")
    core = text.split(marker, 1)[1]
    require(boundary in core, "knowledge document lacks evidence boundary")
    return core.split(boundary, 1)[0].rstrip("\n")


def coherent_governance_state(metadata: dict) -> bool:
    """Permit either the original pending state or a completed governed review."""
    status = metadata.get("status")
    freshness = metadata.get("freshness_status")
    verified = str(metadata.get("last_verified_at", "")).casefold()
    if status == "review" and freshness == "pending_review":
        return verified in {"null", "none", "~", ""}
    if status == "active" and freshness == "current":
        return verified not in {"null", "none", "~", ""}
    return False


def semantic_core(text: str) -> str:
    """Exclude the fixed migration-state wrapper from knowledge-body fidelity."""
    return text.replace(MIGRATION_CANDIDATE_BLOCK, "").replace(
        HISTORICAL_UNKNOWN_HASH_META, "").rstrip("\n")


def audit(root: Path, mapping_path: Path, business_date: str) -> dict:
    mapping = load(mapping_path)
    require(mapping.get("schema_version") == "paishu/global-knowledge-semantic-mapping-v1",
            "mapping schema mismatch")
    require(mapping.get("business_date") == business_date and mapping.get("mutation_authority") is False,
            "mapping date or mutation boundary mismatch")
    current = ledger.build_ledger(root, business_date)
    legacy_rows = {row["asset_path"]: row for row in current["assets"]}
    expected_ids, rows, errors = set(), [], []
    for asset in mapping["assets"]:
        legacy = asset["legacy_path"]
        if asset["disposition"] not in {"migrate", "merge"}:
            require(not asset["documents"], "non-KB disposition unexpectedly has documents")
            continue
        if legacy_rows.get(legacy, {}).get("asset_tree_sha256") != asset["legacy_tree_sha256"]:
            errors.append(legacy + ":legacy_tree_drift")
            continue
        for doc in asset["documents"]:
            knowledge_id = doc["final_knowledge_id"]
            expected_ids.add(knowledge_id)
            legacy_path = root / legacy / doc["legacy_kb_path"]
            target = root / doc["target_document_path"]
            item_errors = []
            if not legacy_path.is_file() or legacy_path.is_symlink():
                item_errors.append("legacy_missing")
            elif validator.sha256_file(legacy_path) != doc["legacy_kb_sha256"]:
                item_errors.append("legacy_hash_drift")
            if not target.is_file() or target.is_symlink():
                item_errors.append("target_missing")
            metadata = {}
            if not item_errors:
                try:
                    metadata = validator.parse_frontmatter(target)
                    legacy_body = legacy_path.read_text(encoding="utf-8").rstrip("\n")
                    landed_body = extract_core(target.read_text(encoding="utf-8"))
                    if sha256_bytes(semantic_core(legacy_body).encode("utf-8")) != sha256_bytes(semantic_core(landed_body).encode("utf-8")):
                        item_errors.append("core_body_mismatch")
                    if metadata.get("knowledge_id") != knowledge_id or metadata.get("id") != knowledge_id:
                        item_errors.append("identity_mismatch")
                    if not coherent_governance_state(metadata):
                        item_errors.append("governance_state_incoherent")
                    source_ref = metadata.get("source_ref", "")
                    if not source_ref or not (target.parents[1] / source_ref).is_file():
                        item_errors.append("source_ref_missing")
                except (OSError, UnicodeError, ValueError, FidelityError) as exc:
                    item_errors.append("parse_or_structure:" + str(exc))
            errors.extend(doc["target_document_path"] + ":" + issue for issue in item_errors)
            rows.append({"knowledge_id": knowledge_id, "legacy_asset": legacy,
                         "legacy_kb_path": doc["legacy_kb_path"],
                         "target_document_path": doc["target_document_path"],
                         "legacy_kb_sha256": doc["legacy_kb_sha256"],
                         "core_body_fidelity": not item_errors,
                         "errors": item_errors})
    landed_ids = set()
    for asset in validator.discover_assets(root):
        for path in (asset / validator.KNOWLEDGE_DIR).rglob("*.md"):
            landed_ids.add(validator.parse_frontmatter(path)["knowledge_id"])
    if landed_ids != expected_ids | PILOT_IDS:
        errors.append("global_knowledge_id_set_mismatch")
    return {"schema_version": SCHEMA, "ok": not errors, "business_date": business_date,
            "mapping_sha256": "sha256:" + hashlib.sha256(mapping_path.read_bytes()).hexdigest(),
            "legacy_ledger_digest": current["ledger_digest"],
            "mapped_documents": len(rows), "pilot_documents_separately_accepted": len(PILOT_IDS),
            "total_landed_documents": len(landed_ids),
            "core_body_fidelity_passed": sum(row["core_body_fidelity"] for row in rows),
            "failed": len(errors), "errors": errors, "rows": rows,
            "boundary": "mechanical identity/body/source-reference fidelity; not applicability verification"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--business-date", required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = audit(args.root.resolve(), args.mapping.resolve(), args.business_date)
        text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            require(not args.output.exists(), "output already exists")
            args.output.write_text(text, encoding="utf-8")
        print(text, end="")
        return 0 if result["ok"] else 1
    except (FidelityError, ledger.LedgerError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("fidelity audit refused: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
