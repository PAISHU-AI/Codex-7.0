#!/usr/bin/env python3
"""Prepare exact 99 local-only review cards from accepted pattern299 claims."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator
from scripts.prepare_review658_limited50_revision import card, LOCATOR


GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog/"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
LEDGER = GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r19__20260929.json"
LEDGER_SHA = "sha256:cda99791b3b9430723448831980b1ed76873db2d84d8004c0445c1f01e579c6b"
QUEUE = GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r04__20260929.json"
QUEUE_SHA = "sha256:ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168"
FORMAT = GLOBAL + "REVIEW658_CORE_FORMAT_AUDIT__r03__20260929.json"
FORMAT_SHA = "sha256:591529698b57d7fcc7beeaea76a8c9ee3d40f5d0e8e37aff590572ed0a71c2eb"
RISK = GLOBAL + "review658-semantic-triage/REVIEW658_PATTERN299_REDACTED_TRIAGE__r02__20260929.json"
RISK_SHA = "sha256:5887f8d72a4707beeea73b832adf912a03c68aff156d37b91824ccd1cfd7d017"
TRIAGE = GLOBAL + "review658-semantic-triage/REVIEW658_PATTERN299_CLAIM_TRIAGE__20260929.json"
TRIAGE_SHA = "sha256:84bdfd4ec48233894d0b509050de50429f9b72acb5e964f7d2e8219786e29a2a"


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def prepare(root: Path, business_date: str, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == business_date,
            "business_date_changed")
    stamp = business_date.replace("-", "")
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "knowledge_root_missing")
    for rel, expected in ((LEDGER, LEDGER_SHA), (QUEUE, QUEUE_SHA),
                          (FORMAT, FORMAT_SHA), (RISK, RISK_SHA),
                          (TRIAGE, TRIAGE_SHA)):
        require(ledger.sha256(batch.regular(root / rel)) == expected,
                "frozen_input_drift:" + rel)
    catalog = json.loads(batch.regular(root / (GLOBAL + "catalog.json")))
    current = {r["knowledge_id"]: r for r in catalog["documents"]}
    prior = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / LEDGER))["records"]}
    queue = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / QUEUE))["records"]}
    fmt = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / FORMAT))["records"]}
    risk = json.loads(batch.regular(root / RISK))
    triage = json.loads(batch.regular(root / TRIAGE))
    claims = triage["reviewed_records"]
    held = triage["unreviewed_records"]
    risk_ids = {r["knowledge_id"] for r in risk["records"]}
    claim_ids = {r["knowledge_id"] for r in claims}
    held_ids = {r["knowledge_id"] for r in held}
    require(len(risk_ids) == 299 and len(claim_ids) == len(claims) == 99 and
            len(held_ids) == len(held) == 200 and not claim_ids & held_ids and
            claim_ids | held_ids == risk_ids and
            set(triage["all_target_knowledge_ids"]) == risk_ids,
            "triage_population_drift")
    require(not any(queue[k]["current_third_party_insert_flagged"] for k in claim_ids)
            and sum(bool(queue[k]["current_third_party_insert_flagged"])
                    for k in held_ids) == 30,
            "third_party_hold_drift")
    source_rows = batch.table_rows(root / ASSET / validator.GOVERNANCE_DIR /
                                   "SOURCE_INDEX.md", "SOURCE_INDEX.md")
    outputs: dict[str, bytes] = {}
    items: list[dict[str, str]] = []
    source_paths: set[str] = set()
    for claim in sorted(claims, key=lambda c: c["knowledge_id"]):
        kid = claim["knowledge_id"]
        require(kid in current and kid in prior and kid in queue and kid in fmt and
                prior[kid]["status"] == queue[kid]["status"] == "review" and
                current[kid]["access_tier"] == queue[kid]["access_tier"] == "internal" and
                fmt[kid]["format_signal"] == "direct_source_yaml_prefix" and
                not queue[kid]["prior_local_only_stop"] and
                claim["whole_document_reviewed"] is False and
                claim["activation_ready"] is False and
                claim["suggested_disposition"] == "unknown" and
                claim["current_applicability"] == "unknown",
                "selection_scope_drift:" + kid)
        old_full = current[kid]["document_path"]
        require(old_full == prior[kid]["current_document_path"] ==
                claim["current_md_path"].removeprefix("knowledge-retrieval/") ==
                queue[kid]["current_md"]["path"].removeprefix("knowledge-retrieval/") and
                old_full.startswith(ASSET + "/10_知识文档_KB/") and
                old_full.endswith("__20260917.md"),
                "current_document_drift:" + kid)
        old_bytes = batch.regular(root / old_full)
        require(ledger.sha256(old_bytes) == prior[kid]["current_document_sha256"] ==
                queue[kid]["current_md"]["sha256"] == claim["current_md_sha256"],
                "old_md_sha_drift:" + kid)
        meta = validator.parse_frontmatter(root / old_full)
        require(meta["knowledge_id"] == meta["id"] == kid and
                validator.split_values(meta["source_ids"]) == current[kid]["source_ids"] and
                meta["source_ref"] == current[kid]["source_ref"],
                "metadata_lineage_drift:" + kid)
        locator = LOCATOR.fullmatch(claim["source_line_locator"])
        require(locator is not None and locator.group(1) == claim["source_id"],
                "source_locator_drift:" + kid)
        reviewed_source_seen = False
        for sid in current[kid]["source_ids"]:
            row = batch.one(source_rows, source_id=sid)
            source_full = ASSET + "/" + row["relative_path"]
            source_bytes = batch.regular(root / source_full)
            require(row["sha256"] == ledger.sha256(source_bytes) and
                    row["access_tier"] == "internal" and
                    kid in validator.split_values(row["linked_knowledge_ids"]),
                    "registered_source_drift:" + kid + ":" + sid)
            source_paths.add(source_full)
            if sid == claim["source_id"]:
                reviewed_source_seen = True
                require(claim["source_path"].removeprefix("knowledge-retrieval/") == source_full and
                        claim["source_sha256"] == row["sha256"],
                        "reviewed_source_drift:" + kid)
                lines = source_bytes.decode("utf-8").splitlines()
                start, end = int(locator.group(2)), int(locator.group(3))
                require(0 < start <= end <= len(lines) and
                        "\n".join(lines[start - 1:end]) in old_bytes.decode("utf-8"),
                        "source_line_not_in_old_md:" + kid)
        require(reviewed_source_seen, "reviewed_source_not_registered:" + kid)
        old_rel = Path(old_full).relative_to(ASSET).as_posix()
        new_rel = old_rel.replace("__20260917.md", f"__{stamp}.md")
        new_full = ASSET + "/" + new_rel
        require(not (root / new_full).exists(), "new_file_occupied:" + kid)
        outputs[new_full] = card(old_bytes.decode("utf-8"), meta, old_rel,
                                 claim, claim["source_sha256"], business_date)
        items.append({"knowledge_id": kid, "asset_path": ASSET,
                      "old_file": old_rel, "new_file": new_rel})
    required = {batch.MARKER, *(batch.GLOBAL + "/" + name for name in batch.OUTPUTS)}
    required.update(source_paths)
    required.update(ASSET + "/" + validator.GOVERNANCE_DIR + "/" + name
                    for name in batch.INDEXES)
    for item in items:
        required.add(item["asset_path"] + "/" + item["old_file"])
        required.add(item["asset_path"] + "/" + item["new_file"])
    hashes = {rel: "sha256:" + batch.sha(outputs[rel] if rel in outputs else
                                         batch.regular(batch.ensure_parents(root, rel)))
              for rel in sorted(required)}
    manifest = {"schema_version": batch.SCHEMA, "business_date": business_date,
                "items": items, "sha256": hashes}
    payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "selected": len(items), "new_md_candidates": len(outputs),
              "unique_registered_sources": len(source_paths),
              "manifest_sha256": ledger.sha256(payload)}
    if not apply:
        return result
    created: list[Path] = []
    manifest_path = root / (GLOBAL + f"REVIEW658_PATTERN99_REVISION_PRESTATE__{stamp}.json")
    try:
        for rel, data in sorted(outputs.items()):
            path = root / rel
            with path.open("xb") as stream:
                created.append(path)
                stream.write(data)
        with manifest_path.open("xb") as stream:
            created.append(manifest_path)
            stream.write(payload)
    except Exception:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--business-date", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.root, args.business_date, args.apply),
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
