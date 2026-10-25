#!/usr/bin/env python3
"""Create presentation-sized copies of source images without changing originals."""

from __future__ import annotations

from pathlib import Path
from PIL import Image


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-restructure-work/final-visual-v2")
RAW_SOURCE = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-restructure-work/assets")
OUT_SOURCE = ROOT / "optimized-assets" / "source"
MAX_LONG_EDGE = 1500


def resized_size(width: int, height: int) -> tuple[int, int]:
    longest = max(width, height)
    if longest <= MAX_LONG_EDGE:
        return width, height
    ratio = MAX_LONG_EDGE / longest
    return max(1, round(width * ratio)), max(1, round(height * ratio))


def optimize_one(src: Path, dest: Path) -> dict[str, object]:
    with Image.open(src) as image:
        original = image.copy()
    width, height = original.size
    new_size = resized_size(width, height)
    if new_size != original.size:
        original = original.resize(new_size, Image.Resampling.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    suffix = dest.suffix.lower()
    if suffix in {".jpg", ".jpeg"}:
        if original.mode not in {"RGB", "L"}:
            original = original.convert("RGB")
        original.save(dest, quality=86, optimize=True, progressive=True)
    else:
        if original.mode == "RGBA":
            background = Image.new("RGBA", original.size, (255, 255, 255, 255))
            original = Image.alpha_composite(background, original).convert("RGB")
        elif original.mode not in {"RGB", "L"}:
            original = original.convert("RGB")
        original.save(dest, optimize=True, compress_level=8)
    return {
        "name": src.name,
        "source_bytes": src.stat().st_size,
        "output_bytes": dest.stat().st_size,
        "source_size": [width, height],
        "output_size": list(new_size),
    }


def main() -> None:
    records = []
    for src in sorted(RAW_SOURCE.iterdir()):
        if src.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            continue
        records.append(optimize_one(src, OUT_SOURCE / src.name))
    total_in = sum(int(item["source_bytes"]) for item in records)
    total_out = sum(int(item["output_bytes"]) for item in records)
    print({"count": len(records), "source_bytes": total_in, "output_bytes": total_out})


if __name__ == "__main__":
    main()

