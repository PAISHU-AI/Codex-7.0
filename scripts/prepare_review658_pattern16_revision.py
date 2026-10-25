#!/usr/bin/env python3
"""Prepare eight source-bounded review-card candidates from the pattern16 follow-up.

Dry-run is the default and writes nothing. ``--apply`` creates only new Markdown
candidate versions and an exact-prestate manifest; it does not switch indexes.
"""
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
from scripts.prepare_review658_limited66_revision import CONTACT, safe_line


GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog/"
ASSET = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
INPUTS = {
    GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r23__20260929.json":
        "sha256:ef647bda7eec561e380064298291053272832899742197c8ac38de465b3249e2",
    GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r08__20260929.json":
        "sha256:7d29d74020777c8bfe87ac20e4396ef65a805d01c6798e46911770506597d4b8",
    GLOBAL + "REVIEW658_CORE_FORMAT_AUDIT__r07__20260929.json":
        "sha256:a739722a530b32f0ba0803e24cdc0e41061ffb2af9eab44bd514972883630b5a",
    GLOBAL + "review658-semantic-triage/REVIEW658_PATTERN299_CLAIM_TRIAGE__20260929.json":
        "sha256:84bdfd4ec48233894d0b509050de50429f9b72acb5e964f7d2e8219786e29a2a",
    GLOBAL + "review658-semantic-triage/REVIEW658_PATTERN16_FOLLOWUP__20260929.json":
        "sha256:7b48b49202d2168057a7d2d4d2d74cf5b835bc782c2b36f8c0437e1421ecaa7c",
}
LEDGER, QUEUE, FORMAT, OLD_TRIAGE, TRIAGE = INPUTS
TARGET_REASON = "not_yet_line_reviewed_in_bounded_pass"
MANIFEST_STEM = "REVIEW658_PATTERN16_REVISION_PRESTATE"
PRIOR_FOLLOWUP = GLOBAL + "review658-semantic-triage/REVIEW658_PATTERN45_FOLLOWUP__20260929.json"
PRIOR_FOLLOWUP_SHA = "sha256:a28ee0968310710b81c01c92aa8b2c3c874ba16eddcdf91de87359cc38f002bc"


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
    require(ledger.sha256(batch.regular(root / PRIOR_FOLLOWUP)) == PRIOR_FOLLOWUP_SHA,
            "prior_completed_batch_drift")

    catalog = json.loads(batch.regular(root / (GLOBAL + "catalog.json")))
    current = {r["knowledge_id"]: r for r in catalog["documents"]}
    prior = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / LEDGER))["records"]}
    queue = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / QUEUE))["records"]}
    fmt = {r["knowledge_id"]: r for r in json.loads(batch.regular(root / FORMAT))["records"]}
    old_triage = json.loads(batch.regular(root / OLD_TRIAGE))
    triage = json.loads(batch.regular(root / TRIAGE))
    completed_45 = {r["knowledge_id"] for r in json.loads(
        batch.regular(root / PRIOR_FOLLOWUP))["reviewed_records"]}
    completed_99 = {r["knowledge_id"] for r in old_triage["reviewed_records"]}
    prior_unreviewed = {r["knowledge_id"]: r for r in old_triage["unreviewed_records"]
                         if r["reason"] == TARGET_REASON}
    target = {kid for kid in prior_unreviewed
              if kid in fmt and fmt[kid]["format_signal"] == "direct_source_yaml_prefix"}
    claims = {r["knowledge_id"]: r for r in triage["reviewed_records"]}
    held = {r["knowledge_id"]: r for r in triage["unreviewed_records"]}
    require(len(prior_unreviewed) == 45 and len(target) == 16 and
            len(claims) == len(triage["reviewed_records"]) == 8 and
            len(held) == len(triage["unreviewed_records"]) == 8 and
            not claims.keys() & held.keys() and claims.keys() | held.keys() == target and
            not target & (completed_45 | completed_99) and
            triage["summary"]["target_ids"] == 16 and
            triage["summary"]["limited_claim_candidate_ids"] == 8 and
            triage["summary"]["hold_ids"] == 8 and
            triage["method"]["whole_document_currentness_rights_privacy_acceptance"] is False,
            "triage_population_drift")
    for rel, expected in triage["prestate"].items():
        path = next((name for name in INPUTS if name.endswith("/" + rel)), None)
        require(path is not None and INPUTS[path] == expected,
                "triage_prestate_drift:" + rel)
    source_rows = batch.table_rows(root / ASSET / validator.GOVERNANCE_DIR /
                                   "SOURCE_INDEX.md", "SOURCE_INDEX.md")

    outputs: dict[str, bytes] = {}
    items: list[dict[str, str]] = []
    source_paths: set[str] = set()
    stamp = business_date.replace("-", "")
    for kid in sorted(claims):
        claim = claims[kid]
        base = prior_unreviewed[kid]
        require(kid in current and kid in prior and kid in queue and kid in fmt and
                claim["classification"] == "limited_claim_candidate" and
                prior[kid]["status"] == queue[kid]["status"] == "review" and
                current[kid]["access_tier"] == queue[kid]["access_tier"] == "internal" and
                fmt[kid]["format_signal"] == "direct_source_yaml_prefix" and
                not queue[kid]["current_third_party_insert_flagged"] and
                not queue[kid]["prior_local_only_stop"] and
                base["whole_document_reviewed"] is False and
                base["activation_ready"] is False and
                claim["whole_document_reviewed"] is False and
                claim["activation_ready"] is False and
                claim["suggested_disposition"] == "unknown" and
                claim["current_applicability"] == "unknown" and
                claim["privacy_clearance"] == "not_granted",
                "selection_scope_drift:" + kid)
        old_full = current[kid]["document_path"]
        require(old_full == prior[kid]["current_document_path"] ==
                base["current_md_path"].removeprefix("knowledge-retrieval/") ==
                queue[kid]["current_md"]["path"].removeprefix("knowledge-retrieval/") and
                old_full.startswith(ASSET + "/10_知识文档_KB/") and
                old_full.endswith("__20260917.md"),
                "current_document_drift:" + kid)
        old_bytes = batch.regular(root / old_full)
        require(ledger.sha256(old_bytes) == prior[kid]["current_document_sha256"] ==
                queue[kid]["current_md"]["sha256"] == base["current_md_sha256"],
                "old_md_sha_drift:" + kid)
        meta = validator.parse_frontmatter(root / old_full)
        require(meta["knowledge_id"] == meta["id"] == kid and
                validator.split_values(meta["source_ids"]) == current[kid]["source_ids"] and
                meta["source_ref"] == current[kid]["source_ref"],
                "metadata_lineage_drift:" + kid)

        locator = LOCATOR.fullmatch(claim["source_line_locator"])
        require(locator is not None and locator.group(1) == base["source_id"],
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
            if sid == base["source_id"]:
                reviewed_source_seen = True
                require(base["source_path"].removeprefix("knowledge-retrieval/") == source_full and
                        base["source_sha256"] == row["sha256"],
                        "reviewed_source_drift:" + kid)
                lines = source_bytes.decode("utf-8").splitlines()
                start, end = int(locator.group(2)), int(locator.group(3))
                require(0 < start <= end <= len(lines) and
                        "\n".join(lines[start - 1:end]) in old_bytes.decode("utf-8"),
                        "source_line_not_in_old_md:" + kid)
                neighborhood = "\n".join(lines[max(0, start - 3):min(len(lines), end + 2)])
                require(not CONTACT.search(neighborhood), "contact_in_claim_neighborhood:" + kid)
        require(reviewed_source_seen, "reviewed_source_not_registered:" + kid)

        old_rel = Path(old_full).relative_to(ASSET).as_posix()
        new_rel = old_rel.replace("__20260917.md", f"__{stamp}.md")
        new_full = ASSET + "/" + new_rel
        require(not (root / new_full).exists(), "new_file_occupied:" + kid)
        bounded = {**base, **claim}
        text = card(old_bytes.decode("utf-8"), meta, old_rel,
                    bounded, base["source_sha256"], business_date).decode("utf-8")
        detail = safe_line(claim["specific_unverified_points"], "specific_unverified_points")
        heading = "## Usage boundary\n"
        require(text.count(heading) == 1, "card_structure_drift:" + kid)
        text = text.replace(heading, f"- 本条尚未核实：{detail}。\n\n" + heading, 1)
        outputs[new_full] = text.encode("utf-8")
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
              "target": len(target), "selected": len(items), "held": len(held),
              "new_md_candidates": len(outputs),
              "unique_registered_sources": len(source_paths),
              "manifest_sha256": ledger.sha256(payload),
              "prior_completed_followup_sha256": PRIOR_FOLLOWUP_SHA,
              "source_prestate": {rel: INPUTS[rel] for rel in INPUTS}}
    if not apply:
        return result
    created: list[Path] = []
    manifest_path = root / (GLOBAL + f"{MANIFEST_STEM}__{stamp}.json")
    try:
        for rel, data in sorted(outputs.items()):
            path = batch.ensure_parents(root, rel)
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
