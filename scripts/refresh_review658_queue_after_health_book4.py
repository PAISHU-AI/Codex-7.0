#!/usr/bin/env python3
"""Rebase the exact 658-ID queue after four health-report review short cards."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_queue_after_pattern99 as batch

batch.OLD = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json"
batch.LEDGER = batch.CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r23__20260929.json"
batch.MANIFEST = batch.CATALOG / "REVIEW658_HEALTH_BOOK4_REVISION_PRESTATE__20260929.json"
batch.EXPECTED = {
    batch.OLD: "a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a",
    batch.LEDGER: "ef647bda7eec561e380064298291053272832899742197c8ac38de465b3249e2",
    batch.MANIFEST: "c8a975a8c9cd7a90aba915d56e939e65180233504967a61efd3377236434b79d",
    batch.SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    batch.VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
batch.EXPECTED_COUNT = 4
batch.LIMITED_TOTAL = 256
batch.FORMAL_VERSIONS = 1152
batch.PREFIX_REMAINING = 235
batch.OLD_QUEUE_LABEL = "r07"
batch.NEW_QUEUE_LABEL = "r08"
batch.OLD_FORMAT_LABEL = "r06"
batch.LEDGER_LABEL = "r23"
batch.EVIDENCE_LAYER = "health_book4_first_party_bibliographic_limited_revision"
batch.SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v8"


if __name__ == "__main__":
    batch.main()
