#!/usr/bin/env python3
"""Prepare 9 review cards from exact safe45 follow-up evidence."""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import prepare_review658_pattern45_revision as batch

batch.INPUTS = {
    batch.GLOBAL + "FULL_CORPUS_DISPOSITION_LEDGER__r21__20260929.json": "sha256:6a00ce956442bcaf6feb16a040cdf8dae5d9d9f6ced63f44340e7859fe5db9c6",
    batch.GLOBAL + "REVIEW658_SINGLE_PASS_TASK_QUEUE__r06__20260929.json": "sha256:30e4e4344f0553fa27a730823d8a691d170d0d065f9ead352c14f46bac921763",
    batch.GLOBAL + "REVIEW658_CORE_FORMAT_AUDIT__r05__20260929.json": "sha256:66edf635a1f71961b9fd536909fccb8d79867f4f14d5611f0d7d1b88b3f8c62e",
    batch.GLOBAL + "review658-semantic-triage/REVIEW658_SAFE119_SEMANTIC_TRIAGE__r02__20260928.json": "sha256:2f70961ccdf45ae2a336960b4a976bd15137ea384dd250ba8e22e991c9d2a221",
    batch.GLOBAL + "review658-semantic-triage/REVIEW658_SAFE45_FOLLOWUP__20260929.json": "sha256:ad5fe4338277377a0f76bdf5c8797f3109f816f7b10cded9611738134d6a895b",
}
batch.LEDGER, batch.QUEUE, batch.FORMAT, batch.OLD_TRIAGE, batch.TRIAGE = batch.INPUTS
batch.TARGET_REASON = "finite_claim_not_reviewed_in_this_wave"
batch.EXPECTED_TARGET = 45
batch.EXPECTED_CLAIMS = 9
batch.EXPECTED_HELD = 36
batch.MANIFEST_STEM = "REVIEW658_SAFE45_REVISION_PRESTATE"


if __name__ == "__main__":
    raise SystemExit(batch.main())
