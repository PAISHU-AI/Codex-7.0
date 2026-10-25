#!/usr/bin/env python3
"""Rebase the exact review queue after eight pattern16 history-card revisions."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_queue_after_pattern99 as batch

batch.OLD = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r08__20260929.json"
batch.LEDGER = batch.CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r24__20260929.json"
batch.MANIFEST = batch.CATALOG / "REVIEW658_PATTERN16_REVISION_PRESTATE__20260929.json"
batch.EXPECTED = {
    batch.OLD: "7d29d74020777c8bfe87ac20e4396ef65a805d01c6798e46911770506597d4b8",
    batch.LEDGER: "c8fbbc163f9b8ed32472d502d161bca86a7a3f85493ce11987f12fd8b301bf70",
    batch.MANIFEST: "0dc0033f11a778593317088736bd7cc0a8011e796187ac09af8b0519e34a8e45",
    batch.SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    batch.VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
batch.EXPECTED_COUNT = 8
batch.LIMITED_TOTAL = 264
batch.FORMAL_VERSIONS = 1160
batch.PREFIX_REMAINING = 227
batch.OLD_QUEUE_LABEL = "r08"
batch.NEW_QUEUE_LABEL = "r09"
batch.OLD_FORMAT_LABEL = "r07"
batch.LEDGER_LABEL = "r24"
batch.EVIDENCE_LAYER = "pattern16_historical_claim_limited_revision"
batch.SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v9"

if __name__ == "__main__":
    batch.main()
