from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /tmp/rebuilt-health-final-qa")


for group in ("food", "care", "format"):
    pages = sorted((ROOT / group).glob("page-*.png"))
    if len(pages) != 18:
        raise ValueError(f"{group}: expected 18 pages, got {len(pages)}")
    for part, subset in enumerate((pages[:9], pages[9:]), 1):
        opened = [Image.open(path).convert("RGB") for path in subset]
        thumb_w = 620
        thumb_h = round(opened[0].height * thumb_w / opened[0].width)
        label_h = 42
        sheet = Image.new("RGB", (thumb_w * 3, (thumb_h + label_h) * 3), "#151515")
        draw = ImageDraw.Draw(sheet)
        for index, (path, page) in enumerate(zip(subset, opened)):
            page.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            x = (index % 3) * thumb_w
            y = (index // 3) * (thumb_h + label_h)
            sheet.paste(page, (x, y))
            draw.text((x + 12, y + thumb_h + 8), f"{group} · {path.stem}", fill="white")
        sheet.save(ROOT / f"{group}-contact-{part}.jpg", quality=92, subsampling=0)
        for page in opened:
            page.close()
