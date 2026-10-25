#!/usr/bin/env python3
"""Activate the exact PAISHU-approved Phase-2 cohort transactionally."""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as atomic
from scripts import apply_global_source_date_candidates as tables
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import build_markdown_first_global_catalog as global_catalog
from scripts import build_phase2_owner_review_plan as plan_builder
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/phase2-owner-approved-activation-v1"
APPROVED_PLAN_DIGEST = "6e68d7a6e71bf53180f179b38a87ecf49f43f7a6f0fbcb3180508a0b54146af8"
APPROVAL_TEXT = (
    "我以知识库负责人 PAISHU 身份，批准激活计划 " + APPROVED_PLAN_DIGEST
    + "：允许按计划正式激活13份知识文档并更新对应四大治理索引，保持9份internal和4份confidential原访问级别；"
      "本授权不包含向量写入、数据库变更或集合变更。"
)


class ActivationError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ActivationError(message)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def recompute_plan_digest(plan: dict) -> str:
    payload = {
        "queue_batch_digest": plan["queue_batch_digest"],
        "recommendations": plan["recommendations"],
        "activation_by_access": plan["activation_by_access"],
        "plan_contract": plan["plan_contract"],
    }
    return plan_builder.sha_json(payload)


def set_frontmatter(text: str, reviewed_at: str, review_due_at: str) -> str:
    lines = text.splitlines(keepends=True)
    require(lines and lines[0].strip() == "---", "missing frontmatter")
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), -1)
    require(end > 0, "missing frontmatter close")
    values = {
        "status": '"active"',
        "freshness_status": '"current"',
        "updated_at": f'"{reviewed_at}"',
        "last_verified_at": f'"{reviewed_at}"',
        "last_reviewed": f'"{reviewed_at}"',
        "review_due_at": f'"{review_due_at}"',
    }
    for key, value in values.items():
        matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith(key + ":")]
        require(len(matches) == 1, "frontmatter requires one " + key)
        i = matches[0]
        newline = "\r\n" if lines[i].endswith("\r\n") else "\n"
        lines[i] = f"{key}: {value}{newline}"
    matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith("tags:")]
    require(len(matches) == 1, "frontmatter requires one tags")
    i = matches[0]
    tags = [tag for tag in validator.split_values(lines[i].split(":", 1)[1]) if tag != "待复核"]
    if "已核验" not in tags:
        tags.append("已核验")
    newline = "\r\n" if lines[i].endswith("\r\n") else "\n"
    lines[i] = "tags: " + json.dumps(tags, ensure_ascii=False) + newline
    return "".join(lines)


def rewrite_governance_text(text: str, reviewed_at: str) -> str:
    active_line = (
        f"- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `{reviewed_at}`; "
        "source date remains `null` where the original states no date."
    )
    replacements = {
        "- Mechanical candidate conversion only; owner review and acceptance are pending.": active_line,
        "- Mechanically preserved content; applicability and factual currency remain pending review.": active_line,
        "- Semantic home and stable ID: `accepted_for_landing`; content applicability review and freshness verification remain pending.":
            "- Semantic home, stable ID, source evidence, and current applicability were accepted by PAISHU for governed internal use.",
        "- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.":
            f"- Current governed source knowledge accepted by PAISHU on `{reviewed_at}`; vector publication remains separately authorization-bound.",
        "- This is a landed non-current review document. Semantic home and stable ID are `accepted_for_landing`; content applicability review, freshness verification, and current selection remain pending.":
            f"- Current governed source knowledge accepted by PAISHU on `{reviewed_at}`; the confidential access boundary remains mandatory.",
        "- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.":
            "- Treat this document as current governed source knowledge; provider/vector/runtime publication requires separate authorization.",
        "- Do not treat this landed review document as current in the registered corpus or publish it to a provider/vector/runtime.":
            "- Treat this document as current governed source knowledge; provider/vector/runtime publication requires separate authorization and access enforcement.",
        "- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.":
            f"- PAISHU source and applicability review completed on `{reviewed_at}`; registered source bytes remain preserved.",
    }
    rewritten = text
    for old, new in replacements.items():
        rewritten = rewritten.replace(old, new)
    forbidden = (
        "owner acceptance remain pending",
        "owner review and acceptance are pending",
        "applicability and factual currency remain pending review",
        "content applicability review and freshness verification remain pending",
        "landed non-current review document",
        "non-current review candidate",
    )
    require(not any(token in rewritten for token in forbidden), "pending governance marker remains")
    return rewritten


