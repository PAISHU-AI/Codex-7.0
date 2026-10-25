#!/usr/bin/env python3
"""Refresh r22 after exactly 9 safe45 review-only Markdown switches."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import refresh_full_corpus_pattern99 as batch

batch.OLD_JSON = batch.GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r21__20260929.json"
batch.OLD_MD = batch.GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r21__20260929.md"
batch.NEW_JSON = batch.GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json"
batch.NEW_MD = batch.GLOBAL / "FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.md"
batch.MANIFEST = batch.GLOBAL / "REVIEW658_SAFE45_REVISION_PRESTATE__20260929.json"
batch.OLD_JSON_SHA = "sha256:6a00ce956442bcaf6feb16a040cdf8dae5d9d9f6ced63f44340e7859fe5db9c6"
batch.OLD_MD_SHA = "sha256:4e5bff973e4cd802c2c4c9a8ca567cb648fb05d199c9834b33e1c438fdf1f8a3"
batch.OLD_DIGEST = "sha256:21d04e4f3bdc184fc7c45791cb950fa12c91b8a373f15f4d860d73454348cf57"
batch.MANIFEST_SHA = "sha256:afa677eb6618ce1fda7ba14883ab7b695a7441d1ef8b740b22958ed60e75fa9b"
batch.EXPECTED_COUNT = 9
batch.OLD_LABEL = "r21"
batch.NEW_LABEL = "r22"
batch.BATCH_SENTENCE = "9 项仅将可定位的来源转写整理为一条有限历史命题；"


if __name__ == "__main__":
    raise SystemExit(batch.main())
