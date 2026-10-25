from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)


profiles = [
    ("lin", (42, 64, 78), (211, 150, 105), (28, 118, 102)),
    ("xu", (91, 70, 54), (196, 122, 86), (45, 82, 130)),
    ("chen", (50, 47, 62), (224, 165, 125), (151, 87, 63)),
    ("mira", (38, 85, 83), (184, 114, 96), (102, 118, 68)),
    ("hao", (76, 58, 49), (213, 139, 92), (62, 83, 104)),
    ("wen", (56, 71, 88), (191, 132, 101), (128, 70, 81)),
]


def portrait(name, bg, skin, accent):
    img = Image.new("RGB", (480, 560), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 360, 480, 560), fill=tuple(max(0, c - 20) for c in bg))
    d.ellipse((-100, -80, 300, 260), fill=tuple(min(255, c + 25) for c in bg))
    d.ellipse((260, 30, 610, 390), fill=accent)
    d.rounded_rectangle((150, 260, 330, 540), radius=70, fill=accent)
    d.ellipse((135, 95, 345, 325), fill=skin)
    d.pieslice((120, 70, 360, 285), 180, 360, fill=(31, 33, 36))
    d.rounded_rectangle((177, 210, 303, 250), radius=26, fill=tuple(max(0, c - 13) for c in skin))
    d.ellipse((185, 185, 205, 205), fill=(38, 42, 44))
    d.ellipse((275, 185, 295, 205), fill=(38, 42, 44))
    d.arc((210, 205, 270, 245), 20, 160, fill=(90, 58, 52), width=4)
    d.rounded_rectangle((68, 420, 412, 560), radius=50, fill=(238, 234, 222))
    d.rounded_rectangle((95, 445, 385, 560), radius=42, fill=accent)
    d.line((112, 92, 372, 420), fill=(245, 238, 220), width=4)
    d.line((82, 390, 380, 82), fill=(245, 238, 220), width=3)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=80, threshold=3))
    img.save(ASSETS / f"avatar-{name}.png", optimize=True)


for item in profiles:
    portrait(*item)


hero = Image.new("RGB", (1400, 720), (232, 230, 220))
d = ImageDraw.Draw(hero)
for i in range(0, 1400, 70):
    color = (210 + (i // 70) % 3 * 8, 216 - (i // 70) % 2 * 12, 204)
    d.rectangle((i, 0, i + 36, 720), fill=color)
for y in range(70, 700, 110):
    d.line((0, y, 1400, y + 140), fill=(41, 54, 62), width=2)
for x in range(140, 1300, 170):
    d.ellipse((x - 14, 160 - 14, x + 14, 160 + 14), fill=(30, 116, 105))
    d.ellipse((x + 68, 420 - 14, x + 96, 420 + 14), fill=(151, 87, 63))
    d.line((x, 160, x + 82, 420), fill=(66, 82, 91), width=4)
d.rounded_rectangle((78, 82, 650, 585), radius=36, fill=(245, 242, 232))
d.rounded_rectangle((128, 132, 378, 158), radius=12, fill=(31, 35, 38))
d.rounded_rectangle((128, 202, 560, 230), radius=14, fill=(64, 87, 98))
d.rounded_rectangle((128, 262, 520, 290), radius=14, fill=(194, 123, 81))
d.rounded_rectangle((128, 365, 305, 418), radius=22, fill=(30, 116, 105))
d.rounded_rectangle((330, 365, 520, 418), radius=22, fill=(42, 48, 52))
hero = hero.filter(ImageFilter.GaussianBlur(radius=0.25))
hero.save(ASSETS / "network-map.png", optimize=True)
