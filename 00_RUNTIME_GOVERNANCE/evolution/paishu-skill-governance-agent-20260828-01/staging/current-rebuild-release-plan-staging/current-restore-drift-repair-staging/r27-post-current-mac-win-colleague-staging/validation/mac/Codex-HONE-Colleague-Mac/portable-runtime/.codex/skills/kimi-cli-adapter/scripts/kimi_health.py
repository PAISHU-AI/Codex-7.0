#!/usr/bin/env python3
"""Report local Kimi CLI health without sending a prompt."""

from __future__ import annotations

import json
import shutil
import subprocess
from datetime import datetime, timezone
from typing import Any


def run(argv: list[str]) -> dict[str, Any]:
    try:
        proc = subprocess.run(argv, text=True, capture_output=True, timeout=15)
    except FileNotFoundError:
        return {"ok": False, "exit_code": 127, "stdout": "", "stderr": "command not found"}
    except subprocess.TimeoutExpired:
        return {"ok": False, "exit_code": 124, "stdout": "", "stderr": "timeout"}
    return {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "stdout": proc.stdout[:4000],
        "stderr": proc.stderr[:4000],
    }


def main() -> int:
    binary = shutil.which("kimi")
    result: dict[str, Any] = {
        "schema": "paihang-kimi-cli-health/v1",
        "checked_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "kimi_path": binary,
        "status": "missing",
        "checks": {},
        "capabilities": {
            "prompt_mode": False,
            "export": False,
            "doctor": False,
            "provider_management_present": False,
        },
        "mutation_authority": False,
        "data_leaves_device": False,
    }
    if not binary:
        print(json.dumps(result, indent=2))
        return 1

    version = run([binary, "--version"])
    help_root = run([binary, "--help"])
    export_help = run([binary, "export", "--help"])
    doctor_help = run([binary, "doctor", "--help"])
    result["checks"] = {
        "version": version,
        "help": help_root,
        "export_help": export_help,
        "doctor_help": doctor_help,
    }
    help_text = help_root.get("stdout", "")
    result["capabilities"] = {
        "prompt_mode": "-p, --prompt" in help_text,
        "export": export_help["ok"],
        "doctor": doctor_help["ok"],
        "provider_management_present": "provider" in help_text,
    }
    result["kimi_version"] = version.get("stdout", "").strip() if version["ok"] else None
    result["status"] = "available-unknown-auth" if version["ok"] and help_root["ok"] else "available-error"
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "available-unknown-auth" else 1


if __name__ == "__main__":
    raise SystemExit(main())
