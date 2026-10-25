#!/usr/bin/env python3
"""Run lightweight syntax and safety-contract checks for automation scripts."""

from __future__ import annotations

import argparse
import json
import py_compile
import re
import shutil
import subprocess
from pathlib import Path


MUTATION_PATTERN = re.compile(
    r"\b(rm|rmdir|mv|cp|chmod|chown|systemctl|launchctl|service|docker|kubectl)\b|"
    r"shutil\.(rmtree|move)|os\.(remove|unlink|replace)|fs\.(rm|unlink|rename)",
    re.I,
)


def syntax_check(path: Path) -> list[str]:
    suffix = path.suffix.lower()
    if suffix in {".sh", ".bash", ".zsh"}:
        shell = "zsh" if suffix == ".zsh" else "bash"
        if not shutil.which(shell):
            return [f"missing-runtime:{shell}"]
        result = subprocess.run([shell, "-n", str(path)], check=False, capture_output=True, text=True)
        return [f"syntax-error:{result.stderr.strip()}" ] if result.returncode else []
    if suffix == ".py":
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as error:
            return [f"syntax-error:{error.msg}"]
        return []
    if suffix in {".js", ".mjs", ".cjs"}:
        if not shutil.which("node"):
            return ["missing-runtime:node"]
        result = subprocess.run(["node", "--check", str(path)], check=False, capture_output=True, text=True)
        return [f"syntax-error:{result.stderr.strip()}" ] if result.returncode else []
    return [f"unsupported-script-type:{suffix or 'none'}"]


def validate(path: Path) -> dict[str, object]:
    errors: list[str] = []
    if not path.is_file():
        errors.append("missing-script")
        return {"ok": False, "script": str(path), "errors": errors}

    errors.extend(syntax_check(path))
    content = path.read_text(encoding="utf-8", errors="ignore")
    if MUTATION_PATTERN.search(content):
        if "--dry-run" not in content:
            errors.append("missing-dry-run")
        if "--apply" not in content:
            errors.append("missing-apply")
    return {"ok": not errors, "script": str(path), "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    args = parser.parse_args()
    result = validate(args.script)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
