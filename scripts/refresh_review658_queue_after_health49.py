#!/usr/bin/env python3
"""Rebase review658 queue after the exact health49 limited-card transaction."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_queue_after_pattern99 as batch

batch.OLD = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r10__20260929.json"
batch.LEDGER = batch.CATALOG / "FULL_CORPUS_DISPOSITION_LEDGER__r26__20260929.json"
batch.MANIFEST = batch.CATALOG / "REVIEW658_HEALTH49_REVISION_PRESTATE__20260929.json"
batch.EXPECTED = {
    batch.OLD: "473219777b4e790b35b232305c227bd954c02b196690e10a4090ff1cbd38cb12",
    batch.LEDGER: "a971e4e9b73308de98c54b81c04d5fc6e51d2a4f8dddce6e55fc1879f075d6fc",
    batch.MANIFEST: "fc563038bcd876e0b7c3d035ddead49ca39b92a833509de9fd76a6c7942237ef",
    batch.SOURCE_INDEX: "f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e",
    batch.VECTOR: "178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90",
}
batch.EXPECTED_COUNT = 11
batch.LIMITED_TOTAL = 277
batch.FORMAL_VERSIONS = 1173
batch.PREFIX_REMAINING = 214
batch.OLD_QUEUE_LABEL = "r10"
batch.NEW_QUEUE_LABEL = "r11"
batch.OLD_FORMAT_LABEL = "r09"
batch.LEDGER_LABEL = "r26"
batch.EVIDENCE_LAYER = "health49_source_bounded_limited11_revision"
batch.SCHEMA_VERSION = "paishu/review658-single-pass-task-queue-v11"
batch.REVISION_DESCRIPTION = " SOURCE 行位限定的当前 review MD"
batch.LIMITED_DESCRIPTION = "有限历史命题 review 新版"
batch.LIMITED_INTERPRETATION = "limited-claim cards"


if __name__ == "__main__":
    batch.main()
