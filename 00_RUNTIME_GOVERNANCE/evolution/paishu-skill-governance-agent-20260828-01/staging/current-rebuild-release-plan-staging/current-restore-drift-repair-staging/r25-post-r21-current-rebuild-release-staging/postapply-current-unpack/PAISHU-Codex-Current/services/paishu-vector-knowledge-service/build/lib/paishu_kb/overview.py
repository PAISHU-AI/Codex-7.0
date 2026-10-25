from __future__ import annotations

import re


_FRONTMATTER = re.compile(r"\A---\s*\n.*?\n---\s*(?:\n|\Z)", re.DOTALL)
_MARKDOWN_LINK = re.compile(r"\[([^\]]+)\]\([^\)]+\)")
_LEADING_MARKUP = re.compile(r"^\s*(?:#{1,6}\s+|[-*+]\s+|>\s*)")


def extract_overview(content: str, *, max_chars: int = 1200) -> str:
    """Build a bounded, readable overview from the persisted document body."""
    if max_chars < 2:
        raise ValueError("max_chars must be at least 2")

    body = _FRONTMATTER.sub("", content.strip())
    paragraphs: list[str] = []
    for block in re.split(r"\n\s*\n+", body):
        lines: list[str] = []
        for raw_line in block.splitlines():
            line = _LEADING_MARKUP.sub("", raw_line.strip())
            line = _MARKDOWN_LINK.sub(r"\1", line)
            line = line.replace(chr(96), "").strip()
            if line and line != "---" and not line.startswith(chr(96) * 3):
                lines.append(line)
        paragraph = re.sub(r"\s+", " ", " ".join(lines)).strip()
        if paragraph:
            paragraphs.append(paragraph)

    overview = "\n\n".join(paragraphs)
    if len(overview) <= max_chars:
        return overview
    return f"{overview[: max_chars - 1].rstrip()}…"
