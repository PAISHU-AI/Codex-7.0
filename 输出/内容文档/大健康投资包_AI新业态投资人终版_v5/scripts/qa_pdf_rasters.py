#!/usr/bin/env python3
"""Validate every rendered PDF page and build a compact visual contact sheet."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageStat


ROOT = Path(__file__).resolve().parents[1]
PDF_QA = ROOT / "qa" / "pdf"
EXPECTED_PAGES = 16
EXPECTED_SIZE = (1920, 1080)


def main() -> None:
    paths = sorted(PDF_QA.glob("page-*.png"))
    expected_names = [f"page-{index:02d}.png" for index in range(1, EXPECTED_PAGES + 1)]
    if [path.name for path in paths] != expected_names:
        raise SystemExit("PDF raster set is incomplete or out of order")

    rows: list[dict[str, object]] = []
    thumbs: list[Image.Image] = []
    for page_index, path in enumerate(paths, start=1):
        with Image.open(path) as source:
            rgb = source.convert("RGB")
            if rgb.size != EXPECTED_SIZE:
                raise SystemExit(f"{path.name}: expected {EXPECTED_SIZE}, got {rgb.size}")
            gray = rgb.convert("L")
            stat = ImageStat.Stat(gray)
            extrema = gray.getextrema()
            entropy = round(gray.entropy(), 4)
            mean = round(stat.mean[0], 4)
            stddev = round(stat.stddev[0], 4)
            if extrema[1] - extrema[0] < 24 or entropy < 1.0 or stddev < 4.0:
                raise SystemExit(f"{path.name}: visually degenerate raster")
            rows.append(
                {
                    "page_id": f"{page_index:02d}",
                    "path": str(path),
                    "width": rgb.width,
                    "height": rgb.height,
                    "luma_min": extrema[0],
                    "luma_max": extrema[1],
                    "luma_mean": mean,
                    "luma_stddev": stddev,
                    "entropy": entropy,
                    "nondegenerate": True,
                }
            )
            thumb = rgb.copy()
            thumb.thumbnail((480, 270), Image.Resampling.LANCZOS)
            thumbs.append(thumb)

    margin = 24
    label_height = 28
    cell_width, cell_height = 480, 270 + label_height
    sheet = Image.new("RGB", (margin * 5 + cell_width * 4, margin * 5 + cell_height * 4), "#071114")
    draw = ImageDraw.Draw(sheet)
    for index, thumb in enumerate(thumbs):
        col, row = index % 4, index // 4
        x = margin + col * (cell_width + margin)
        y = margin + row * (cell_height + margin)
        sheet.paste(thumb, (x, y + label_height))
        draw.text((x, y + 4), f"PAGE {index + 1:02d}", fill="#68e0dd")
    contact_sheet = PDF_QA / "contact-sheet.png"
    sheet.save(contact_sheet, quality=92)

    result = {
        "ok": True,
        "page_count": len(rows),
        "expected_size": list(EXPECTED_SIZE),
        "all_pages_dimension_checked": True,
        "all_pages_nondegenerate": True,
        "contact_sheet": str(contact_sheet),
        "pages": rows,
    }
    output = ROOT / "qa" / "pdf-raster-qa.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "page_count": len(rows), "report": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
