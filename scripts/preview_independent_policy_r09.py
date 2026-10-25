#!/usr/bin/env python3
"""Read-only r09 ledger preview for five independent review-only policy cards.

The CLI prints a digest and counts, never writes a ledger or source asset. A
future authorized transaction must separately create and validate the formal
assets, global catalog, backup, and output pair.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import sys
import tempfile
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import audit_independent_policy_catalog_delta as delta
from scripts import build_markdown_first_global_catalog as builder
from scripts import refresh_full_corpus_disposition_ledger as prior


OLD_LEDGER_SHA = "sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609"
OLD_CATALOG_SHA = "sha256:" + delta.BASELINE_SHA
GLOBAL_INPUT_NAMES = {"KNOWLEDGE_INDEX.md", "SOURCE_INDEX.md", "VERSION_INDEX.md",
                      "TAG_INDEX.md", "catalog.json"}


class PreviewError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreviewError(message)


def checked_bytes(path: Path, root: Path) -> bytes:
    require(path.resolve().is_relative_to(root.resolve()), "path_outside_project:" + str(path))
    require(path.is_file() and not path.is_symlink(), "missing_or_symlink:" + str(path))
    return path.read_bytes()


def compose(old: dict, before: dict, after: dict, knowledge_root: Path,
            generated_at: str, source_inputs: dict[str, str]) -> dict:
    """Produce an in-memory derived ledger; validate the five additive identities."""
    prior.verify_old_digest(old)
    delta.audit_delta(before, after, knowledge_root)
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.utcoffset() is not None,
            "generated_at_timezone_required")
    day = moment.astimezone(ZoneInfo("Asia/Shanghai")).date().isoformat()
    require(after["business_date"] == day, "catalog_business_date_drift")
    old_by_id = delta.keyed(old["records"], "knowledge_id", "old_ledger")
    before_by_id = delta.keyed(before["documents"], "knowledge_id", "baseline_catalog")
    require(set(old_by_id) == set(before_by_id), "old_ledger_catalog_ids_drift")
    require(old["summary"]["current_knowledge_ids"] == len(old_by_id), "old_summary_count_drift")
    require(set(source_inputs) == set(old["source_inputs_sha256"]), "source_input_set_drift")
    for relative, old_sha in old["source_inputs_sha256"].items():
        if Path(relative).name not in GLOBAL_INPUT_NAMES:
            require(source_inputs[relative] == old_sha, "protected_input_drift:" + relative)
    catalog_key = next(key for key in source_inputs if key.endswith("/catalog.json"))
    require(source_inputs[catalog_key] != old["source_inputs_sha256"][catalog_key],
            "catalog_not_refreshed")

    after_by_id = delta.keyed(after["documents"], "knowledge_id", "new_catalog")
    added = []
    for kid in sorted(delta.TARGETS):
        document = after_by_id[kid]
        require(document["source_ref"].lower().endswith(".md"),
                "new_source_not_bounded_url_reference:" + kid)
        content = delta.checked_file(knowledge_root, document["document_path"])
        risk_flags = prior.target_flags(document, knowledge_root / document["document_path"],
                                        knowledge_root)
        require(risk_flags == {"source_access_mismatch": False, "third_party_insert": False},
                "new_card_risk_flag:" + kid)
        added.append({
            "knowledge_id": kid,
            "current_document_path": document["document_path"],
            "current_document_sha256": prior.sha256(content),
            "status": "review",
            "freshness_status": "pending_review",
            "access_tier": "internal",
            "source_ids": document["source_ids"],
            "source_ref": document["source_ref"],
            "disposition": "review_other",
            "flags": risk_flags,
            "current_registered_pdf": False,
            "published_external_id": None,
            "phase7_historical_disposition": None,
            "phase7_snapshot_drift": False,
        })
    records = sorted([deepcopy(row) for row in old["records"]] + added,
                     key=lambda row: row["knowledge_id"].encode("utf-8"))
    require(len(records) == len(old_by_id) + 5, "record_count_drift")
    require(all(row == old_by_id[row["knowledge_id"]] for row in records
                if row["knowledge_id"] in old_by_id), "old_record_drift")
    summary = deepcopy(old["summary"])
    summary["current_knowledge_ids"] += 5
    summary["category_counts"]["review_other"] += 5
    require(sum(summary["category_counts"].values()) == len(records), "category_count_drift")
    require(Counter(row["status"] for row in after["documents"]) ==
            Counter(row["status"] for row in records), "status_count_drift")
    result = deepcopy(old)
    result.update(records=records, summary=summary, generated_at=generated_at,
                  source_inputs_sha256=source_inputs)
    result.pop("ledger_digest")
    result["ledger_digest"] = prior.sha256(prior.canonical(result))
    return result


def current_inputs(project_root: Path, old: dict) -> dict[str, str]:
    return {relative: prior.sha256(checked_bytes(project_root / relative, project_root))
            for relative in old["source_inputs_sha256"]}


def preview(project_root: Path, baseline_catalog: Path, generated_at: str) -> dict:
    project_root = project_root.resolve()
    knowledge_root = project_root / "knowledge-retrieval"
    gov = knowledge_root / "10_GOVERNANCE/global-markdown-first-catalog"
    old_path = gov / "FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json"
    require(prior.sha256(checked_bytes(old_path, project_root)) == OLD_LEDGER_SHA,
            "r08_sha_drift")
    require(baseline_catalog.is_file() and not baseline_catalog.is_symlink(),
            "baseline_missing_or_symlink")
    baseline_bytes = baseline_catalog.read_bytes()
    require(prior.sha256(baseline_bytes) == OLD_CATALOG_SHA, "baseline_catalog_sha_drift")
    before = json.loads(baseline_bytes)
    old = json.loads(old_path.read_text(encoding="utf-8"))
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.utcoffset() is not None,
            "generated_at_timezone_required")
    day = moment.astimezone(ZoneInfo("Asia/Shanghai")).date().isoformat()
    require(day == datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat(),
            "business_day_not_current")
    after = builder.build_records(knowledge_root, day)
    delta.audit_delta(before, after, knowledge_root)
    with tempfile.TemporaryDirectory(prefix="paishu-independent-policy-preview-") as folder:
        stage = Path(folder)
        builder.write_catalog(stage, after)
        for name in prior.CATALOG_FILES:
            require((stage / name).read_bytes() == checked_bytes(gov / name, project_root),
                    "catalog_file_drift:" + name)
    updated = compose(old, before, after, knowledge_root, generated_at,
                      current_inputs(project_root, old))
    return {"ok": True, "mode": "read_only_preview", "old_ids": 763,
            "new_ids": 5, "total_ids": 768,
            "ledger_digest": updated["ledger_digest"],
            "json_sha256": prior.sha256(prior.pretty(updated)),
            "mutation_authority": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--baseline-catalog", type=Path, required=True)
    parser.add_argument("--generated-at", required=True)
    args = parser.parse_args()
    try:
        result = preview(args.project_root, args.baseline_catalog, args.generated_at)
    except (PreviewError, delta.DeltaError, prior.RefreshError, builder.CatalogError,
            OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc), "mutation_authority": False},
                         ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
