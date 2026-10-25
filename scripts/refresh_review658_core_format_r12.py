#!/usr/bin/env python3
"""Recheck current review prefixes after the HEALTH42 limited-card batch."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_core_format_r04 as batch

batch.QUEUE = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r13__20260929.json"
batch.QUEUE_SHA = "40dc0089221229547216c271631929eeb834eb5d2f48d1f6e51324a3da08a942"
batch.OLD = batch.CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r11__20260929.json"
batch.OLD_SHA = "03cb3ec2dd23d53a386713f7999a29127e72e74b790b95b5e0c9ae365bd25623"
batch.EXPECTED_COUNT = 5
batch.SCHEMA_VERSION = "paishu/review658-core-format-audit-v12"
batch.NEW_LABEL = "r12"
batch.OLD_LABEL = "r11"
batch.QUEUE_LABEL = "r13"
batch.OLD_DIRECT = 206
batch.OLD_NONDIRECT = 393
batch.CHANGED_REVIEW_LABEL = "source_bounded_limited_historical_claim"


if __name__ == "__main__":
    batch.main()
