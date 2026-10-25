#!/usr/bin/env python3
"""Recheck 658 Core prefixes after two bounded OTHER3 template-card revisions."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_core_format_r04 as batch

batch.QUEUE = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r10__20260929.json"
batch.QUEUE_SHA = "473219777b4e790b35b232305c227bd954c02b196690e10a4090ff1cbd38cb12"
batch.OLD = batch.CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r08__20260929.json"
batch.OLD_SHA = "87f7d96ffdb23c591b9d637a23152ef9b102b866d1428311902f31525e7405c2"
batch.EXPECTED_COUNT = 2
batch.SCHEMA_VERSION = "paishu/review658-core-format-audit-v9"
batch.NEW_LABEL = "r09"
batch.OLD_LABEL = "r08"
batch.QUEUE_LABEL = "r10"
batch.OLD_DIRECT = 227
batch.OLD_NONDIRECT = 372
batch.CHANGED_REVIEW_LABEL = "limited_historical_template_structure_only"

if __name__ == "__main__":
    batch.main()
