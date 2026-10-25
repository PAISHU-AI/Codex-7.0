#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import selectors
import subprocess
import sys
import time
from pathlib import Path


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mirror", type=Path, required=True)
    parser.add_argument("--stdout", type=Path, required=True)
    parser.add_argument("--stderr", type=Path, required=True)
    parser.add_argument("--result", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=int, default=180)
    args = parser.parse_args()
    mirror = args.mirror.resolve(strict=True)
    validator = mirror / "scripts/validate_paishu_ceo_agent.py"
    if not validator.is_file() or args.timeout_seconds != 180:
        raise SystemExit("invalid bounded validator input")
    for output in (args.stdout, args.stderr, args.result):
        if not output.is_absolute() or output.exists() or output.is_symlink():
            raise SystemExit("outputs must be new absolute paths")
    command = [sys.executable, "-B", str(validator), "--portable-only"]
    environment = os.environ.copy()
    environment["CODEX_HOME"] = str(mirror / ".isolated-codex-home")
    started = time.monotonic()
    process = subprocess.Popen(
        command,
        cwd=mirror,
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=False,
    )
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ, "stdout")
    selector.register(process.stderr, selectors.EVENT_READ, "stderr")
    streams = {
        "stdout": args.stdout.open("xb"),
        "stderr": args.stderr.open("xb"),
    }
    timed_out = False
    try:
        while selector.get_map():
            remaining = args.timeout_seconds - (time.monotonic() - started)
            if remaining <= 0:
                timed_out = True
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                break
            for key, _ in selector.select(timeout=min(1.0, remaining)):
                block = os.read(key.fileobj.fileno(), 65536)
                if not block:
                    selector.unregister(key.fileobj)
                    continue
                stream = streams[key.data]
                stream.write(block)
                stream.flush()
        if not timed_out:
            process.wait(timeout=5)
        for key in list(selector.get_map().values()):
            while True:
                block = os.read(key.fileobj.fileno(), 65536)
                if not block:
                    break
                streams[key.data].write(block)
            selector.unregister(key.fileobj)
    finally:
        for stream in streams.values():
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
    elapsed = round(time.monotonic() - started, 3)
    result = {
        "schema_version": "paishu-ceo-agent/bounded-validator-result-v1",
        "command": command,
        "cwd": str(mirror),
        "timeout_seconds": args.timeout_seconds,
        "timed_out": timed_out,
        "exit_code": process.returncode,
        "elapsed_seconds": elapsed,
        "stdout_path": str(args.stdout),
        "stdout_bytes": args.stdout.stat().st_size,
        "stdout_sha256": digest(args.stdout),
        "stderr_path": str(args.stderr),
        "stderr_bytes": args.stderr.stat().st_size,
        "stderr_sha256": digest(args.stderr),
        "terminal_green": not timed_out and process.returncode == 0,
        "mutation_authority": False,
    }
    args.result.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0 if result["terminal_green"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
