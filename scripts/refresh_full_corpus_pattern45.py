#!/usr/bin/env python3
"""Refresh r21 after exactly 28 pattern45 review-only Markdown switches."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_full_corpus_pattern99 as batch

batch.OLD_JSON = batch.GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r20__20260929.json"
batch.OLD_MD = batch.GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r20__20260929.md"
batch.NEW_JSON = batch.GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r21__20260929.json"
batch.NEW_MD = batch.GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r21__20260929.md"
batch.MANIFEST = batch.GLOBAL / "REVIEW658_PATTERN45_REVISION_PRESTATE__20260929.json"
batch.OLD_JSON_SHA = "sha256:bfe765597639e228c789b1c02f6867268c57a2eb021584afae6c1787df717f6e"
batch.OLD_MD_SHA = "sha256:1d22f92eabd3773fa15b2449bf1127aa03acf437f77680e9d80f6cf722f58a6f"
batch.OLD_DIGEST = "sha256:1bed739206884e0553fe4ada28042b13e94aa5d74540222e140b58e5f8f32fb5"
batch.MANIFEST_SHA = "sha256:2da2665872f4bdfe26d73fb77e870269380e8dc2d3c8b64a2fb8339deddbfd7f"
batch.EXPECTED_COUNT = 28
batch.OLD_LABEL = "r20"
batch.NEW_LABEL = "r21"
batch.BATCH_SENTENCE = "28 项仅将可定位的来源转写整理为一条有限历史命题；"


if __name__ == "__main__":
    raise SystemExit(batch.main())
