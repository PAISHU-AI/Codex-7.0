#!/usr/bin/env python3
from __future__ import annotations
import importlib.util
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE '); ROOT=Path(__file__).resolve().parent
SOURCE=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-tier-fixed-rebuild-r2-20260825/validate_and_apply_current6.py'
spec=importlib.util.spec_from_file_location('tier_current_apply_final',SOURCE); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); module.ROOT=ROOT; module.STAGE=ROOT/'temp-current-exact6'; module.main()
