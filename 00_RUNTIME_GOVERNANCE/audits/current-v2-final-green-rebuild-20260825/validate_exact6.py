#!/usr/bin/env python3
from __future__ import annotations
import importlib.util
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE '); ROOT=Path(__file__).resolve().parent
SOURCE=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/finalize_simplified_closure.py'
spec=importlib.util.spec_from_file_location('accepted_exact6_validator_final',SOURCE); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); module.ROOT=ROOT; module.TEMP=ROOT/'temp-current-exact6'; module.ZIP=module.TEMP/'PAISHU-Codex-Current.zip'; module.main()
