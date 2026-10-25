#!/usr/bin/env python3
"""Recheck 658 current review prefixes after eight pattern16 revisions."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_core_format_r04 as batch

batch.QUEUE = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r09__20260929.json"
batch.QUEUE_SHA = "0f479ba506fe7c2ff6457dd40d941ba52f6afcf4e8a9a81d45749efbeb4edd5a"
batch.OLD = batch.CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r07__20260929.json"
batch.OLD_SHA = "a739722a530b32f0ba0803e24cdc0e41061ffb2af9eab44bd514972883630b5a"
batch.EXPECTED_COUNT = 8
batch.SCHEMA_VERSION = "paishu/review658-core-format-audit-v8"
batch.NEW_LABEL = "r08"
batch.OLD_LABEL = "r07"
batch.QUEUE_LABEL = "r09"
batch.OLD_DIRECT = 235
batch.OLD_NONDIRECT = 364

if __name__ == "__main__":
    batch.main()
