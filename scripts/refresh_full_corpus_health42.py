#!/usr/bin/env python3
"""Rebase full-corpus navigation after the remaining HEALTH42 selection."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_full_corpus_health60 as batch

G = batch.GLOBAL
batch.OLD_JSON = G / "FULL_CORPUS_DISPOSITION_LEDGER__r27__20260929.json"
batch.OLD_MD = G / "FULL_CORPUS_DISPOSITION_LEDGER__r27__20260929.md"
batch.NEW_JSON = G / "FULL_CORPUS_DISPOSITION_LEDGER__r28__20260929.json"
batch.NEW_MD = G / "FULL_CORPUS_DISPOSITION_LEDGER__r28__20260929.md"
batch.MANIFEST = G / "REVIEW658_HEALTH42_REVISION_PRESTATE__20260929.json"
batch.RECEIPT = G / "review658-semantic-triage/HEALTH42_REVIEW_RECEIPT__20260929.json"
batch.OLD_JSON_SHA = "sha256:3971ebb9b2c5f00861c337dfd99deec6324ae1a93978094d1ee3709c6b2747ad"
batch.OLD_MD_SHA = "sha256:5f42e344e2bf88471ba1030b6fa99023e38d0003cfe7117c1e10c67f76be0e33"
batch.OLD_DIGEST = "sha256:9e05b6c513272d014d4805ead19d1d307cb6028279198e1d8ce5948b83be5b5c"
batch.MANIFEST_SHA = "sha256:fefb82893459701d6b4eb9c99411d2ce39abcad56dafe57802e44ff144e0016e"
batch.RECEIPT_SHA = "sha256:fe77dffb4990471b519504987464403c62d52bf4071e58d4b33a0375a9d4fa9e"
batch.BATCH_NAME = "HEALTH42"
batch.RECEIPT_LABEL = "精确收据"
batch.OLD_LABEL = "r27"
batch.NEW_LABEL = "r28"
batch.EXPECTED_TARGET_COUNT = 5
batch.BATCH_COVERAGE = 39
batch.BATCH_HOLD = 34


if __name__ == "__main__":
    raise SystemExit(batch.main())