def rewrite_document(text: str, reviewed_at: str, review_due_at: str) -> str:
    core_before = fidelity.extract_core(text)
    rewritten = rewrite_governance_text(set_frontmatter(text, reviewed_at, review_due_at), reviewed_at)
    require(fidelity.extract_core(rewritten) == core_before, "core knowledge changed")
    return rewritten


def validate_root(root: Path) -> list[str]:
    errors = []
    for asset in validator.discover_assets(root):
        current, _ = validator.validate_asset(asset, root, date.today())
        errors.extend(current)
    return errors


def apply(root: Path, plan_path: Path, queue_path: Path, catalog_path: Path,
          reviewed_at: str, review_due_at: str, receipt_path: Path) -> dict:
    date.fromisoformat(reviewed_at)
    date.fromisoformat(review_due_at)
    require(reviewed_at < review_due_at, "review due date must follow review date")
    require(not receipt_path.exists(), "activation receipt already exists")
    require(not validate_root(root), "preflight knowledge validation failed")

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    require(plan.get("plan_digest") == APPROVED_PLAN_DIGEST, "approved plan digest mismatch")
    require(recompute_plan_digest(plan) == APPROVED_PLAN_DIGEST, "plan payload drift")
    require(plan.get("queue_batch_digest") == queue.get("batch_digest"), "queue batch drift")
    require(plan.get("activation_candidate_count") == 13, "activation count drift")
    require(len(plan["activation_by_access"]["internal"]) == 9, "internal lane drift")
    require(len(plan["activation_by_access"]["confidential"]) == 4, "confidential lane drift")

    selected = [row for row in plan["recommendations"] if row["recommendation"] == "accept_active"]
    selected_ids = {row["knowledge_id"] for row in selected}
    require(len(selected) == len(selected_ids) == 13, "selected IDs drift")
    docs = {row["knowledge_id"]: row for row in catalog["documents"]}
    sources = {row["global_source_key"]: row for row in catalog["sources"]}

    document_updates: dict[Path, str] = {}
    knowledge_updates: dict[Path, dict] = defaultdict(dict)
    version_updates: dict[Path, dict] = defaultdict(dict)
    assets: dict[Path, set[str]] = defaultdict(set)
    source_hashes: dict[Path, str] = {}
    source_index_hashes: dict[Path, str] = {}
    pre_hashes: dict[str, str] = {}

    for approved in selected:
        row = docs.get(approved["knowledge_id"])
        require(row is not None, "catalog document missing")
        require(row["document_path"] == approved["document_path"], "document path drift")
        require(row["access_tier"] == approved["access_tier"], "access tier drift")
        require(row["owner"] == "PAISHU", "owner drift")
        require(row["status"] == "review" and row["freshness_status"] == "pending_review", "status drift")
        path = root / row["document_path"]
        current_hash = validator.sha256_file(path).removeprefix("sha256:")
        require(current_hash == approved["document_sha256"], "document hash drift: " + row["knowledge_id"])
        pre_hashes[row["document_path"]] = current_hash
        document_updates[path] = rewrite_document(path.read_text(encoding="utf-8"), reviewed_at, review_due_at)
        asset = root / row["asset_path"]
        assets[asset].add(row["knowledge_id"])
        knowledge_updates[asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"][row["knowledge_id"]] = {
            "status": "active", "freshness_status": "current",
            "last_verified_at": reviewed_at, "review_due_at": review_due_at,
        }
        version_updates[asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md"][row["knowledge_id"]] = {
            "updated_at": reviewed_at,
        }
        source_index = asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md"
        source_index_hashes[source_index] = validator.sha256_file(source_index)
        for source_id in row["source_ids"]:
            source = sources.get(row["asset_path"] + "#" + source_id)
            require(source is not None, "source registry binding missing")
            source_path = asset / source["relative_path"]
            actual = validator.sha256_file(source_path)
            require(actual == source["sha256"], "source hash drift")
            source_hashes[source_path] = actual

    replacements: dict[Path, bytes] = {path: text.encode("utf-8") for path, text in document_updates.items()}
    for path, updates in knowledge_updates.items():
        rewritten, count = tables.rewrite_table(path.read_text(encoding="utf-8"), validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"], "knowledge_id", updates)
        require(count == len(updates), "knowledge index coverage mismatch")
        replacements[path] = rewritten.encode("utf-8")
    for path, updates in version_updates.items():
        rewritten, count = tables.rewrite_table(path.read_text(encoding="utf-8"), validator.INDEX_COLUMNS["VERSION_INDEX.md"], "knowledge_id", updates)
        require(count == len(updates), "version index coverage mismatch")
        replacements[path] = rewritten.encode("utf-8")
    for asset, ids in assets.items():
        replacements[asset / validator.GOVERNANCE_DIR / "TAG_INDEX.md"] = atomic.render_tag_index(asset, ids, reviewed_at).encode("utf-8")

    global_dir = catalog_path.parent
    generated = Path(tempfile.mkdtemp(prefix=".phase2-global-catalog-", dir=global_dir))
    originals = {path: path.read_bytes() for path in replacements}
    written: list[Path] = []
    try:
        for path in sorted(replacements):
            if replacements[path] != originals[path]:
                atomic.atomic_write(path, replacements[path])
                written.append(path)
        require(not validate_root(root), "post-activation knowledge validation failed")

        updated_catalog = global_catalog.build_records(root, reviewed_at)
        global_catalog.write_catalog(generated, updated_catalog)
        generated_files = [path for path in generated.iterdir() if path.is_file()]
        for generated_file in generated_files:
            target = global_dir / generated_file.name
            require(target.is_file(), "global catalog target missing: " + target.name)
            if target not in originals:
                originals[target] = target.read_bytes()
            value = generated_file.read_bytes()
            if value != originals[target]:
                atomic.atomic_write(target, value)
                written.append(target)

        new_catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        new_docs = {row["knowledge_id"]: row for row in new_catalog["documents"]}
        for approved in selected:
            row = new_docs[approved["knowledge_id"]]
            require(row["status"] == "active" and row["freshness_status"] == "current", "global catalog activation incomplete")
            require(row["last_verified_at"] == reviewed_at and row["review_due_at"] == review_due_at, "global review metadata incomplete")
            require(row["access_tier"] == approved["access_tier"], "global access tier drift")
        require(all(validator.sha256_file(path) == digest for path, digest in source_hashes.items()), "source bytes changed")
        require(all(validator.sha256_file(path) == digest for path, digest in source_index_hashes.items()), "source index changed")
    except Exception:
        for path in reversed(written):
            atomic.atomic_write(path, originals[path])
        raise
    finally:
        shutil.rmtree(generated, ignore_errors=True)

    result = {
        "schema_version": SCHEMA,
        "ok": True,
        "owner": "PAISHU",
        "reviewer": "PAISHU",
        "approved_plan_digest": APPROVED_PLAN_DIGEST,
        "approval_text_sha256": sha256_bytes(APPROVAL_TEXT.encode("utf-8")),
        "reviewed_at": reviewed_at,
        "review_due_at": review_due_at,
        "activated_documents": 13,
        "access_counts": {"internal": 9, "confidential": 4},
        "knowledge_ids": sorted(selected_ids),
        "pre_hashes": dict(sorted(pre_hashes.items())),
        "files_changed": len(set(written)),
        "source_files_changed": 0,
        "source_indexes_changed": 0,
        "source_bytes_unchanged": True,
        "core_knowledge_unchanged": True,
        "knowledge_mutated": True,
        "indexes_changed": True,
        "vector_changed": False,
        "database_changed": False,
        "collection_changed": False,
        "provider_called": False,
        "confidential_vector_boundary": "must_not_enter_internal_collection",
    }
    atomic.atomic_write(receipt_path, (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "plan", "queue", "catalog", "receipt"):
        parser.add_argument("--" + key, required=True, type=Path)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--review-due-at", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply:
        raise SystemExit("--apply is required")
    try:
        result = apply(
            args.root.resolve(), args.plan.resolve(), args.queue.resolve(), args.catalog.resolve(),
            args.reviewed_at, args.review_due_at, args.receipt.resolve(strict=False),
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print("phase2 activation refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
