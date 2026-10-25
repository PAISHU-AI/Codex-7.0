#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


SIGNALS = {
    "ceremonial-opening": re.compile(r"^(当然可以|很高兴(为你|地)|在当今.{0,12}(时代|社会)|随着.{0,18}(发展|进步))"),
    "empty-importance": re.compile(r"(至关重要|意义重大|不容忽视|值得注意的是)"),
    "abstract-verb": re.compile(r"(赋能|助力|打造|全方位提升|全面促进)"),
    "universal-closing": re.compile(r"(总而言之|综上所述|希望以上内容对你有所帮助)"),
    "transition-stack": re.compile(r"首先[\s\S]{0,500}其次[\s\S]{0,500}(最后|再次)"),
}


def lint_text(text: str) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    stripped = text.strip()
    for signal, pattern in SIGNALS.items():
        matches = list(pattern.finditer(stripped))
        if matches:
            findings.append({
                "signal": signal,
                "count": len(matches),
                "examples": [match.group(0) for match in matches[:3]],
            })
    long_sentences = [
        sentence.strip()
        for sentence in re.split(r"[。！？!?]", stripped)
        if len(sentence.strip()) > 80
    ]
    if long_sentences:
        findings.append({
            "signal": "long-sentence",
            "count": len(long_sentences),
            "examples": long_sentences[:3],
        })
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Report AI-tone revision signals without classifying authorship.")
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    text = args.input.read_text(encoding="utf-8")
    findings = lint_text(text)
    print(json.dumps({"ok": not findings, "authorship_classified": False, "findings": findings}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

