from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class TextChunk:
    index: int
    content: str
    approximate_tokens: int


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _split_long_segment(segment: str, max_chars: int) -> list[str]:
    if len(segment) <= max_chars:
        return [segment]
    sentences = re.split(r"(?<=[。！？.!?；;])\s*", segment)
    pieces: list[str] = []
    current = ""
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        if current and len(current) + len(sentence) + 1 > max_chars:
            pieces.append(current)
            current = sentence
        elif len(sentence) > max_chars:
            if current:
                pieces.append(current)
                current = ""
            pieces.extend(
                sentence[start : start + max_chars]
                for start in range(0, len(sentence), max_chars)
            )
        else:
            current = f"{current} {sentence}".strip()
    if current:
        pieces.append(current)
    return pieces


def chunk_text(text: str, *, max_chars: int = 1400, overlap_chars: int = 180) -> list[TextChunk]:
    """Make self-contained, paragraph-aware chunks suitable for multilingual E5 retrieval."""
    if max_chars < 128 or overlap_chars < 0 or overlap_chars >= max_chars:
        raise ValueError("invalid chunk sizing")
    normalized = normalize_text(text)
    if not normalized:
        return []
    paragraphs = [item.strip() for item in normalized.split("\n\n") if item.strip()]
    units = [piece for paragraph in paragraphs for piece in _split_long_segment(paragraph, max_chars)]
    chunks: list[TextChunk] = []
    current = ""
    for unit in units:
        candidate = f"{current}\n\n{unit}".strip() if current else unit
        if current and len(candidate) > max_chars:
            chunks.append(
                TextChunk(
                    index=len(chunks),
                    content=current,
                    approximate_tokens=max(1, len(current) // 2),
                )
            )
            overlap = current[-overlap_chars:].strip() if overlap_chars else ""
            current = f"{overlap}\n\n{unit}".strip() if overlap else unit
        else:
            current = candidate
    if current:
        chunks.append(
            TextChunk(
                index=len(chunks),
                content=current,
                approximate_tokens=max(1, len(current) // 2),
            )
        )
    return chunks
