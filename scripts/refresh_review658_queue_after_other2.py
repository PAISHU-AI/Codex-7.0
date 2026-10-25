#!/usr/bin/env python3
"""Rebase the 658 review queue for the exact two OTHER3 template-card revisions."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_queue_after_pattern99 as batch

batch.OLD = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r09__20260929.json"
batch.LEDGER = batch.CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r25__20260929.json"
batch.MANIFEST = batch.CATALOG / "REVIEW658_OTHER2_REVISION_PRESTATE__20260929.json"
batch.EXPECTED = {
    batch.OLD: "0f479ba506fe7c2ff6457dd40d941ba52f6afcf4e8a9a81d45749efbeb4edd5a",
    batch.LEDGER: "5ddb508ed12fe31d9ce75b73b67fa6ae549386f29b0a90dbfdc80cd0cd3852a4",
    batch.MANIFEST: "5d9005427e1b03b364c0b353a4e97891c81324da65bcccb0236986b7b5c9367e",
    batch.SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    batch.VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
batch.EXPECTED_COUNT = 2
batch.LIMITED_TOTAL = 266
batch.FORMAL_VERSIONS = 1162
batch.PREFIX_REMAINING = 225
batch.OLD_QUEUE_LABEL = "r09"
batch.NEW_QUEUE_LABEL = "r10"
batch.OLD_FORMAT_LABEL = "r08"
batch.LEDGER_LABEL = "r25"
batch.EVIDENCE_LAYER = "other2_native_template_limited_review_revision"
batch.SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v10"
batch.REVISION_DESCRIPTION = " DOCX 段落／表格定位的历史模板 review 卡"
batch.LIMITED_DESCRIPTION = "有限 review 新版（含本批两份历史模板卡）"
batch.LIMITED_INTERPRETATION = "limited review revisions"

if __name__ == "__main__":
    batch.main()
