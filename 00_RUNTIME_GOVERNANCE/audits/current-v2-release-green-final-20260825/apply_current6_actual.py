#!/usr/bin/env python3
import importlib.util
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=Path(__file__).resolve().parent;S=P/'00_RUNTIME_GOVERNANCE/audits/current-v2-final-green-rebuild-20260825/apply_current6_actual.py';q=importlib.util.spec_from_file_location('final_actual_apply',S);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);m.ROOT=R;m.m.ROOT=R;m.m.STAGE=R/'temp-current-exact6';m.main()
