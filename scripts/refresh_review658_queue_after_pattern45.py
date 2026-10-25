#!/usr/bin/env python3
"""Rebase the exact 658-ID queue to r21 after pattern45 revision."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_queue_after_pattern99 as batch

batch.OLD = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r05__20260929.json"
batch.LEDGER = batch.CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r21__20260929.json"
batch.MANIFEST = batch.CATALOG / "REVIEW658_PATTERN45_REVISION_PRESTATE__20260929.json"
batch.EXPECTED = {
    batch.OLD: "fd43aa3de17492c9e1437acafaaaa5584ef845984d736e8625edb7411a4cc77f",
    batch.LEDGER: "6a00ce956442bcaf6feb16a040cdf8dae5d9d9f6ced63f44340e7859fe5db9c6",
    batch.MANIFEST: "2da2665872f4bdfe26d73fb77e870269380e8dc2d3c8b64a2fb8339deddbfd7f",
    batch.SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    batch.VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
batch.EXPECTED_COUNT = 28
batch.LIMITED_TOTAL = 243
batch.FORMAL_VERSIONS = 1139
batch.PREFIX_REMAINING = 248
batch.OLD_QUEUE_LABEL = "r05"
batch.NEW_QUEUE_LABEL = "r06"
batch.OLD_FORMAT_LABEL = "r04"
batch.LEDGER_LABEL = "r21"
batch.EVIDENCE_LAYER = "pattern45_followup_limited28_current_revision"
batch.SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v6"


if __name__ == "__main__":
    batch.main()
