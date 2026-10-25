#!/usr/bin/env python3
"""Rebase the exact 658-ID queue to r22 after safe45 revision."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_queue_after_pattern99 as batch

batch.OLD = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r06__20260929.json"
batch.LEDGER = batch.CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json"
batch.MANIFEST = batch.CATALOG / "REVIEW658_SAFE45_REVISION_PRESTATE__20260929.json"
batch.EXPECTED = {
    batch.OLD: "30e4e4344f0553fa27a730823d8a691d170d0d065f9ead352c14f46bac921763",
    batch.LEDGER: "1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688",
    batch.MANIFEST: "afa677eb6618ce1fda7ba14883ab7b695a7441d1ef8b740b22958ed60e75fa9b",
    batch.SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    batch.VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
batch.EXPECTED_COUNT = 9
batch.LIMITED_TOTAL = 252
batch.FORMAL_VERSIONS = 1148
batch.PREFIX_REMAINING = 239
batch.OLD_QUEUE_LABEL = "r06"
batch.NEW_QUEUE_LABEL = "r07"
batch.OLD_FORMAT_LABEL = "r05"
batch.LEDGER_LABEL = "r22"
batch.EVIDENCE_LAYER = "safe45_followup_limited9_current_revision"
batch.SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v7"


if __name__ == "__main__":
    batch.main()
