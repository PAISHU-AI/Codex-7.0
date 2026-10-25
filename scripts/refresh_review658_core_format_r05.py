#!/usr/bin/env python3
"""Recheck current Core prefixes after pattern45 review-only switch."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_review658_core_format_r04 as batch

batch.QUEUE = batch.CATALOG / "REVIEW658_SINGLE_PASS_TASK_QUEUE__r06__20260929.json"
batch.QUEUE_SHA = "30e4e4344f0553fa27a730823d8a691d170d0d065f9ead352c14f46bac921763"
batch.OLD = batch.CATALOG / "REVIEW658_CORE_FORMAT_AUDIT__r04__20260929.json"
batch.OLD_SHA = "de721b018564724121d85693a8039079df86a333daf9a6ccadbd72a314d54559"
batch.EXPECTED_COUNT = 28
batch.SCHEMA_VERSION = "paishu/review658-core-format-audit-v5"
batch.NEW_LABEL = "r05"
batch.OLD_LABEL = "r04"
batch.QUEUE_LABEL = "r06"
batch.OLD_DIRECT = 276
batch.OLD_NONDIRECT = 323


if __name__ == "__main__":
    batch.main()
