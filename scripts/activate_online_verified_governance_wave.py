#!/usr/bin/env python3
"""Activate three narrowly verified ecommerce governance documents."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as activation
from scripts import apply_global_source_date_candidates as tables
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import remove_active_candidate_boilerplate as boilerplate
from scripts import validate_markdown_first_knowledge_assets as validator


WAVE = {
    "KB-71-ECOMMERCE-PLATFORM-MATRIX-01-WEIXIN-SHOP-VS-MICROCOMMERCE-CE466662D1B1": {
        "asset": "70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix",
        "source_id": "SRC-20260921-004",
        "source_rel": "00_知识源文件_SOURCE/SRC-20260921-004/weixin-shop-official-verification.md",
        "diagnostic": "KQ2",
        "actions": {"confirm_rights_and_distribution_scope", "resolve_or_preserve_pending_markers"},
        "fields": {
            "known_gaps_preserved": "true",
            "verification_scope": "weixin_shop_official_identity_and_role_only",
            "use_policy": "qualified",
            "platform_rules_recheck": "required_at_point_of_use",
            "rights_term_scope": "internal_governance_boundary",
        },
    },
    "KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-COMPLIANCE-BOUNDARY-F16F22D2DDAE": {
        "asset": "80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference",
        "source_id": "SRC-20260921-002",
        "source_rel": "00_知识源文件_SOURCE/SRC-20260921-002/current-official-compliance-verification.md",
        "diagnostic": "KQ2",
        "actions": {"request_or_confirm_source_date", "confirm_rights_and_distribution_scope",
                    "resolve_or_preserve_pending_markers"},
        "fields": {
            "known_gaps_preserved": "true",
            "intentional_placeholders": "true",
            "verification_scope": "current_regulatory_checklist_only",
            "use_policy": "qualified_professional_review_required",
            "platform_rules_recheck": "required_at_point_of_use",
            "rights_term_scope": "compliance_checklist_topics",
        },
    },
    "KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-PLATFORM-RULE-ENTRY-MAP-F1D496B77091": {
        "asset": "80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference",
        "source_id": "SRC-20260921-002",
        "source_rel": "00_知识源文件_SOURCE/SRC-20260921-002/current-official-compliance-verification.md",
        "diagnostic": "KQ2",
        "actions": {"request_or_confirm_source_date", "resolve_or_preserve_pending_markers"},
        "fields": {
            "known_gaps_preserved": "true",
            "intentional_placeholders": "true",
            "verification_scope": "official_rule_entry_only",
            "use_policy": "qualified",
            "platform_rules_recheck": "required_at_point_of_use",
        },
    },
}

EXPECTED_PREHASHES = {
    "70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix/10_知识文档_KB/01-weixin-shop-vs-microcommerce-ce466662d1b1__20260917.md": "sha256:4663bbea944c956879bbdd9b3de058a77f40c8e5f4c11968a09ea17749087c86",
    "70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md": "sha256:8e67d5023d087db2c35ac1a2c1003911ac3a94d1e27501844f67416748905e9c",
    "70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix/20_治理索引_GOVERNANCE/SOURCE_INDEX.md": "sha256:6caf94929de6011cec3491ea5b9da57aa81ce52231e79ee468761ce0838995a1",
    "70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix/20_治理索引_GOVERNANCE/VERSION_INDEX.md": "sha256:fdc900a1d09016ac258fab85352f16af14d0b64c151455c680a8ecc8ff69918f",
    "70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix/20_治理索引_GOVERNANCE/TAG_INDEX.md": "sha256:10f3128d7ff7a49eeb926fcbaf2861be2f070996dce99c261e8167bf467691aa",
    "80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference/10_知识文档_KB/compliance-boundary-f16f22d2ddae__20260917.md": "sha256:7f47c62b9c455faa8e08ad108ecc43155061f51b28f9bbe13071809ecbded0a4",
    "80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference/10_知识文档_KB/platform-rule-entry-map-f1d496b77091__20260917.md": "sha256:e782d56a0798ffadbca0417ae2b38b874a20f14d13ff4cb9e5b1d0fe84f6c256",
    "80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md": "sha256:13fdabccbe0b3bae41073ab10c8e2a8a184fe7e8bed1da501fc1bba24bae3ac5",
    "80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference/20_治理索引_GOVERNANCE/SOURCE_INDEX.md": "sha256:bc7f788fca42fcd04278757e89b97c15f390755ee2bae30803476182761584d6",
    "80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference/20_治理索引_GOVERNANCE/VERSION_INDEX.md": "sha256:22893e74c08cda877df1e4ff76233dbe64c0d2c0deeb1ae3d4d8fb65f2e4ecb1",
    "80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference/20_治理索引_GOVERNANCE/TAG_INDEX.md": "sha256:fce18b1935cfb6d2341c9e696d19becd2511cf9892048bd2b7640ea538ebb261",
}


def set_frontmatter(text: str, updates: dict[str, str], additions: dict[str, str]) -> str:
    lines = text.splitlines(keepends=True)
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    for key, value in updates.items():
        matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith(key + ":")]
        if len(matches) != 1:
            raise ValueError("frontmatter field drift: " + key)
        lines[matches[0]] = f'{key}: "{value}"\n'
    for key, value in additions.items():
        if any(line.startswith(key + ":") for line in lines[1:end]):
            raise ValueError("frontmatter addition already exists: " + key)
        rendered = value if value in {"true", "false"} else f'"{value}"'
        lines.insert(end, f"{key}: {rendered}\n")
        end += 1
    return "".join(lines)


def append_source_row(text: str, source_id: str, source_rel: str,
                      source_sha: str, linked: list[str]) -> str:
    if f"| {source_id} |" in text:
        raise ValueError("new source already indexed: " + source_id)
    row = (f"| {source_id} | {source_rel} | {source_sha} | 2026-09-21 | "
           f"2026-09-21 | internal | {', '.join(sorted(linked))} | "
           "official_web_verification; qualified_internal_use; point_in_time_recheck |\n")
    return text.rstrip("\n") + "\n" + row


def validate_root(root: Path) -> None:
    errors = []
    for asset in validator.discover_assets(root):
        found, _ = validator.validate_asset(asset, root, date.today())
        errors.extend(found)
    if errors:
        raise ValueError("validation failed: " + "; ".join(errors[:3]))


def apply(root: Path, catalog_path: Path, diagnostics_path: Path,
          proposals_path: Path, reviewed_at: str, review_due_at: str,
          receipt: Path) -> dict:
    if receipt.exists():
        raise ValueError("receipt exists")
    date.fromisoformat(reviewed_at)
    date.fromisoformat(review_due_at)
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    docs = {row["knowledge_id"]: row for row in catalog["documents"]}
    diagnostics = {row["knowledge_id"]: row for row in
                   json.loads(diagnostics_path.read_text(encoding="utf-8"))["documents"]}
    proposals = {row["knowledge_id"]: row for row in
                 json.loads(proposals_path.read_text(encoding="utf-8"))["proposals"]}
    for knowledge_id, config in WAVE.items():
        if diagnostics[knowledge_id]["diagnostic_class"] != config["diagnostic"]:
            raise ValueError("diagnostic drift: " + knowledge_id)
        if set(proposals[knowledge_id]["proposed_actions"]) != config["actions"]:
            raise ValueError("proposal drift: " + knowledge_id)
        if docs[knowledge_id]["status"] != "review" or docs[knowledge_id]["owner"] != "PAISHU":
            raise ValueError("status or owner drift: " + knowledge_id)

    targets = {root / relative for relative in EXPECTED_PREHASHES}
    for path in targets:
        relative = path.relative_to(root).as_posix()
        if validator.sha256_file(path) != EXPECTED_PREHASHES[relative]:
            raise ValueError("prehash drift: " + relative)
    originals = {path: path.read_bytes() for path in targets}
    replacements: dict[Path, bytes] = {}
    knowledge_updates: dict[Path, dict] = defaultdict(dict)
    version_updates: dict[Path, dict] = defaultdict(dict)
    asset_ids: dict[Path, set[str]] = defaultdict(set)
    new_source_rows: dict[Path, dict[str, dict]] = defaultdict(dict)
    registered_source_hashes = {}
    source_catalog = {row["global_source_key"]: row for row in catalog["sources"]}

    for knowledge_id, config in WAVE.items():
        row = docs[knowledge_id]
        path = root / row["document_path"]
        text = path.read_text(encoding="utf-8")
        if text.count(boilerplate.BLOCK) != 1:
            raise ValueError("migration block drift: " + knowledge_id)
        rewritten = activation.rewrite_document(text, reviewed_at, review_due_at)
        rewritten = rewritten.replace(boilerplate.BLOCK, "\n", 1)
        rewritten = rewritten.replace(fidelity.HISTORICAL_UNKNOWN_HASH_META, "")
        source_ids = list(row["source_ids"]) + [config["source_id"]]
        rewritten = set_frontmatter(
            rewritten,
            {"source_ids": json.dumps(source_ids, ensure_ascii=False),
             "source_ref": config["source_rel"], "source_date": reviewed_at},
            config["fields"],
        )
        # source_ids is a JSON list and must not be quoted as a scalar.
        rewritten = rewritten.replace(
            f'source_ids: "{json.dumps(source_ids, ensure_ascii=False)}"',
            "source_ids: " + json.dumps(source_ids, ensure_ascii=False), 1)
        replacements[path] = rewritten.encode("utf-8")
        asset = root / config["asset"]
        asset_ids[asset].add(knowledge_id)
        knowledge_updates[asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"][knowledge_id] = {
            "status": "active", "freshness_status": "current",
            "source_ids": ", ".join(source_ids),
            "last_verified_at": reviewed_at, "review_due_at": review_due_at,
        }
        version_updates[asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md"][knowledge_id] = {
            "updated_at": reviewed_at}
        source_path = asset / config["source_rel"]
        if not source_path.is_file() or source_path.is_symlink():
            raise ValueError("new source missing: " + str(source_path))
        source_sha = validator.sha256_file(source_path)
        entry = new_source_rows[asset].setdefault(config["source_id"], {
            "relative_path": config["source_rel"], "sha256": source_sha, "linked": []})
        if entry["sha256"] != source_sha or entry["relative_path"] != config["source_rel"]:
            raise ValueError("new source identity drift")
        entry["linked"].append(knowledge_id)
        for source_id in row["source_ids"]:
            source = source_catalog[row["asset_path"] + "#" + source_id]
            source_path = asset / source["relative_path"]
            registered_source_hashes[source_path] = validator.sha256_file(source_path)

    for path, updates in knowledge_updates.items():
        text, count = tables.rewrite_table(
            originals[path].decode("utf-8"), validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],
            "knowledge_id", updates)
        if count != len(updates):
            raise ValueError("knowledge index coverage drift")
        replacements[path] = text.encode("utf-8")
    for path, updates in version_updates.items():
        text, count = tables.rewrite_table(
            originals[path].decode("utf-8"), validator.INDEX_COLUMNS["VERSION_INDEX.md"],
            "knowledge_id", updates)
        if count != len(updates):
            raise ValueError("version index coverage drift")
        replacements[path] = text.encode("utf-8")
    for asset, ids in asset_ids.items():
        replacements[asset / validator.GOVERNANCE_DIR / "TAG_INDEX.md"] = \
            activation.render_tag_index(asset, ids, reviewed_at).encode("utf-8")
        source_index = asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md"
        source_text = originals[source_index].decode("utf-8")
        for source_id, entry in sorted(new_source_rows[asset].items()):
            source_text = append_source_row(
                source_text, source_id, entry["relative_path"], entry["sha256"], entry["linked"])
        replacements[source_index] = source_text.encode("utf-8")

    written = []
    try:
        for path in sorted(targets):
            if replacements[path] != originals[path]:
                activation.atomic_write(path, replacements[path])
                written.append(path)
        validate_root(root)
        if any(validator.sha256_file(path) != digest
               for path, digest in registered_source_hashes.items()):
            raise ValueError("registered old source bytes changed")
        for knowledge_id, config in WAVE.items():
            metadata = validator.parse_frontmatter(root / docs[knowledge_id]["document_path"])
            if (metadata.get("status") != "active" or metadata.get("source_date") != reviewed_at
                    or metadata.get("verification_scope") != config["fields"]["verification_scope"]
                    or config["source_id"] not in validator.split_values(metadata["source_ids"])):
                raise ValueError("activation incomplete: " + knowledge_id)
        result = {
            "schema_version": "paishu/online-verified-governance-wave-v1",
            "ok": True,
            "documents_activated": len(WAVE),
            "knowledge_ids": sorted(WAVE),
            "reviewed_at": reviewed_at,
            "review_due_at": review_due_at,
            "owner": "PAISHU",
            "access_tier": "internal",
            "known_gaps_preserved": True,
            "expected_prehashes": EXPECTED_PREHASHES,
            "posthashes": {str(path.relative_to(root)): validator.sha256_file(path)
                           for path in sorted(targets)},
            "old_source_bytes_unchanged": True,
            "provider_called": False,
            "vector_changed": False,
        }
        activation.atomic_write(receipt, (json.dumps(
            result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
        return result
    except Exception:
        if receipt.exists():
            receipt.unlink()
        for path in reversed(written):
            activation.atomic_write(path, originals[path])
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "catalog", "diagnostics", "proposals", "receipt"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--review-due-at", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply:
        raise SystemExit("--apply is required")
    result = apply(args.root.resolve(), args.catalog.resolve(), args.diagnostics.resolve(),
                   args.proposals.resolve(), args.reviewed_at, args.review_due_at,
                   args.receipt.resolve(strict=False))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
