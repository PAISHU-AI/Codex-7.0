#!/usr/bin/env python3
"""Rebase review658 queue after the HEALTH42 limited-card transaction."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_queue_after_pattern99 as batch

batch.OLD = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r12__20260929.json"
batch.LEDGER = batch.CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r28__20260929.json"
batch.MANIFEST = batch.CATALOG / "REVIEW658_HEALTH42_REVISION_PRESTATE__20260929.json"
batch.EXPECTED = {
    batch.OLD: "3215d45fef7159dc132502113e47bf9a312cc9a434f072eced45d26b6c3db78e",
    batch.LEDGER: "a98fad313f78fbb8189a191ab14ac9dd2ca9a407a629d381b6cca2b0274f3694",
    batch.MANIFEST: "fefb82893459701d6b4eb9c99411d2ce39abcad56dafe57802e44ff144e0016e",
    batch.SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    batch.VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
batch.EXPECTED_COUNT = 5
batch.LIMITED_TOTAL = 290
batch.FORMAL_VERSIONS = 1186
batch.PREFIX_REMAINING = 201
batch.OLD_QUEUE_LABEL = "r12"
batch.NEW_QUEUE_LABEL = "r13"
batch.OLD_FORMAT_LABEL = "r11"
batch.LEDGER_LABEL = "r28"
batch.EVIDENCE_LAYER = "health42_source_bounded_limited5_revision"
batch.SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v13"
batch.REVISION_DESCRIPTION = " SOURCE 行位限定的当前 review MD"
batch.LIMITED_DESCRIPTION = "有限历史命题 review 新版"
batch.LIMITED_INTERPRETATION = "limited-claim cards"


if __name__ == "__main__":
    batch.main()
