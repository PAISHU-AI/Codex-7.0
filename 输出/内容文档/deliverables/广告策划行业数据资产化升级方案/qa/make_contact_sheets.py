from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
PAGES = sorted((ROOT / "pdf-pages").glob("page-*.png"))

if len(PAGES) != 16:
    raise SystemExit(f"expected 16 pages, found {len(PAGES)}")

font = ImageFont.load_default()
for sheet_index in range(4):
    paths = PAGES[sheet_index * 4 : (sheet_index + 1) * 4]
    thumbs = []
    for path in paths:
        image = Image.open(path).convert("RGB")
        image.thumbnail((620, 878), Image.Resampling.LANCZOS)
        thumbs.append((path, image.copy()))

    sheet = Image.new("RGB", (1320, 1900), "#d7d7d7")
    draw = ImageDraw.Draw(sheet)
    for index, (path, thumb) in enumerate(thumbs):
        col = index % 2
        row = index // 2
        x = 30 + col * 650
        y = 45 + row * 935
        sheet.paste(thumb, (x, y + 24))
        draw.text((x, y), path.stem, fill="#111111", font=font)

    start = sheet_index * 4 + 1
    end = start + 3
    sheet.save(ROOT / f"contact-{start:02d}-{end:02d}.jpg", quality=88)
