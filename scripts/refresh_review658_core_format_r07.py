#!/usr/bin/env python3
"""Recheck current Core prefixes after four health-report review switches."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_core_format_r04 as batch

batch.QUEUE = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r08__20260929.json"
batch.QUEUE_SHA = "7d29d74020777c8bfe87ac20e4396ef65a805d01c6798e46911770506597d4b8"
batch.OLD = batch.CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r06__20260929.json"
batch.OLD_SHA = "a57c2de4f4690eea62296ae32e95efbef7cc49c719e7ba506c2250e66b4861b1"
batch.EXPECTED_COUNT = 4
batch.SCHEMA_VERSION = "paishu/review658-core-format-audit-v7"
batch.NEW_LABEL = "r07"
batch.OLD_LABEL = "r06"
batch.QUEUE_LABEL = "r08"
batch.OLD_DIRECT = 239
batch.OLD_NONDIRECT = 360


if __name__ == "__main__":
    batch.main()
