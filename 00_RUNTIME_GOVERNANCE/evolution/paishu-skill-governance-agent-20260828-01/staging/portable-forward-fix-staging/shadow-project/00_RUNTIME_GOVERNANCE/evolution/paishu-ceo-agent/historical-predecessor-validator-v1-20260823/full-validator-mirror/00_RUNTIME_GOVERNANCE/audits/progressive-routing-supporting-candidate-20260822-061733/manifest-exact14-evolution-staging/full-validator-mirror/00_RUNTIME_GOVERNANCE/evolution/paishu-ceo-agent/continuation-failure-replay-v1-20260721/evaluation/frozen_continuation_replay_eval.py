#!/usr/bin/env python3
"""Run the immutable continuation-replay suite against one staged engine."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def digest(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--expect", choices=("pass", "regression-failure"), required=True)
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw) / "paishu-ceo-agent"
        (root / "scripts").mkdir(parents=True)
        (root / "tests").mkdir()
        (root / "contracts").mkdir()
        for source, target in (
            (args.engine, root / "scripts/task_queue.py"),
            (args.test, root / "tests/test_task_queue.py"),
            (args.catalog, root / "contracts/executable-task-catalog.json"),
            (args.registry, root / "contracts/internal-capability-registry.json"),
        ):
            shutil.copyfile(source, target)
        completed = subprocess.run(
            [sys.executable, "-B", str(root / "tests/test_task_queue.py")],
            cwd=root.parent,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
    output = completed.stdout
    match = re.search(rb"Ran (\d+) tests", output)
    total = int(match.group(1)) if match else 0
    regression = b"continued queue source ledger prefix drifted" in output
    passed = completed.returncode == 0
    expected = passed if args.expect == "pass" else (not passed and regression)
    if passed:
        failure_class = None
    elif b"ImportError" in output or b"ModuleNotFoundError" in output:
        failure_class = "TEST_IMPORT_ERROR"
    elif b"FileNotFoundError" in output:
        failure_class = "TEST_FIXTURE_MISSING"
    elif b"SyntaxError" in output:
        failure_class = "TEST_SYNTAX_ERROR"
    elif b"Traceback" in output:
        failure_class = "TEST_EXECUTION_ERROR"
    else:
        failure_class = "TEST_ASSERTION_FAILURE"
    print(
        "{" + ",".join((
            f'"ok":{str(expected).lower()}',
            f'"expect":"{args.expect}"',
            f'"tests_total":{total}',
            f'"returncode":{completed.returncode}',
            f'"regression_signature_observed":{str(regression).lower()}',
            f'"failure_class":{json.dumps(failure_class)}',
            f'"output_sha256":"{digest(output)}"',
            f'"output_bytes":{len(output)}',
        )) + "}"
    )
    return 0 if expected else 1


if __name__ == "__main__":
    raise SystemExit(main())
