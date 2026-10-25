#!/usr/bin/env python3
"""Recheck current Core prefixes after safe45 review-only switch."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_core_format_r04 as batch

batch.QUEUE = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json"
batch.QUEUE_SHA = "a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a"
batch.OLD = batch.CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r05__20260929.json"
batch.OLD_SHA = "66edf635a1f71961b9fd536909fccb8d79867f4f14d5611f0d7d1b88b3f8c62e"
batch.EXPECTED_COUNT = 9
batch.SCHEMA_VERSION = "paishu/review658-core-format-audit-v6"
batch.NEW_LABEL = "r06"
batch.OLD_LABEL = "r05"
batch.QUEUE_LABEL = "r07"
batch.OLD_DIRECT = 248
batch.OLD_NONDIRECT = 351


if __name__ == "__main__":
    batch.main()
