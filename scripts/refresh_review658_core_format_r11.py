#!/usr/bin/env python3
"""Recheck current review prefixes after the HEALTH60 limited-card batch."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_core_format_r04 as batch

batch.QUEUE = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r12__20260929.json"
batch.QUEUE_SHA = "3215d45fef7159dc132502113e47bf9a312cc9a434f072eced45d26b6c3db78e"
batch.OLD = batch.CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r10__20260929.json"
batch.OLD_SHA = "35163c37a61e7c5fcf86388a067220233377361b58511b6f93307a3891a683c2"
batch.EXPECTED_COUNT = 8
batch.SCHEMA_VERSION = "paishu/review658-core-format-audit-v11"
batch.NEW_LABEL = "r11"
batch.OLD_LABEL = "r10"
batch.QUEUE_LABEL = "r12"
batch.OLD_DIRECT = 214
batch.OLD_NONDIRECT = 385
batch.CHANGED_REVIEW_LABEL = "source_bounded_limited_historical_claim"


if __name__ == "__main__":
    batch.main()
