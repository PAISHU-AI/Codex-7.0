#!/usr/bin/env python3
"""Apply the exact three-document governance-text repair transactionally."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as atomic
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import validate_markdown_first_knowledge_assets as validator


APPROVED_PLAN_DIGEST = "6056ede1ec9ec862a46f319fc55e0ece7f0029e9529b1dc89adf87529373902e"
COLLECTION = "paishu-global-v4-siliconflow-qwen3-text06b"


class RepairError(ValueError):
    pass


def digest(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def validate_root(root: Path) -> list[str]:
    errors = []
    for asset in validator.discover_assets(root):
        current, _ = validator.validate_asset(asset, root, date.today())
        errors.extend(current)
    return errors


def recompute_plan(plan: dict) -> str:
    payload = {
        "source_vector_plan_digest": plan["source_vector_plan_digest"],
        "collection": plan["collection"],
        "targets": plan["targets"],
        "replacements": plan["replacements"],
        "expected_enabled_before": plan["expected_enabled_before"],
        "expected_enabled_after": plan["expected_enabled_after"],
    }
    return digest(payload)


def rewrite(text: str, replacements: dict[str, str]) -> str:
    core_before = fidelity.extract_core(text)
    result = text
    for old, new in replacements.items():
        if result.count(old) != 1:
            raise RepairError("expected governance marker missing or duplicated")
        result = result.replace(old, new, 1)
    if fidelity.extract_core(result) != core_before:
        raise RepairError("core knowledge changed")
    return result


def apply(root: Path, plan_path: Path, base_manifest_path: Path,
          output_manifest: Path, receipt_path: Path) -> dict:
    if output_manifest.exists() or receipt_path.exists():
        raise RepairError("output already exists")
    if validate_root(root):
        raise RepairError("preflight knowledge validation failed")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if plan.get("plan_digest") != APPROVED_PLAN_DIGEST or recompute_plan(plan) != APPROVED_PLAN_DIGEST:
        raise RepairError("approved repair plan drift")
    if plan.get("collection") != COLLECTION or plan.get("target_count") != 3:
        raise RepairError("repair target boundary drift")

    replacements: dict[Path, bytes] = {}
    originals: dict[Path, bytes] = {}
    post_hashes = {}
    for target in plan["targets"]:
        if target.get("access_tier") != "internal" or target.get("owner") != "PAISHU":
            raise RepairError("target governance drift")
        path = root / target["document_path"]
        before = path.read_bytes()
        if hashlib.sha256(before).hexdigest() != target["pre_sha256"]:
            raise RepairError("target pre-hash drift: " + target["knowledge_id"])
        after_text = rewrite(before.decode("utf-8"), plan["replacements"])
        after = after_text.encode("utf-8")
        if hashlib.sha256(after).hexdigest() != target["post_sha256"]:
            raise RepairError("target post-hash drift: " + target["knowledge_id"])
        originals[path] = before
        replacements[path] = after
        post_hashes[target["knowledge_id"]] = "sha256:" + target["post_sha256"]

    base_manifest = json.loads(base_manifest_path.read_text(encoding="utf-8"))
    if base_manifest.get("collection") != COLLECTION or base_manifest.get("document_count") != 9:
        raise RepairError("base phase2 manifest drift")
    updated_manifest = json.loads(json.dumps(base_manifest))
    updated_count = 0
    for row in updated_manifest["documents"]:
        if row["knowledge_id"] in post_hashes:
            row["sha256"] = post_hashes[row["knowledge_id"]]
            updated_count += 1
    if updated_count != 3:
        raise RepairError("manifest repair coverage mismatch")
    updated_manifest["schema_version"] = "paishu/markdown-first-vector-projection-r02-v1"
    updated_manifest["approved_repair_plan_digest"] = APPROVED_PLAN_DIGEST
    updated_manifest["provider_called"] = False
    updated_manifest["vector_changed"] = False

    written = []
    try:
        for path in sorted(replacements):
            atomic.atomic_write(path, replacements[path])
            written.append(path)
        if validate_root(root):
            raise RepairError("post-write knowledge validation failed")
        for target in plan["targets"]:
            path = root / target["document_path"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != target["post_sha256"]:
                raise RepairError("post-write hash mismatch")
        atomic.atomic_write(output_manifest, (json.dumps(updated_manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
        result = {
            "schema_version": "paishu/phase2-vector-governance-repair-receipt-v1",
            "ok": True,
            "approved_plan_digest": APPROVED_PLAN_DIGEST,
            "collection": COLLECTION,
            "documents_repaired": 3,
            "knowledge_ids": sorted(post_hashes),
            "post_hashes": dict(sorted(post_hashes.items())),
            "replacement_count": 9,
            "core_knowledge_changed": False,
            "source_files_changed": False,
            "local_validation_errors": 0,
            "provider_called": False,
            "vector_changed": False,
            "database_changed": False,
        }
        atomic.atomic_write(receipt_path, (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
        return result
    except Exception:
        for path in reversed(written):
            atomic.atomic_write(path, originals[path])
        if output_manifest.exists():
            output_manifest.unlink()
        if receipt_path.exists():
            receipt_path.unlink()
        raise


def main() -> int:
    parser = argparse.ArgumentParser()
    for key in ("root", "plan", "base-manifest", "output-manifest", "receipt"):
        parser.add_argument("--" + key, required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply:
        raise SystemExit("--apply is required")
    try:
        result = apply(
            args.root.resolve(), args.plan.resolve(), args.base_manifest.resolve(),
            args.output_manifest.resolve(strict=False), args.receipt.resolve(strict=False),
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print("phase2 governance repair refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
