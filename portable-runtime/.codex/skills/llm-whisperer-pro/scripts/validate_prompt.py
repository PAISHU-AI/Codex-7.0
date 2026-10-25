#!/usr/bin/env python3
"""Offline, standard-library structural checks; never claims semantic correctness.

JSON is strict by default (no Markdown wrapper, duplicate keys or NaN/Infinity).
XML-like means a well-formed XML fragment, not arbitrary pseudo-XML prose.
System-prompt validates the mandatory paired semantic-tag contract.
Exit codes: 0 = checked rules pass, 1 = invalid content, 2 = I/O or usage error.
"""
from __future__ import annotations

import argparse
from decimal import Decimal
import json
from pathlib import Path
import re
import sys
from typing import Any
from xml.etree import ElementTree

VERSION = "Pro-Max"
FENCE_START = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\r\n]*)$")
VARIABLE_RE = re.compile(r"\{\{\s*([\w.\-]+)\s*\}\}", re.UNICODE)
RESERVED = {"todo", "tbd", "待补", "待确认"}
FORBIDDEN_XML_DECL = re.compile(r"<!\s*(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)
MARKDOWN_HEADING = re.compile(r"(?m)^ {0,3}#{1,6}\s+")
DEFAULT_SYSTEM_ROOT = "系统提示词"


def strip_fence(text: str) -> str:
    """Remove one complete enclosing Markdown fence, never a partial fence."""
    value = text.strip()
    lines = value.splitlines()
    if len(lines) < 2:
        return value
    match = FENCE_START.fullmatch(lines[0])
    if not match:
        return value
    opening = match.group(1)
    closing = re.compile(r"^ {0,3}" + re.escape(opening[0]) + "{" + str(len(opening)) + r",}\s*$")
    # The enclosing fence must close at the final line, not before it.
    for index, line in enumerate(lines[1:], 1):
        if closing.fullmatch(line):
            return "\n".join(lines[1:-1]).strip() if index == len(lines) - 1 else value
    return value


def detect_format(text: str, suffix: str = "") -> str:
    """Prefer declared file extension; ambiguous text can use --format explicitly."""
    if suffix.lower() in {".md", ".markdown"}:
        return "markdown"
    if suffix.lower() == ".json":
        return "json"
    if suffix.lower() == ".xml":
        return "xml"
    raw = strip_fence(text).lstrip()
    if raw.startswith(("{", "[")):
        return "json"
    if raw.startswith("<"):
        return "xml"
    if re.search(r"(?m)^ {0,3}(?:#{1,6}\s|`{3,}|~{3,})", text):
        return "markdown"
    return "text"


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate object key: " + repr(key))
        obj[key] = value
    return obj


def _reject_constant(value: str) -> Any:
    raise ValueError("non-JSON constant: " + value)


def load_strict_json(text: str) -> Any:
    # Decimal avoids silently converting valid large JSON numbers into infinity.
    return json.loads(text, object_pairs_hook=_unique_object,
                      parse_constant=_reject_constant, parse_float=Decimal)


def validate_json(text: str, allow_fenced: bool = False) -> list[str]:
    raw = strip_fence(text) if allow_fenced else text.strip()
    try:
        load_strict_json(raw)
    except json.JSONDecodeError as exc:
        return [f"JSON_INVALID line={exc.lineno} col={exc.colno}: {exc.msg}"]
    except (ValueError, RecursionError) as exc:
        return [f"JSON_INVALID: {exc}"]
    return []


def validate_xml_like(text: str, fragment: bool = False,
                      allow_fenced: bool = False) -> list[str]:
    raw = strip_fence(text) if allow_fenced else text.strip()
    if FORBIDDEN_XML_DECL.search(raw):
        return ["XML_UNSAFE_DECLARATION: DTD and entity declarations are not allowed"]
    if fragment:
        if raw.startswith("<?xml"):
            return ["XML_FRAGMENT_DECLARATION: use --format xml for an XML document"]
        raw = "<prompt_validation_root>" + raw + "</prompt_validation_root>"
    try:
        # One parser is authoritative; regex re-parsing would misread comments/CDATA.
        ElementTree.fromstring(raw)
    except (ElementTree.ParseError, ValueError, RecursionError) as exc:
        return [f"XML_INVALID: {exc}"]
    return []


def validate_system_prompt(text: str, *, root_tag: str = DEFAULT_SYSTEM_ROOT,
                           allow_fenced: bool = False) -> list[str]:
    """Validate the Pro-Max System Prompt paired semantic-tag contract."""
    raw = strip_fence(text) if allow_fenced else text.strip()
    errors: list[str] = []
    if MARKDOWN_HEADING.search(raw):
        errors.append("SYSTEM_PROMPT_MARKDOWN_HEADING: use paired semantic tags, not Markdown headings")
    if FORBIDDEN_XML_DECL.search(raw):
        errors.append("SYSTEM_PROMPT_UNSAFE_DECLARATION: DTD and entity declarations are not allowed")
        return errors
    if raw.startswith("<?xml"):
        errors.append("SYSTEM_PROMPT_XML_DECLARATION: omit the XML declaration")
        return errors
    try:
        root = ElementTree.fromstring(raw)
    except (ElementTree.ParseError, ValueError, RecursionError) as exc:
        errors.append(f"SYSTEM_PROMPT_XML_INVALID: {exc}")
        return errors
    if root.tag != root_tag:
        errors.append(f"SYSTEM_PROMPT_ROOT: expected <{root_tag}> but found <{root.tag}>")
    if root.attrib:
        errors.append("SYSTEM_PROMPT_ROOT_ATTRIBUTES_NOT_ALLOWED")
    if (root.text or "").strip():
        errors.append("SYSTEM_PROMPT_ROOT_TEXT: place all top-level content inside semantic section tags")
    children = list(root)
    if not children:
        errors.append("SYSTEM_PROMPT_NO_SECTIONS: at least one semantic section tag is required")
        return errors
    seen: set[str] = set()
    for child in children:
        tag = child.tag if isinstance(child.tag, str) else "<non-element>"
        if tag in seen:
            errors.append(f"SYSTEM_PROMPT_DUPLICATE_SECTION: <{tag}>")
        seen.add(tag)
        if child.attrib:
            errors.append(f"SYSTEM_PROMPT_SECTION_ATTRIBUTES_NOT_ALLOWED: <{tag}>")
        if not "".join(child.itertext()).strip():
            errors.append(f"SYSTEM_PROMPT_EMPTY_SECTION: <{tag}>")
        if (child.tail or "").strip():
            errors.append("SYSTEM_PROMPT_ROOT_TEXT: place all top-level content inside semantic section tags")
    return errors


def validate_markdown(text: str) -> list[str]:
    """Check fenced-code closure only; this is not a full Markdown parser."""
    opening: str | None = None
    opened_line = 0
    for number, line in enumerate(text.splitlines(), 1):
        if opening is not None:
            close_re = r"^ {0,3}" + re.escape(opening[0]) + "{" + str(len(opening)) + r",}\s*$"
            if re.fullmatch(close_re, line):
                opening = None
            continue
        match = FENCE_START.fullmatch(line)
        if match:
            marker, info = match.groups()
            # Backticks in the info string make this an inline run, not a fence.
            if marker[0] == "`" and "`" in info:
                continue
            opening, opened_line = marker, number
    return [f"MARKDOWN_UNCLOSED_FENCE line={opened_line}"] if opening else []


def validate_text(text: str) -> list[str]:
    errors: list[str] = []
    if not text.strip():
        errors.append("EMPTY_FILE")
    unresolved = [x for x in VARIABLE_RE.findall(text) if x.casefold() in RESERVED]
    if unresolved:
        errors.append("UNRESOLVED_PLACEHOLDERS: " + ", ".join(sorted(set(unresolved))))
    return errors


def validate_content(text: str, fmt: str, *, profile: str = "template",
                     allow_fenced: bool = False, allow_variables: list[str] | None = None,
                     min_chars: int | None = None, max_chars: int | None = None,
                     system_root_tag: str = DEFAULT_SYSTEM_ROOT) -> dict[str, Any]:
    errors = validate_text(text)
    warnings: list[str] = []
    variables = sorted(set(VARIABLE_RE.findall(text)))
    if profile == "ready" and variables:
        errors.append("UNFILLED_VARIABLES: " + ", ".join(variables))
    elif variables:
        if allow_variables:
            unknown = sorted(set(variables) - set(allow_variables))
            if unknown:
                errors.append("UNDECLARED_VARIABLES: " + ", ".join(unknown))
        warnings.append("VARIABLES_NOT_BOUND: template variables must be supplied before execution")
    if min_chars is not None and len(text) < min_chars:
        errors.append(f"CHARACTERS_BELOW_MIN: {len(text)} < {min_chars}")
    if max_chars is not None and len(text) > max_chars:
        errors.append(f"CHARACTERS_ABOVE_MAX: {len(text)} > {max_chars}")
    if fmt == "json":
        errors.extend(validate_json(text, allow_fenced=allow_fenced))
        warnings.append("SCHEMA_NOT_CHECKED: JSON parsing does not validate application schema")
    elif fmt in {"xml", "xml-like"}:
        errors.extend(validate_xml_like(text, fragment=fmt == "xml-like", allow_fenced=allow_fenced))
    elif fmt == "system-prompt":
        errors.extend(validate_system_prompt(text, root_tag=system_root_tag, allow_fenced=allow_fenced))
        warnings.append("SYSTEM_PROMPT_STRUCTURE_ONLY: semantic quality and model compliance are not checked")
    elif fmt == "markdown":
        errors.extend(validate_markdown(text))
        warnings.append("MARKDOWN_PARTIAL_CHECK: only fenced-code closure is checked")
    elif fmt != "text": 
        raise ValueError("unsupported format: " + fmt)
    return {
        "validator_version": VERSION,
        "valid": not errors,
        "verification_level": "STATIC_ONLY",
        "semantic_verified": False,
        "model_tested": False,
        "format": fmt,
        "profile": profile,
        "characters": len(text),
        "utf8_bytes_without_bom": len(text.encode("utf-8")),
        "token_count": None,
        "variables": variables,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--format", choices=("auto", "json", "xml", "xml-like", "system-prompt", "markdown", "text"), default="auto")
    parser.add_argument("--profile", choices=("template", "ready"), default="template")
    parser.add_argument("--allow-fenced", action="store_true", help="accept one enclosing code fence around JSON/XML/system prompt")
    parser.add_argument("--system-root-tag", default=DEFAULT_SYSTEM_ROOT, help="expected root tag for --format system-prompt")
    parser.add_argument("--allow-variable", action="append", default=[], help="declared template variable name; repeatable")
    parser.add_argument("--min-chars", type=int)
    parser.add_argument("--max-chars", type=int)
    parser.add_argument("--max-bytes", type=int, default=5_000_000)
    parser.add_argument("--report", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if any(x is not None and x < 0 for x in (args.min_chars, args.max_chars)):
        parser.error("character limits must be nonnegative")
    if args.min_chars is not None and args.max_chars is not None and args.min_chars > args.max_chars:
        parser.error("--min-chars cannot exceed --max-chars")
    if args.max_bytes < 1:
        parser.error("--max-bytes must be positive")
    if not args.system_root_tag or args.system_root_tag.strip() != args.system_root_tag:
        parser.error("--system-root-tag must be a nonempty tag name without surrounding whitespace")
    try:
        ElementTree.fromstring(f"<{args.system_root_tag}/>")
    except (ElementTree.ParseError, ValueError) as exc:
        parser.error(f"invalid --system-root-tag: {exc}")
    try:
        if not args.file.is_file():
            raise OSError("FILE_NOT_FOUND_OR_NOT_REGULAR: " + str(args.file))
        with args.file.open("rb") as source:
            raw = source.read(args.max_bytes + 1)
        if len(raw) > args.max_bytes:
            raise ValueError("FILE_TOO_LARGE: exceeds --max-bytes")
        text = raw.decode("utf-8-sig")
        fmt = detect_format(text, args.file.suffix) if args.format == "auto" else args.format
        result = validate_content(text, fmt, profile=args.profile,
                                  allow_fenced=args.allow_fenced, allow_variables=args.allow_variable,
                                  min_chars=args.min_chars, max_chars=args.max_chars,
                                  system_root_tag=args.system_root_tag)
        result["file_bytes"] = len(raw)
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        error = {"valid": False, "verification_level": "STATIC_ONLY", "errors": [str(exc)], "exit_code": 2}
        if args.report == "json":
            print(json.dumps(error, ensure_ascii=False))
        else:
            print("ERROR: " + str(exc), file=sys.stderr)
        return 2
    if args.report == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        verdict = "VALID" if result["valid"] else "INVALID"
        print(f"{verdict} format={fmt} characters={len(text)} file_bytes={len(raw)} verification=STATIC_ONLY")
        for error in result["errors"]:
            print(error)
        for warning in result["warnings"]:
            print("WARNING: " + warning)
        print("Not checked: factual truth, instruction compliance, JSON Schema, model performance or tokenizer-specific tokens.")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
