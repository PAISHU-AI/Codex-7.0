#!/usr/bin/env python3
"""Export a Kimi session with explicit confirmation and no global log."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--session-id")
    parser.add_argument("--label", default="kimi-session-export")
    parser.add_argument("--confirm-export", action="store_true")
    args = parser.parse_args()

    if not args.confirm_export:
        print(json.dumps({"ok": False, "error": "missing --confirm-export"}, indent=2), file=sys.stderr)
        return 2

    binary = shutil.which("kimi")
    if not binary:
        print(json.dumps({"ok": False, "error": "kimi executable not found"}, indent=2), file=sys.stderr)
        return 127

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{args.label}.zip"
    command = [binary, "export"]
    if args.session_id:
        command.append(args.session_id)
    command.extend(["--output", str(zip_path), "--yes", "--no-include-global-log"])
    proc = subprocess.run(command, text=True, capture_output=True)
    manifest = {
        "schema": "paihang-kimi-cli-export/v1",
        "created_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "command": ["kimi", "export", *(["<session-id>"] if args.session_id else []), "--output", str(zip_path), "--yes", "--no-include-global-log"],
        "session_id_provided": bool(args.session_id),
        "zip_path": str(zip_path),
        "exit_code": proc.returncode,
        "stdout": proc.stdout[-4000:],
        "stderr": proc.stderr[-4000:],
        "mutation_authority": False,
        "provider_mutation": False,
        "contains_session_content": True,
    }
    manifest_file = out_dir / f"{args.label}.manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": proc.returncode == 0, "manifest": str(manifest_file), "zip": str(zip_path)}, indent=2))
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
