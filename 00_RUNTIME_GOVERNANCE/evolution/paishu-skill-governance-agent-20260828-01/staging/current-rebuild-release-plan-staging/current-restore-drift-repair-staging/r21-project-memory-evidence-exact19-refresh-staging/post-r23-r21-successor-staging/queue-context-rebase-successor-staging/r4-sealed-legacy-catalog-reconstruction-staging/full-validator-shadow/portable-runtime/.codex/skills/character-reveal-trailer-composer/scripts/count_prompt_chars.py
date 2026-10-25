#!/usr/bin/env python3
"""Count a Seedance prompt deterministically after Unicode NFC normalization."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


FENCED_BLOCK = re.compile(
    r"(?ms)^[ \t]*```[^\r\n]*\r?\n(.*?)(?:\r?\n)?^[ \t]*```[ \t]*$"
)


def extract_prompt(text: str) -> tuple[str, str]:
    """Return the sole fenced block when present; otherwise return raw input."""
    matches = FENCED_BLOCK.findall(text)
    if len(matches) > 1:
        raise ValueError("expected at most one Markdown code block")
    if matches:
        return matches[0], "markdown_code_block"
    if "```" in text:
        raise ValueError("unbalanced or unsupported Markdown code fence")
    return text, "raw"


def classify(count: int) -> str:
    if count <= 3200:
        return "target"
    if count <= 3800:
        return "compress_warning"
    if count <= 4000:
        return "near_hard_limit"
    return "blocked"


def count_prompt(text: str) -> dict[str, object]:
    prompt, source_mode = extract_prompt(text)
    normalized = unicodedata.normalize("NFC", prompt)
    count = len(normalized)
    return {
        "ok": count <= 4000,
        "count": count,
        "status": classify(count),
        "normalization": "NFC",
        "unit": "unicode_code_points_python_len",
        "source_mode": source_mode,
        "target_max": 3200,
        "compress_warning_max": 3800,
        "compatibility_max": 4000,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Count one Seedance Prompt from stdin or a UTF-8 file."
    )
    parser.add_argument("path", nargs="?", help="UTF-8 text/Markdown file; omit for stdin")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        text = Path(args.path).read_text(encoding="utf-8") if args.path else sys.stdin.read()
        result = count_prompt(text)
    except (OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
