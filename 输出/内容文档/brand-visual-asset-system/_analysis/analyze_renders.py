from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]

DOCS = [
    {
        "id": "huili1927",
        "name": "回力1927运动休闲品牌介绍",
        "pdf": Path("/Users/hinchamtsang/Desktop/回力1927运动休闲品牌介绍.pdf"),
        "renders": ROOT / "_analysis" / "renders" / "huili1927",
    },
    {
        "id": "bananain",
        "name": "蕉内品牌介绍手册方案",
        "pdf": Path("/Users/hinchamtsang/Desktop/蕉内品牌介绍手册方案 .pdf"),
        "renders": ROOT / "_analysis" / "renders" / "bananain",
    },
    {
        "id": "wonderlab",
        "name": "WonderLab品牌介绍方案",
        "pdf": Path("/Users/hinchamtsang/Desktop/WonderLab品牌介绍方案.pdf"),
        "renders": ROOT / "_analysis" / "renders" / "wonderlab",
    },
]


def page_number(path: Path) -> int:
    match = re.search(r"-(\d+)\.png$", path.name)
    return int(match.group(1)) if match else 0


def hex_color(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def dominant_colors(image: Image.Image, count: int = 8) -> list[str]:
    sample = image.convert("RGB")
    sample.thumbnail((260, 260))
    quantized = sample.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette()
    colors = quantized.getcolors(maxcolors=100000) or []
    ranked = []
    for amount, index in sorted(colors, reverse=True):
        rgb = tuple(palette[index * 3 : index * 3 + 3])
        ranked.append((amount, rgb))
    return [hex_color(rgb) for _, rgb in ranked[:count]]


def image_metrics(path: Path) -> dict:
    image = Image.open(path).convert("RGB")
    stat = ImageStat.Stat(image)
    mean = stat.mean
    brightness = sum(mean) / 3

    small = image.resize((160, 90))
    pixels = list(small.getdata())
    total = len(pixels)
    white = sum(1 for p in pixels if min(p) > 235) / total
    black = sum(1 for p in pixels if max(p) < 35) / total
    saturated = sum(1 for r, g, b in pixels if max(r, g, b) - min(r, g, b) > 55) / total

    if black > 0.42:
        archetype = "dark-led-kv"
    elif white > 0.52 and saturated < 0.16:
        archetype = "minimal-text-system"
    elif saturated > 0.32 and white < 0.38:
        archetype = "photo-led-editorial"
    elif white > 0.35 and saturated > 0.18:
        archetype = "split-photo-text"
    else:
        archetype = "balanced-brand-page"

    return {
        "file": str(path.relative_to(ROOT)),
        "size": image.size,
        "brightness": round(brightness, 2),
        "white_ratio": round(white, 3),
        "black_ratio": round(black, 3),
        "saturation_ratio": round(saturated, 3),
        "dominant_colors": dominant_colors(image),
        "archetype": archetype,
    }


def make_contact_sheet(doc: dict, images: list[Path]) -> str:
    thumb_w, thumb_h = 240, 135
    label_h = 28
    gap = 10
    cols = 5
    rows = math.ceil(len(images) / cols)
    sheet = Image.new("RGB", (cols * thumb_w + (cols + 1) * gap, rows * (thumb_h + label_h) + (rows + 1) * gap), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for i, path in enumerate(images):
        row, col = divmod(i, cols)
        x = gap + col * (thumb_w + gap)
        y = gap + row * (thumb_h + label_h + gap)
        img = Image.open(path).convert("RGB")
        img.thumbnail((thumb_w, thumb_h))
        canvas = Image.new("RGB", (thumb_w, thumb_h), "#f3f3f3")
        ox = (thumb_w - img.width) // 2
        oy = (thumb_h - img.height) // 2
        canvas.paste(img, (ox, oy))
        sheet.paste(canvas, (x, y))
        draw.text((x + 4, y + thumb_h + 6), f"{doc['id']} p{page_number(path):02d}", fill="#222", font=font)

    output = ROOT / "_analysis" / f"contact-sheet-{doc['id']}.jpg"
    sheet.save(output, "JPEG", quality=88)
    return str(output.relative_to(ROOT))


def extract_text(pdf_path: Path, max_chars: int = 12000) -> str:
    reader = PdfReader(str(pdf_path))
    chunks = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:  # noqa: BLE001
            text = f"[page {i} text extraction failed: {exc}]"
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            chunks.append(f"### Page {i}\n{text}")
        if sum(len(c) for c in chunks) > max_chars:
            break
    return "\n\n".join(chunks)[:max_chars]


def main() -> None:
    analysis = {
        "source_policy": "Use these PDFs as private visual references. Reuse extracted design principles and generated new imagery; do not redistribute or copy original brand images.",
        "documents": [],
    }
    text_sections = []

    for doc in DOCS:
        images = sorted(doc["renders"].glob("page-*.png"), key=page_number)
        page_metrics = [image_metrics(path) for path in images]
        archetypes = Counter(item["archetype"] for item in page_metrics)
        palette = Counter(color for item in page_metrics for color in item["dominant_colors"][:3])
        contact_sheet = make_contact_sheet(doc, images)
        text = extract_text(doc["pdf"])

        analysis["documents"].append(
            {
                "id": doc["id"],
                "name": doc["name"],
                "pdf": str(doc["pdf"]),
                "page_count": len(images),
                "contact_sheet": contact_sheet,
                "archetype_counts": dict(archetypes.most_common()),
                "top_palette": [color for color, _ in palette.most_common(12)],
                "sample_pages": page_metrics[:5],
                "all_pages": page_metrics,
            }
        )
        text_sections.append(f"# {doc['name']}\n\n{text}\n")

    (ROOT / "_analysis" / "analysis.json").write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "_analysis" / "text-extracts.md").write_text("\n\n---\n\n".join(text_sections), encoding="utf-8")


if __name__ == "__main__":
    main()
