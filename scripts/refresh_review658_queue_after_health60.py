#!/usr/bin/env python3
"""Rebase review658 queue after the exact HEALTH60 limited-card transaction."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_queue_after_pattern99 as batch

batch.OLD = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r11__20260929.json"
batch.LEDGER = batch.CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r27__20260929.json"
batch.MANIFEST = batch.CATALOG / "REVIEW658_HEALTH60_REVISION_PRESTATE__20260929.json"
batch.EXPECTED = {
    batch.OLD: "a12f8297a070cd0aceb2e9452c48a11c67812444d7f2abd8c6e84c042585a7ad",
    batch.LEDGER: "3971ebb9b2c5f00861c337dfd99deec6324ae1a93978094d1ee3709c6b2747ad",
    batch.MANIFEST: "dc672dfbbc9fb43994baaf8c47949b98b9e9f9635a360b05cfb7ea5158775131",
    batch.SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    batch.VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
batch.EXPECTED_COUNT = 8
batch.LIMITED_TOTAL = 285
batch.FORMAL_VERSIONS = 1181
batch.PREFIX_REMAINING = 206
batch.OLD_QUEUE_LABEL = "r11"
batch.NEW_QUEUE_LABEL = "r12"
batch.OLD_FORMAT_LABEL = "r10"
batch.LEDGER_LABEL = "r27"
batch.EVIDENCE_LAYER = "health60_source_bounded_limited8_revision"
batch.SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v12"
batch.REVISION_DESCRIPTION = " SOURCE 行位限定的当前 review MD"
batch.LIMITED_DESCRIPTION = "有限历史命题 review 新版"
batch.LIMITED_INTERPRETATION = "limited-claim cards"


if __name__ == "__main__":
    batch.main()
