#!/usr/bin/env python3
"""Run Kimi wrapper context probes after model-alias resolution fix."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
WRAPPER = ROOT / "portable-runtime/.codex/skills/kimi-cli-adapter/scripts/kimi_run.py"
PROMPT = ROOT / "output/kimi-k3-provider-probe/tmp/probe_prompt.md"
OUT_ROOT = ROOT / "output/kimi-k3-provider-probe-after-fix"
CONTEXTS = ["sub-agent", "agentswarm", "cluster-agent", "background-agent"]


def main() -> int:
    results = []
    for context in CONTEXTS:
        out_dir = OUT_ROOT / f"adapter-default-{context}"
        cmd = [
            sys.executable,
            "-B",
            str(WRAPPER),
            "--formal-carrier",
            "pptx",
            "--agent-context",
            context,
            "--prompt-file",
            str(PROMPT),
            "--out-dir",
            str(out_dir),
            "--label",
            f"adapter-default-{context}",
            "--timeout-seconds",
            "60",
            "--max-attempts",
            "1",
            "--confirm-external-send",
        ]
        proc = subprocess.run(cmd, text=True, capture_output=True)
        manifest_path = out_dir / "kimi_cli_manifest.json"
        manifest = {}
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        results.append({
            "context": context,
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr_tail": proc.stderr[-800:],
            "manifest": str(manifest_path) if manifest_path.exists() else None,
            "stop_reason": manifest.get("stop_reason"),
            "failure_class": manifest.get("failure_class"),
            "attempt_count": manifest.get("attempt_count"),
            "selected_model": manifest.get("selected_model"),
            "cli_model": manifest.get("cli_model"),
            "selected_thinking": manifest.get("selected_thinking"),
            "thinking_delivery": manifest.get("thinking_delivery"),
        })
    ok = all(item["returncode"] == 0 and item["failure_class"] is None for item in results)
    summary = {"ok": ok, "results": results}
    summary_path = OUT_ROOT / "after_fix_context_probe_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
