#!/usr/bin/env python3
"""Prepare exact 28 review cards from the accepted pattern45 follow-up."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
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
INPUTS = {
    GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r20__20260929.json": "sha256:bfe765597639e228c789b1c02f6867268c57a2eb021584afae6c1787df717f6e",
    GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r05__20260929.json": "sha256:fd43aa3de17492c9e1437acafaaaa5584ef845984d736e8625edb7411a4cc77f",
    GLOBAL + "REVIEW658_CORE_FORMAT_AUDIT__r04__20260929.json": "sha256:de721b018564724121d85693a8039079df86a333daf9a6ccadbd72a314d54559",
    GLOBAL + "review658-semantic-triage/REVIEW658_PATTERN299_CLAIM_TRIAGE__20260929.json": "sha256:84bdfd4ec48233894d0b509050de50429f9b72acb5e964f7d2e8219786e29a2a",
    GLOBAL + "review658-semantic-triage/REVIEW658_PATTERN45_FOLLOWUP__20260929.json": "sha256:a28ee0968310710b81c01c92aa8b2c3c874ba16eddcdf91de87359cc38f002bc",
}
LEDGER, QUEUE, FORMAT, OLD_TRIAGE, TRIAGE = INPUTS
TARGET_REASON = "not_yet_line_reviewed_in_bounded_pass"
EXPECTED_TARGET = 45
EXPECTED_CLAIMS = 28
EXPECTED_HELD = 17
MANIFEST_STEM = "REVIEW658_PATTERN45_REVISION_PRESTATE"


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def prepare(root: Path, business_date: str, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == business_date,
            "business_date_changed")
    root = root.resolve()
    require(root.is_dir() and not root.is_symlink(), "knowledge_root_missing")
    for rel, expected in INPUTS.items():
        require(ledger.sha256(batch.regular(root / rel)) == expected,
                "frozen_input_drift:" + rel)
    catalog = json.loads(batch.regular(root / (GLOBAL + "catalog.json")))
    current = {r["knowledge_id"]: r for r in catalog["documents"]}
    prior = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / LEDGER))["records"]}
    queue = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / QUEUE))["records"]}
    fmt = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / FORMAT))["records"]}
    old_triage = json.loads(batch.regular(root / OLD_TRIAGE))
    triage = json.loads(batch.regular(root / TRIAGE))
    claims, held = triage["reviewed_records"], triage["unreviewed_records"]
    target = {r["knowledge_id"] for r in old_triage["unreviewed_records"]
              if r["reason"] == TARGET_REASON}
    claim_ids = {r["knowledge_id"] for r in claims}
    held_ids = {r["knowledge_id"] for r in held}
    require(len(target) == EXPECTED_TARGET and
            len(claims) == len(claim_ids) == EXPECTED_CLAIMS and
            len(held) == len(held_ids) == EXPECTED_HELD and not claim_ids & held_ids and
            claim_ids | held_ids == target and
            set(triage["all_target_knowledge_ids"]) == target,
            "triage_population_drift")
    source_rows = batch.table_rows(root / ASSET / validator.GOVERNANCE_DIR /
                                   "SOURCE_INDEX.md", "SOURCE_INDEX.md")
    outputs: dict[str, bytes] = {}
    items = []
    source_paths: set[str] = set()
    stamp = business_date.replace("-", "")
    for claim in sorted(claims, key=lambda c: c["knowledge_id"]):
        kid = claim["knowledge_id"]
        require(kid in current and kid in prior and kid in queue and kid in fmt and
                prior[kid]["status"] == queue[kid]["status"] == "review" and
                current[kid]["access_tier"] == queue[kid]["access_tier"] == "internal" and
                fmt[kid]["format_signal"] == "direct_source_yaml_prefix" and
                not queue[kid]["current_third_party_insert_flagged"] and
                not queue[kid]["prior_local_only_stop"] and
                claim["whole_document_reviewed"] is False and
                claim["activation_ready"] is False and
                claim["suggested_disposition"] == "unknown",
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
    manifest_path = root / (GLOBAL + f"{MANIFEST_STEM}__{stamp}.json")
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
