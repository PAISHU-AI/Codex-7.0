#!/usr/bin/env python3
"""Validate prompt files for basic JSON/XML-like structural correctness."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

TAG_RE = re.compile(r"<([A-Za-z_][\w.-]*)(?:\s+[^<>]*?)?>|</([A-Za-z_][\w.-]*)\s*>")
CODE_FENCE_RE = re.compile(r"^```(?:json|xml|markdown|text)?\s*\n|\n```\s*$", re.MULTILINE)


def strip_fence(text: str) -> str:
    value = text.strip()
    if value.startswith("```") and value.endswith("```"):
        lines = value.splitlines()
        return "\n".join(lines[1:-1]).strip()
    return value


def detect_format(text: str) -> str:
    value = strip_fence(text).lstrip()
    if value.startswith("{") or value.startswith("["):
        return "json"
    if value.startswith("<"):
        return "xml"
    return "text"


def validate_json(text: str) -> list[str]:
    errors: list[str] = []
    raw = strip_fence(text)
    try:
        json.loads(raw)
    except json.JSONDecodeError as exc:
        errors.append(f"JSON_INVALID line={exc.lineno} col={exc.colno}: {exc.msg}")
    return errors


def validate_xml_like(text: str) -> list[str]:
    errors: list[str] = []
    raw = strip_fence(text)
    try:
        ElementTree.fromstring(raw)
    except ElementTree.ParseError as exc:
        errors.append(f"XML_INVALID: {exc}")
        return errors

    stack: list[str] = []
    for match in TAG_RE.finditer(raw):
        opening, closing = match.groups()
        if opening:
            full = match.group(0)
            if not full.rstrip().endswith("/>"):
                stack.append(opening)
        elif closing:
            if not stack or stack[-1] != closing:
                errors.append(f"TAG_MISMATCH: expected </{stack[-1]}>" if stack else f"UNEXPECTED_CLOSE: </{closing}>")
                break
            stack.pop()
    if stack:
        errors.append("UNCLOSED_TAGS: " + ", ".join(stack))
    return errors


def validate_text(text: str) -> list[str]:
    errors: list[str] = []
    if not text.strip():
        errors.append("EMPTY_FILE")
    unresolved = re.findall(r"\{\{\s*(?:TODO|待补|待确认)\s*\}\}", text, flags=re.IGNORECASE)
    if unresolved:
        errors.append(f"UNRESOLVED_PLACEHOLDERS: {len(unresolved)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate prompt structure")
    parser.add_argument("file", type=Path)
    parser.add_argument("--format", choices=("auto", "json", "xml", "text"), default="auto")
    args = parser.parse_args()

    if not args.file.is_file():
        print(f"FILE_NOT_FOUND: {args.file}", file=sys.stderr)
        return 2

    text = args.file.read_text(encoding="utf-8")
    fmt = detect_format(text) if args.format == "auto" else args.format
    errors = validate_text(text)
    if fmt == "json":
        errors.extend(validate_json(text))
    elif fmt == "xml":
        errors.extend(validate_xml_like(text))

    if errors:
        for error in errors:
            print(error)
        return 1

    print(f"VALID format={fmt} bytes={len(text.encode('utf-8'))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
