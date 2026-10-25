#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
SOURCE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/build_package20.py"
STAGE = Path(__file__).resolve().parent / "temp-current-exact6"

spec = importlib.util.spec_from_file_location("accepted_package20_builder", SOURCE)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)
module.STAGE = STAGE
module.main()
