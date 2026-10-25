#!/usr/bin/env python3
import importlib.util,os
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=Path(os.environ.get('PAISHU_BUILD_ROOT',Path(__file__).resolve().parent));S=P/'00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/finalize_simplified_closure.py';q=importlib.util.spec_from_file_location('final_validator',S);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);m.ROOT=R;m.TEMP=R/'temp-current-exact6';m.ZIP=m.TEMP/'PAISHU-Codex-Current.zip';m.main()
