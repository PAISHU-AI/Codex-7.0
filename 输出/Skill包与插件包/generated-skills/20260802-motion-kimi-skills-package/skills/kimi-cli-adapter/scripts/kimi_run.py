#!/usr/bin/env python3
"""Run one bounded Kimi CLI prompt and capture evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA = "paishu-kimi-cli-manifest/v1"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def run_text(argv: list[str]) -> str | None:
    try:
        proc = subprocess.run(argv, text=True, capture_output=True, timeout=15)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt-file", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--label", default="kimi-run")
    parser.add_argument("--model")
    parser.add_argument("--output-format", choices=["text", "stream-json"], default="text")
    parser.add_argument("--cwd", default=None)
    parser.add_argument("--confirm-external-send", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.confirm_external_send:
        print(json.dumps({"ok": False, "error": "missing --confirm-external-send"}, indent=2), file=sys.stderr)
        return 2

    binary = shutil.which("kimi")
    if not binary:
        print(json.dumps({"ok": False, "error": "kimi executable not found"}, indent=2), file=sys.stderr)
        return 127

    prompt_file = Path(args.prompt_file).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    prompt_text = prompt_file.read_text(encoding="utf-8")
    prompt_copy = out_dir / f"{args.label}.prompt.md"
    prompt_copy.write_text(prompt_text, encoding="utf-8")
    response_file = out_dir / f"{args.label}.response.{('jsonl' if args.output_format == 'stream-json' else 'txt')}"

    command = [binary]
    if args.model:
        command.extend(["--model", args.model])
    command.extend(["--prompt", prompt_text, "--output-format", args.output_format])

    proc = subprocess.run(
        command,
        text=True,
        capture_output=True,
        cwd=args.cwd,
    )
    response_file.write_text(proc.stdout, encoding="utf-8")
    stderr_file = out_dir / f"{args.label}.stderr.txt"
    stderr_file.write_text(proc.stderr, encoding="utf-8")
    manifest: dict[str, Any] = {
        "schema": SCHEMA,
        "created_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "command": [
            "kimi",
            *(["--model", args.model] if args.model else []),
            "--prompt",
            "<prompt redacted; see prompt_sha256 and prompt_file>",
            "--output-format",
            args.output_format,
        ],
        "kimi_path": binary,
        "kimi_version": run_text([binary, "--version"]),
        "prompt_file": str(prompt_copy),
        "prompt_sha256": sha256_file(prompt_copy),
        "response_file": str(response_file),
        "stderr_file": str(stderr_file),
        "exit_code": proc.returncode,
        "data_leaves_device": True,
        "confirmation": "confirm-external-send",
        "mutation_authority": False,
        "provider_mutation": False,
        "notes": [
            "Kimi output is provider output and must be source-checked before final use.",
            "Wrapper does not call login, provider mutation, yolo, auto, web, upgrade, or update.",
        ],
    }
    manifest_file = out_dir / "kimi_cli_manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": proc.returncode == 0, "manifest": str(manifest_file), "response": str(response_file)}, indent=2))
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
