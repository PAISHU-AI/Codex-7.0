#!/usr/bin/env python3
"""Parse SRT cues and propose duration-bounded whiteboard scenes."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TIME = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})")


def to_ms(parts: tuple[str, str, str, str]) -> int:
    hours, minutes, seconds, millis = parts
    return ((int(hours) * 60 + int(minutes)) * 60 + int(seconds)) * 1000 + int(millis.ljust(3, "0"))


def parse_srt(text: str) -> list[dict]:
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    cues: list[dict] = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [line for line in block.split("\n") if line.strip()]
        timeline = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timeline is None:
            continue
        matches = TIME.findall(lines[timeline])
        if len(matches) < 2:
            continue
        start, end = to_ms(matches[0]), to_ms(matches[1])
        if end < start:
            raise ValueError(f"cue ends before it starts: {lines[timeline]}")
        cues.append({
            "index": len(cues) + 1,
            "startMs": start,
            "endMs": end,
            "durMs": end - start,
            "text": " ".join(lines[timeline + 1:]).strip(),
        })
    return cues


def group_scenes(cues: list[dict], target_ms: int, min_ms: int, max_ms: int) -> list[dict]:
    if not (0 < min_ms <= target_ms <= max_ms):
        raise ValueError("require 0 < min <= target <= max")
    scenes: list[dict] = []
    bucket: list[dict] = []

    def flush() -> None:
        if not bucket:
            return
        start, end = bucket[0]["startMs"], bucket[-1]["endMs"]
        scenes.append({
            "sceneIndex": len(scenes) + 1,
            "startMs": start,
            "endMs": end,
            "sceneDurationMs": end - start,
            "cueRange": [bucket[0]["index"], bucket[-1]["index"]],
            "text": " ".join(cue["text"] for cue in bucket).strip(),
        })
        bucket.clear()

    for cue in cues:
        if bucket and cue["endMs"] - bucket[0]["startMs"] > max_ms:
            flush()
        bucket.append(cue)
        if bucket[-1]["endMs"] - bucket[0]["startMs"] >= target_ms:
            flush()
    flush()
    return scenes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("srt")
    parser.add_argument("--target-sec", type=float, default=30)
    parser.add_argument("--min-sec", type=float, default=25)
    parser.add_argument("--max-sec", type=float, default=35)
    args = parser.parse_args(argv)
    try:
        cues = parse_srt(Path(args.srt).read_text(encoding="utf-8-sig"))
        if not cues:
            raise ValueError("no valid SRT cues")
        scenes = group_scenes(
            cues,
            int(args.target_sec * 1000),
            int(args.min_sec * 1000),
            int(args.max_sec * 1000),
        )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    json.dump({"cues": cues, "scenes": scenes}, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
