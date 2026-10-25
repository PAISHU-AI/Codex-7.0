#!/usr/bin/env python3
"""Build exact external candidates for the frozen Class-C exception worklist."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_first_refresh_batch as landing
from scripts import build_knowledge_refresh_ledger as ledger
from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


DATE = "2026-09-17"
SCHEMA = "paishu/knowledge-refresh-exception-plan-v1"
MAPPING_SCHEMA = "paishu/global-knowledge-semantic-mapping-v1"


class ExceptionPlanError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ExceptionPlanError(message)


def load_json(path: Path) -> dict:
    require(path.is_file() and not path.is_symlink(), "JSON input missing or symlinked")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), "JSON input must be an object")
    return value


def mapping_rows(mapping: dict) -> dict[str, dict]:
    require(mapping.get("schema_version") == MAPPING_SCHEMA and mapping.get("mutation_authority") is False,
            "mapping contract mismatch")
    require(mapping.get("business_date") == DATE, "mapping date mismatch")
    rows = {row["legacy_path"]: row for row in mapping["assets"]}
    require(len(rows) == 88, "mapping asset count mismatch")
    return rows


def exception_groups() -> list[dict]:
    return [
        {"target": "60-AI能力层/65-AI工作流与智能体协作/ecommerce-six-blades",
         "primary": "02_SOP/ecommerce-six-blades", "inputs": ["02_SOP/ecommerce-six-blades"],
         "docs": ["02_SOP/ecommerce-six-blades"], "mode": "non_markdown_kb"},
        {"target": "50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course",
         "primary": "09_RAG_MATERIALS/ai-content-engineering-course",
         "inputs": ["09_RAG_MATERIALS/ai-content-engineering-course"],
         "docs": ["09_RAG_MATERIALS/ai-content-engineering-course"], "mode": "non_markdown_kb"},
        {"target": "50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench",
         "primary": "06_RESEARCH/business-format-strategy-workbench",
         "inputs": ["06_RESEARCH/business-format-strategy-workbench"],
         "docs": ["06_RESEARCH/business-format-strategy-workbench"], "mode": "sidecar"},
        {"target": "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026",
         "primary": "06_RESEARCH/health-industry-reports-2026",
         "inputs": ["06_RESEARCH/health-industry-reports-2026"],
         "docs": ["06_RESEARCH/health-industry-reports-2026"], "mode": "health"},
        {"target": "60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus",
         "primary": "09_RAG_MATERIALS/ai-self-media",
         "inputs": ["09_RAG_MATERIALS/ai-self-media",
                    "09_RAG_MATERIALS/ai-self-media/aigc-xiaohongshu-prediction",
                    "09_RAG_MATERIALS/ai-self-media/content-distribution",
                    "09_RAG_MATERIALS/ai-self-media/creative-marketing-text-assets",
                    "09_RAG_MATERIALS/ai-self-media/creative-science-content",
                    "09_RAG_MATERIALS/ai-self-media/creative-script-writing",
                    "09_RAG_MATERIALS/ai-self-media/research-info-collection",
                    "09_RAG_MATERIALS/ai-self-media/research-viral-content",
                    "09_RAG_MATERIALS/ai-self-media/sop-wechat-viral-article"],
         "docs": ["09_RAG_MATERIALS/ai-self-media/aigc-xiaohongshu-prediction",
                  "09_RAG_MATERIALS/ai-self-media/content-distribution",
                  "09_RAG_MATERIALS/ai-self-media/creative-marketing-text-assets",
                  "09_RAG_MATERIALS/ai-self-media/creative-science-content",
                  "09_RAG_MATERIALS/ai-self-media/creative-script-writing",
                  "09_RAG_MATERIALS/ai-self-media/research-info-collection",
                  "09_RAG_MATERIALS/ai-self-media/research-viral-content",
                  "09_RAG_MATERIALS/ai-self-media/sop-wechat-viral-article"], "mode": "self_media"},
        {"target": "70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809",
         "primary": "06_RESEARCH/zk-skills-methods-20260809",
         "inputs": ["06_RESEARCH/zk-skills-methods-20260809", "10_GOVERNANCE/zk-skills-intake-20260809"],
         "docs": ["06_RESEARCH/zk-skills-methods-20260809"], "mode": "zk"},
        {"target": "80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809",
         "primary": "10_GOVERNANCE/zk-skills-intake-20260809",
         "inputs": ["10_GOVERNANCE/zk-skills-intake-20260809", "06_RESEARCH/zk-skills-methods-20260809"],
         "docs": ["10_GOVERNANCE/zk-skills-intake-20260809"], "mode": "zk"},
    ]


def source_candidates(root: Path, group: dict, ledger_rows: dict[str, dict]) -> list[dict]:
    selected: list[dict] = []
    for legacy in group["inputs"]:
        row = ledger_rows[legacy]
        for item in row["files"]:
            rel, role = item["relative_path"], item["role"]
            include = role == "source"
            if group["mode"] == "non_markdown_kb" and role == "kb_non_markdown":
                include = True
            if group["mode"] == "sidecar" and (rel.startswith("cases/") or rel.startswith("governance/")
                                                 or rel == "validation.md"):
                include = True
            if group["mode"] == "health" and role == "kb_markdown":
                include = True
            if include:
                selected.append({"legacy": legacy, "relative": rel, "sha256": item["sha256"],
                                 "role": "legacy_knowledge_artifact/derived_transcription"
                                 if group["mode"] == "health" and role == "kb_markdown"
                                 else "evidence"})
    if group["mode"] == "zk":
        extra = root / "00_INBOX/zk-skills-20260809/source-inventory.json"
        require(extra.is_file() and not extra.is_symlink(), "ZK source inventory missing")
        selected.append({"legacy": "00_INBOX/zk-skills-20260809", "relative": "source-inventory.json",
                         "sha256": common.sha256_file(extra), "role": "provenance_register"})
    unique = {(row["legacy"], row["relative"]): row for row in selected}
    require(len(unique) == len(selected), "duplicate source selection")
    return [unique[key] for key in sorted(unique, key=lambda value: (value[0].encode(), value[1].encode()))]


def document_rows(group: dict, mappings: dict[str, dict]) -> list[dict]:
    docs = []
    for legacy in group["docs"]:
        asset = mappings[legacy]
        for doc in asset["documents"]:
            require(doc["disposition"] in {"migrate", "merge"}, "exception document is not migratable")
            docs.append(dict(doc, legacy_asset=legacy,
                             candidate_id="KB-CANDIDATE-" + doc["final_knowledge_id"][3:]))
    require(docs, "exception group has no documents")
    require(len({doc["candidate_id"] for doc in docs}) == len(docs), "duplicate document identity")
    return docs


def source_matches(group: dict, doc: dict, sources: list[dict]) -> list[int]:
    if group["mode"] == "health":
        return [index for index, row in enumerate(sources)
                if row["legacy"] == doc["legacy_asset"] and row["relative"] == doc["legacy_kb_path"]]
    if group["mode"] == "self_media":
        slug = doc["legacy_asset"].rsplit("/", 1)[-1]
        aliases = {
            "creative-marketing-text-assets": ("creative-marketing-assets/", "creative-marketing-copy/"),
            "sop-wechat-viral-article": ("sop-公众号爆款文章/",),
        }
        prefixes = aliases.get(slug, (slug + "/",))
        matches = [index for index, row in enumerate(sources)
                   if row["legacy"] == "09_RAG_MATERIALS/ai-self-media"
                   and row["relative"].startswith("source/")
                   and row["relative"][7:].startswith(prefixes)]
        return matches
    return list(range(len(sources)))


def write_asset(root: Path, temporary: Path, group: dict, mappings: dict[str, dict],
                ledger_rows: dict[str, dict]) -> dict:
    target = temporary / group["target"]
    sources = source_candidates(root, group, ledger_rows)
    docs = document_rows(group, mappings)
    source_rows, copied = [], []
    batch = target / validator.SOURCE_DIR / "SRC-20260917-001"
    for index, row in enumerate(sources, 1):
        original = root / row["legacy"] / row["relative"]
        snapshot = common.frozen_file(original)
        require(snapshot["sha256"] == row["sha256"], "source byte drift: " + str(original))
        destination = batch / row["legacy"] / row["relative"]
        common.write_private(temporary, destination, common.read_frozen(snapshot))
        source_id = f"SRC-20260917-001-{index:04d}"
        relative = destination.relative_to(target).as_posix()
        copied.append(dict(row, source_id=source_id, output=relative))
        source_rows.append({"source_id": source_id, "relative_path": relative,
                            "sha256": common.sha256_file(destination), "source_date": None,
                            "registered_at": DATE, "access_tier": "internal",
                            "linked_knowledge_ids": "typed in document frontmatter",
                            "status": "review; " + row["role"]})
    knowledge_rows, version_rows, built_docs = [], [], []
    tags: dict[str, list[dict]] = defaultdict(list)
    for doc in docs:
        legacy_path = root / doc["legacy_asset"] / doc["legacy_kb_path"]
        snapshot = common.frozen_file(legacy_path)
        require(snapshot["sha256"] == doc["legacy_kb_sha256"], "knowledge byte drift: " + str(legacy_path))
        indexes = source_matches(group, doc, sources)
        require(indexes, "document has no typed source evidence: " + doc["legacy_kb_path"])
        bound = [copied[index] for index in indexes]
        source_ids = [row["source_id"] for row in bound]
        source_ref = bound[0]["output"]
        body = common.read_frozen(snapshot).decode("utf-8")
        filename = doc["final_filename"]
        output = target / validator.KNOWLEDGE_DIR / filename
        front = {
            "schema_version": validator.DOCUMENT_SCHEMA, "id": doc["candidate_id"],
            "knowledge_id": doc["candidate_id"], "title": doc["title"], "version": "1.0",
            "status": "review", "freshness_status": "pending_review",
            "knowledge_types": common.markdown_list(doc["knowledge_types"]), "owner": "PAISHU",
            "access_tier": "internal", "source_ids": common.markdown_list(source_ids),
            "source_ref": source_ref, "source_date": None, "effective_from": None,
            "generated_at": DATE, "updated_at": DATE, "last_verified_at": None,
            "last_reviewed": None, "review_due_at": doc["review_due_at"], "effective_until": None,
            "tags": common.markdown_list(doc["tags"]), "supersedes": None, "superseded_by": None,
        }
        lines = ["---"] + [f"{key}: {value if key in {'knowledge_types', 'source_ids', 'tags'} else common.markdown_scalar(value)}"
                            for key, value in front.items()] + ["---", "", "# " + doc["title"], "",
                            "## Applicable scope", "", "- Exception migration candidate; current selection is not changed.", "",
                            "## Core knowledge", "", body.rstrip("\n"), "", "## Evidence and source mapping", "",
                            f"- Legacy asset: `{doc['legacy_asset']}`", f"- Legacy KB: `{doc['legacy_kb_path']}`",
                            f"- Typed source IDs: `{', '.join(source_ids)}`", "",
                            "## Conflicts, uncertainty, and missing information", "",
                            "- Mechanically preserved content; applicability and factual currency remain pending review.", "",
                            "## Usage boundary", "", "- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.", "",
                            "## Review record", "", f"- Generated `{DATE}`; `last_verified_at` remains null.", ""]
        common.write_text(temporary, output, "\n".join(lines))
        relative = output.relative_to(target).as_posix()
        built = {"knowledge_id": doc["candidate_id"], "title": doc["title"], "file": relative,
                 "source_ids": ", ".join(source_ids), "tags": doc["tags"]}
        built_docs.append(built)
        knowledge_rows.append({"knowledge_id": doc["candidate_id"], "title": doc["title"],
                               "scope": group["target"], "current_version": "1.0",
                               "current_file": relative, "status": "review",
                               "freshness_status": "pending_review", "source_ids": built["source_ids"],
                               "last_verified_at": None, "review_due_at": doc["review_due_at"], "owner": "PAISHU"})
        version_rows.append({"knowledge_id": doc["candidate_id"], "version": "1.0", "file": relative,
                             "generated_at": DATE, "updated_at": DATE, "supersedes": None,
                             "superseded_by": None, "is_current": "true"})
        for tag in doc["tags"]:
            tags[tag].append(built)
    governance = target / validator.GOVERNANCE_DIR
    common.write_text(temporary, target / "README.md",
                      "# Markdown-First Exception Candidate\n\nStatus: review only. Legacy assets remain unchanged.\n")
    input_lines = [f"- `{legacy}` — `{mappings[legacy]['legacy_tree_sha256']}`" for legacy in group["inputs"]]
    common.write_text(temporary, governance / "GOVERNANCE.md", "# Exception Governance\n\n"
                      f"- mode: `{group['mode']}`\n- target: `{group['target']}`\n"
                      "- mapping_status: `proposed_pending_owner`\n"
                      "- current_selection: `not_authorized`\n- projection_status: `not_requested`\n"
                      "- source_copy_parity: `frozen_byte_identical`\n- owner_acceptance: `pending`\n"
                      "- candidate_scope: `isolated_non_current`\n\n"
                      "## Frozen legacy inputs\n\n" + "\n".join(input_lines) + "\n")
    common.write_text(temporary, governance / "SOURCE_INDEX.md", "# Source Index\n\n" + common.table(validator.INDEX_COLUMNS["SOURCE_INDEX.md"], source_rows))
    common.write_text(temporary, governance / "KNOWLEDGE_INDEX.md", "# Knowledge Index\n\n" + common.table(validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"], knowledge_rows))
    common.write_text(temporary, governance / "VERSION_INDEX.md", "# Version Index\n\n" + common.table(validator.INDEX_COLUMNS["VERSION_INDEX.md"], version_rows))
    tag_rows = [{"tag": tag, "knowledge_ids": ", ".join(row["knowledge_id"] for row in rows),
                 "current_files": ", ".join(row["file"] for row in rows), "updated_at": DATE}
                for tag, rows in sorted(tags.items(), key=lambda item: item[0].encode("utf-8"))]
    common.write_text(temporary, governance / "TAG_INDEX.md", "# Tag Index\n\n" + common.table(validator.INDEX_COLUMNS["TAG_INDEX.md"], tag_rows))
    return {"group": group, "sources": len(source_rows), "documents": built_docs}


def build(root_arg: Path, mapping_path: Path, output: Path) -> dict:
    root, _ = ledger.validate_root(root_arg.resolve())
    mapping = load_json(mapping_path)
    mappings = mapping_rows(mapping)
    current = ledger.build_ledger(root, DATE)
    ledger_rows = {row["asset_path"]: row for row in current["assets"]}
    groups = exception_groups()
    for group in groups:
        require(group["target"] == mappings[group["docs"][0]]["target_asset_path"], "target mapping mismatch")
        for legacy in group["inputs"]:
            require(legacy in mappings and legacy in ledger_rows, "exception input missing from ledger")
            require(mappings[legacy]["legacy_tree_sha256"] == ledger_rows[legacy]["asset_tree_sha256"],
                    "exception input tree drift")
        require(not (root / group["target"]).exists(), "exception target already exists")
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not common.is_within(output, root),
            "output must be new and external")
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".planning-", dir=output.parent))
    try:
        manifest = {"schema_version": SCHEMA, "business_date": DATE, "mutation_authority": False,
                    "ledger_digest": current["ledger_digest"], "batches": [], "targets": []}
        for offset in range(0, len(groups), 3):
            batch_groups = groups[offset:offset + 3]
            batch_id = f"EXC-20260917-{offset // 3 + 1:03d}"
            batch_dir = temporary / batch_id
            candidate_root = batch_dir / "candidate"
            candidate_root.mkdir(parents=True)
            records = [write_asset(root, candidate_root, group, mappings, ledger_rows) for group in batch_groups]
            validation = common.validate_candidate(candidate_root, common.parse_business_date(DATE))
            targets = []
            for record in records:
                group = record["group"]
                docs = document_rows(group, mappings)
                targets.append({"legacy_asset": group["primary"],
                                "expected_legacy_tree_sha256": mappings[group["primary"]]["legacy_tree_sha256"],
                                "candidate_relative_path": group["target"], "target_relative_path": group["target"],
                                "id_map": {doc["candidate_id"]: doc["final_knowledge_id"] for doc in docs}})
                manifest["targets"].append({"target": group["target"], "mode": group["mode"],
                                            "inputs": group["inputs"], "source_count": record["sources"],
                                            "document_count": len(record["documents"])})
            authorization = "global-continue-20260917-" + batch_id
            spec = {"schema_version": landing.SPEC_SCHEMA, "authorization_class": "A2",
                    "authorization_id": authorization, "scope": landing.SCOPE, "business_date": DATE,
                    "batch_id": batch_id, "expected_ledger_digest": current["ledger_digest"],
                    "expected_candidate_tree_sha256": landing.tree_digest(candidate_root),
                    "expected_candidate_file_count": len(landing.file_rows(candidate_root)), "targets": targets}
            spec_path = batch_dir / "landing-spec.json"
            spec_path.write_text(common.cjson(spec), encoding="utf-8")
            landing.read_spec_snapshot(spec_path, authorization)
            (batch_dir / "candidate-receipt.json").write_text(common.cjson({"validation": validation,
                "input_prehashes": {legacy: mappings[legacy]["legacy_tree_sha256"]
                                    for group in batch_groups for legacy in group["inputs"]}}), encoding="utf-8")
            manifest["batches"].append({"batch_id": batch_id, "asset_count": len(batch_groups),
                                        "candidate_tree_sha256": spec["expected_candidate_tree_sha256"]})
        (temporary / "manifest.json").write_text(common.cjson(manifest), encoding="utf-8")
        (temporary / "MANIFEST.md").write_text("# Class-C Exception Candidates\n\n"
            f"- Targets: {len(groups)}\n- Batches: {len(manifest['batches'])}\n"
            "- Formal KB: UTF-8 Markdown only\n- Current/vector/provider/runtime writes: none\n", encoding="utf-8")
        for group in groups:
            for legacy in group["inputs"]:
                require(ledger.build_ledger(root, DATE)["assets"][list(ledger_rows).index(legacy)]["asset_tree_sha256"]
                        == mappings[legacy]["legacy_tree_sha256"], "input drift before publication")
        common.atomic_commit_no_replace(temporary, output)
        return manifest
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = build(args.root, args.mapping, args.output)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ExceptionPlanError, common.CandidateError, landing.LandingError, ledger.LedgerError,
            OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("exception planning refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
