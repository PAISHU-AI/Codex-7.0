#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
OUT = ROOT / "output/kimi-k3-provider-probe-configured-alias"
TMP = ROOT / "output/kimi-k3-provider-probe/tmp"
PROMPT = TMP / "probe_prompt.md"
KIMI = "/Users/hinchamtsang/.kimi-code/bin/kimi"
ADAPTER = "/Users/hinchamtsang/.codex/skills/kimi-cli-adapter/scripts/kimi_run.py"
KIMI_NATIVE = ROOT / "output/generated-skills/kimi-native-skills"
MODEL_ALIAS = "kimi-code/k3-256k"


def run_case(case_id: str, command: list[str], timeout: int = 120) -> dict:
    case_dir = OUT / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(command, text=True, capture_output=True, timeout=timeout)
    (case_dir / "stdout.txt").write_text(proc.stdout, encoding="utf-8")
    (case_dir / "stderr.txt").write_text(proc.stderr, encoding="utf-8")
    return {
        "case_id": case_id,
        "exit_code": proc.returncode,
        "stdout_chars": len(proc.stdout),
        "stderr_chars": len(proc.stderr),
        "stdout_preview": proc.stdout[:500],
        "stderr_preview": proc.stderr[:1000],
        "stdout_path": str(case_dir / "stdout.txt"),
        "stderr_path": str(case_dir / "stderr.txt"),
    }


def adapter_case(case_id: str, agent_context: str) -> dict:
    out_dir = OUT / case_id
    cmd = [
        "python3",
        "-B",
        ADAPTER,
        "--skills-dir",
        str(KIMI_NATIVE),
        "--formal-carrier",
        "pptx",
        "--agent-context",
        agent_context,
        "--model",
        MODEL_ALIAS,
        "--prompt-file",
        str(PROMPT),
        "--out-dir",
        str(out_dir),
        "--label",
        case_id,
        "--timeout-seconds",
        "120",
        "--max-attempts",
        "1",
        "--confirm-external-send",
    ]
    return run_case(case_id, cmd)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    prompt_text = PROMPT.read_text(encoding="utf-8")
    results = [
        run_case("direct-kimi-code-k3-256k", [KIMI, "--model", MODEL_ALIAS, "--prompt", prompt_text, "--output-format", "text"])
    ]
    for context in ["host", "sub-agent", "agentswarm", "cluster-agent", "background-agent"]:
        results.append(adapter_case(f"adapter-{context}", context))
    summary = {
        "schema": "paishu-kimi-configured-alias-probe/v1",
        "created_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "configured_model_alias": MODEL_ALIAS,
        "results": results,
    }
    (OUT / "probe_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
