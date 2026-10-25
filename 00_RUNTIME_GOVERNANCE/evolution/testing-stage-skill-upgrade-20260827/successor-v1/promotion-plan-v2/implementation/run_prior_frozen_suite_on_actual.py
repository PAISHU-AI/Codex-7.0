#!/usr/bin/env python3
"""Run the unchanged prior 32-test suite against disposable copies of actual Portable targets."""
import shutil, subprocess, sys, tempfile
from pathlib import Path

HERE=Path(__file__).resolve(); PROJECT=HERE.parents[6]
SOURCE=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827"
with tempfile.TemporaryDirectory(prefix="paishu-prior32-actual-") as raw:
 root=Path(raw)/"testing-stage-skill-upgrade-20260827"; root.mkdir()
 shutil.copytree(SOURCE/"tests",root/"tests")
 shutil.copytree(SOURCE/"evaluation",root/"evaluation")
 shutil.copytree(SOURCE/"receipts",root/"receipts")
 skills=root/"candidate/portable-runtime/.codex/skills"; skills.mkdir(parents=True)
 for name in ("09-testing","40-qa-pro"): shutil.copytree(PROJECT/"portable-runtime/.codex/skills"/name,skills/name)
 evidence=Path(raw)/"uals-clean-room-capability-system-20260827/evidence"; evidence.mkdir(parents=True)
 shutil.copy2(PROJECT/"00_RUNTIME_GOVERNANCE/evolution/uals-clean-room-capability-system-20260827/evidence/capability-matrix.json",evidence/"capability-matrix.json")
 completed=subprocess.run([sys.executable,"-B","-m","unittest","discover","-s",str(root/"tests"),"-q"],check=False)
 raise SystemExit(completed.returncode)
