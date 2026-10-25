#!/usr/bin/env python3
"""Recheck current review prefixes after the health49 limited-card batch."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_core_format_r04 as batch

batch.QUEUE = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r11__20260929.json"
batch.QUEUE_SHA = "a12f8297a070cd0aceb2e9452c48a11c67812444d7f2abd8c6e84c042585a7ad"
batch.OLD = batch.CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r09__20260929.json"
batch.OLD_SHA = "b3ce64518d0945393900f1acffb9a2a4506601985dd22f803d1c7d5bbbca105b"
batch.EXPECTED_COUNT = 11
batch.SCHEMA_VERSION = "paishu/review658-core-format-audit-v10"
batch.NEW_LABEL = "r10"
batch.OLD_LABEL = "r09"
batch.QUEUE_LABEL = "r11"
batch.OLD_DIRECT = 225
batch.OLD_NONDIRECT = 374
batch.CHANGED_REVIEW_LABEL = "source_bounded_limited_historical_claim"


if __name__ == "__main__":
    batch.main()
