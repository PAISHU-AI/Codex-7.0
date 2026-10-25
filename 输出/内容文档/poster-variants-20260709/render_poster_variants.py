from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
PORTRAIT = Path("/Users/hinchamtsang/Desktop/IMG_7235.JPG")

W, H = 1536, 3840

FONT_SANS = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_SERIF = "/System/Library/Fonts/Supplemental/Songti.ttc"


def font(size: int, serif: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_SERIF if serif else FONT_SANS
    return ImageFont.truetype(path, size)


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for raw in text.split("\n"):
        if not raw:
            lines.append("")
            continue
        current = ""
        for ch in raw:
            test = current + ch
            if text_size(draw, test, fnt)[0] <= max_w:
                current = test
            else:
                if current:
                    lines.append(current)
                current = ch
        if current:
            lines.append(current)
    return lines


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: str,
    max_w: int,
    line_gap: int = 10,
    align: str = "left",
) -> int:
    x, y = xy
    lines = wrap_text(draw, text, fnt, max_w)
    line_h = text_size(draw, "深", fnt)[1] + line_gap
    for line in lines:
        tx = x
        if align == "center":
            tx = x + (max_w - text_size(draw, line, fnt)[0]) // 2
        draw.text((tx, y), line, font=fnt, fill=fill)
        y += line_h
    return len(lines) * line_h


def lerp(a: int, b: int, t: float) -> int:
    return int(a + (b - a) * t)


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.strip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def gradient_bg(top: str, bottom: str) -> Image.Image:
    a, b = hex_to_rgb(top), hex_to_rgb(bottom)
    img = Image.new("RGB", (W, H), top)
    pix = img.load()
    for y in range(H):
        t = y / max(1, H - 1)
        col = tuple(lerp(a[i], b[i], t) for i in range(3))
        for x in range(W):
            pix[x, y] = col
    return img


def add_noise(img: Image.Image, opacity: int = 18) -> None:
    noise = Image.effect_noise((W, H), 24).convert("L")
    alpha = noise.point(lambda p: int(p * opacity / 255))
    overlay = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    overlay.putalpha(alpha)
    img.alpha_composite(overlay)


def glow(img: Image.Image, center: tuple[int, int], radius: int, color: str, alpha: int) -> None:
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    cx, cy = center
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(*hex_to_rgb(color), alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(radius // 2))
    img.alpha_composite(layer)


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], r: int, fill: str, outline: str | None = None, width: int = 1) -> None:
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def circle_portrait(size: int) -> Image.Image:
    im = Image.open(PORTRAIT).convert("RGB")
    im = ImageOps.fit(im, (size, size), method=Image.Resampling.LANCZOS, centering=(0.5, 0.34))
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((0, 0, size - 1, size - 1), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def chip_illustration(img: Image.Image, x: int, y: int, s: int, accent: str, muted: str) -> None:
    d = ImageDraw.Draw(img)
    cx, cy = x + s // 2, y + s // 2
    for i in range(7):
        off = i * 30
        d.line((cx, cy, x - 60, y + off), fill=muted, width=2)
        d.line((cx, cy, x + s + 70, y + off + 20), fill=muted, width=2)
    d.polygon(
        [(cx, y + 10), (x + s - 20, cy), (cx, y + s - 10), (x + 20, cy)],
        fill=(0, 0, 0, 0),
        outline=accent,
    )
    pad_x = max(46, int(s * 0.28))
    pad_y = max(48, int(s * 0.32))
    d.rounded_rectangle((x + pad_x, y + pad_y, x + s - pad_x, y + s - pad_y), radius=28, fill=(*hex_to_rgb(accent), 45), outline=accent, width=3)
    d.text((cx - 46, cy - 38), "AI", font=font(70), fill=accent)


@dataclass(frozen=True)
class Theme:
    name: str
    slug: str
    bg_top: str
    bg_bottom: str
    panel: str
    panel_alt: str
    text: str
    muted: str
    weak: str
    line: str
    red: str
    gold: str
    cyan: str
    serif_title: bool
    light: bool = False


THEMES = [
    Theme(
        "深蓝科技战报",
        "tech-dark",
        "#061326",
        "#020814",
        "#0A1B33",
        "#0E2541",
        "#F8FBFF",
        "#CBD7EA",
        "#7B8CA8",
        "#2E4A73",
        "#FF4B4B",
        "#D8B45C",
        "#4AE3FF",
        False,
    ),
    Theme(
        "米白咨询海报",
        "ivory-consulting",
        "#F6F0E6",
        "#ECE2D2",
        "#FFFDF7",
        "#F4EBDD",
        "#191511",
        "#4E463B",
        "#8E8272",
        "#D8C9B5",
        "#9E1F33",
        "#AA802E",
        "#2C6C75",
        True,
        True,
    ),
    Theme(
        "黑金发布会",
        "black-gold",
        "#090806",
        "#1A0D10",
        "#15110B",
        "#21170E",
        "#FFF4DB",
        "#D8C69D",
        "#8F7952",
        "#5A4121",
        "#E4393E",
        "#DDBA67",
        "#CDA36B",
        True,
    ),
]


DATA_CARDS = [
    ("月GMV", "560万", "金花黑茶"),
    ("月GMV", "4000万", "洗护用品"),
    ("月GMV", "1000万", "婴幼儿营养品"),
]

PROOF = ["6000+服务商家", "50个电商案例验证", "8年操盘经验", "4天跑通"]

ROADMAP = [
    ("DAY 1-2", "理论+实战"),
    ("DAY 3", "梳理+定制方案"),
    ("DAY 4", "路演+压力测试"),
    ("30天", "线上陪跑"),
]

GETS = [
    ("01", "AI知识库1.0（六层框架，当天验收）"),
    ("02", "选题库×100条（覆盖五层关键词）"),
    ("03", "脚本模板×5套（含去AI味清单）"),
    ("04", "定制3个月落地路线图"),
    ("05", "方法论手册+完整提示词库"),
    ("06", "30天楚川团队陪跑复盘"),
]

FOR_OK = [
    "年营收1000万以上消费品/本地服务品牌",
    "创始人亲自参加，不接受员工代参",
    "产品有复购，用户有主动推荐",
    "对建系统有认知，不找爆款公式",
]

FOR_NO = [
    "产品未验证0到1想靠内容救销量",
    "预算是试试看心态没有执行弹药",
]


def section_title(d: ImageDraw.ImageDraw, y: int, title: str, t: Theme) -> int:
    x0, x1 = 88, W - 88
    f = font(42)
    tw = text_size(d, title, f)[0]
    tx = (W - tw) // 2
    ly = y + 30
    d.line((x0, ly, tx - 42, ly), fill=t.red, width=5)
    d.line((tx + tw + 42, ly, x1, ly), fill=t.red, width=5)
    d.ellipse((tx - 24, ly - 11, tx - 2, ly + 11), fill=t.red)
    d.ellipse((tx + tw + 2, ly - 11, tx + tw + 24, ly + 11), fill=t.red)
    d.text((tx, y), title, font=f, fill=t.text)
    return y + 78


def draw_metric_section(d: ImageDraw.ImageDraw, y: int, t: Theme) -> int:
    y = section_title(d, y, "数据区 · VERIFIED RESULTS · 已验证数据", t)
    box = (88, y, W - 88, y + 360)
    rounded(d, box, 14, t.panel, t.line, 2)
    card_w = (W - 176 - 48) // 3
    for i, (k, v, label) in enumerate(DATA_CARDS):
        x = 118 + i * (card_w + 24)
        d.text((x + 92, y + 48), k, font=font(38), fill=t.text)
        d.line((x + 40, y + 126, x + 76, y + 126), fill=t.red, width=8)
        d.line((x + 60, y + 108, x + 80, y + 126), fill=t.red, width=8)
        d.line((x + 60, y + 144, x + 80, y + 126), fill=t.red, width=8)
        d.text((x + 120, y + 92), v, font=font(70), fill=t.red)
        d.text((x + 120, y + 176), label, font=font(36), fill=t.text)
    d.line((136, y + 250, W - 136, y + 250), fill=t.line, width=2)
    proof_w = (W - 248) // 4
    for i, item in enumerate(PROOF):
        x = 130 + i * proof_w
        d.rounded_rectangle((x, y + 288, x + 30, y + 318), radius=6, outline=t.red, width=3)
        d.text((x + 46, y + 277), item, font=font(31), fill=t.text)
    return y + 420


def draw_bootcamp(d: ImageDraw.ImageDraw, y: int, t: Theme) -> int:
    y = section_title(d, y, "BOOTCAMP · 产品内容", t)
    box = (88, y, W - 88, y + 460)
    rounded(d, box, 14, t.panel, t.line, 2)
    d.text((245, y + 42), "★ 首期限定", font=font(42), fill=t.red)
    d.text((520, y + 25), "29800元 / 家", font=font(60), fill=t.red)
    d.text((900, y + 42), "后续涨价至49800元", font=font(41), fill=t.text)
    d.text((420, y + 122), "仅限10个名额 · 每期不超过5家 · 审核入营", font=font(36), fill=t.text)
    d.line((138, y + 190, W - 138, y + 190), fill=t.line, width=2)
    x = 170
    gap = 305
    for i, (day, desc) in enumerate(ROADMAP):
        d.text((x + i * gap, y + 225), day, font=font(40), fill=t.red)
        d.text((x + i * gap - 6, y + 278), desc, font=font(34), fill=t.text)
        if i < 3:
            d.text((x + i * gap + 212, y + 250), "→", font=font(48), fill=t.weak)
    d.line((138, y + 340, W - 138, y + 340), fill=t.line, width=2)
    d.text((382, y + 375), "含：混剪系统授权 / 定制落地方案", font=font(39), fill=t.text)
    return y + 520


def draw_gets(d: ImageDraw.ImageDraw, y: int, t: Theme) -> int:
    y = section_title(d, y, "WHAT YOU GET · 带走什么", t)
    box = (88, y, W - 88, y + 360)
    rounded(d, box, 14, t.panel, t.line, 2)
    col_w = (W - 230) // 2
    for i, (num, txt) in enumerate(GETS):
        col = i % 2
        row = i // 2
        x = 130 + col * (col_w + 44)
        yy = y + 55 + row * 96
        d.rounded_rectangle((x, yy + 3, x + 46, yy + 49), radius=9, outline=t.red, width=3)
        d.text((x + 65, yy - 3), num, font=font(35), fill=t.red)
        d.text((x + 126, yy - 3), txt, font=font(33), fill=t.text)
    return y + 430


def draw_for(d: ImageDraw.ImageDraw, y: int, t: Theme) -> int:
    y = section_title(d, y, "WHO IS THIS FOR · 适合你吗", t)
    box = (88, y, W - 88, y + 470)
    rounded(d, box, 14, t.panel, t.line, 2)
    left_x, right_x = 145, 875
    yy = y + 45
    for item in FOR_OK:
        d.rounded_rectangle((left_x, yy + 6, left_x + 34, yy + 40), radius=7, outline=t.red, width=3)
        d.line((left_x + 8, yy + 24, left_x + 16, yy + 34), fill=t.red, width=4)
        d.line((left_x + 16, yy + 34, left_x + 30, yy + 12), fill=t.red, width=4)
        draw_wrapped(d, (left_x + 62, yy), item, font(34), t.text, 600, 8)
        yy += 58
    yy = y + 45
    for item in FOR_NO:
        d.rounded_rectangle((right_x, yy + 6, right_x + 34, yy + 40), radius=7, outline=t.red, width=3)
        d.line((right_x + 8, yy + 12, right_x + 28, yy + 34), fill=t.red, width=4)
        d.line((right_x + 28, yy + 12, right_x + 8, yy + 34), fill=t.red, width=4)
        draw_wrapped(d, (right_x + 62, yy), item, font(34), t.text, 500, 8)
        yy += 86
    d.line((138, y + 315, W - 138, y + 315), fill=t.line, width=2)
    d.text((365, y + 345), "● 前10个企业29800元 · 后续涨至49800元", font=font(40), fill=t.red)
    d.text((455, y + 397), "名额满即永久关闭 · 不再开放同价", font=font(40), fill=t.text)
    return y + 540


def draw_contact(d: ImageDraw.ImageDraw, img: Image.Image, y: int, t: Theme) -> int:
    y = section_title(d, y, "CONTACT · 加楚川本人", t)
    box = (88, y, W - 88, y + 540)
    rounded(d, box, 14, t.panel, t.line, 2)
    portrait_size = 300
    p = circle_portrait(portrait_size)
    ring = Image.new("RGBA", (portrait_size + 18, portrait_size + 18), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse((0, 0, portrait_size + 17, portrait_size + 17), fill=(*hex_to_rgb(t.red), 255))
    rd.ellipse((8, 8, portrait_size + 9, portrait_size + 9), fill=(*hex_to_rgb(t.panel), 255))
    img.alpha_composite(ring, (145, y + 92))
    img.alpha_composite(p, (154, y + 101))
    d.text((505, y + 72), "微信号 chulaoban724", font=font(54), fill=t.red)
    d.line((505, y + 152, W - 148, y + 152), fill=t.line, width=2)
    d.text((505, y + 190), "添加微信，发送“实战营”", font=font(34), fill=t.text)
    d.text((505, y + 238), "通过审核即锁定名额", font=font(34), fill=t.text)
    d.text((505, y + 286), "前10家先到先得，楚川本人确认", font=font(34), fill=t.text)
    d.text((505, y + 365), "楚川 / 深澜智能创始人  优晟股份副总裁", font=font(35), fill=t.text)
    d.text((505, y + 415), "8年连续创业   6000+商家服务   年产100万条短视频", font=font(34), fill=t.text)
    d.text((505, y + 465), "操盘天鹅到家GMV 3亿+   26个类目操盘至行业TOP1", font=font(34), fill=t.text)
    return y + 620


def draw_hero(d: ImageDraw.ImageDraw, img: Image.Image, t: Theme) -> int:
    if not t.light:
        glow(img, (1220, 210), 360, t.cyan, 65)
        glow(img, (280, 210), 310, t.red, 48)
    else:
        glow(img, (1240, 250), 300, t.gold, 35)
        glow(img, (270, 190), 250, t.red, 30)

    d.text((88, 82), "深澜智能 · DEEP AI", font=font(42), fill=t.text)
    d.text((1110, 82), "AI内容工作坊", font=font(42), fill=t.red)
    if t.slug == "ivory-consulting":
        title_font = font(128, serif=True)
        d.text((86, 190), "AI内容", font=title_font, fill=t.red)
        d.text((560, 300), "深度实战", font=font(128, serif=True), fill=t.text)
    else:
        d.text((86, 190), "AI内容", font=font(132), fill=t.red)
        d.text((560, 300), "深度实战", font=font(128, serif=t.serif_title), fill=t.text)
    d.text((92, 335), "工作坊", font=font(44), fill=t.red)
    d.text((92, 485), "深度AI，一起进化", font=font(48), fill=t.text)
    d.text((92, 550), "用五块积木，在AI时代重构内容生产体系", font=font(47), fill=t.text)
    chip_illustration(img, 1118, 250, 210, t.cyan, t.line)
    return 690


def render(t: Theme) -> Path:
    bg = gradient_bg(t.bg_top, t.bg_bottom).convert("RGBA")
    add_noise(bg, 13 if not t.light else 9)
    d = ImageDraw.Draw(bg)

    y = draw_hero(d, bg, t)
    y = draw_metric_section(d, y, t)
    y = draw_bootcamp(d, y, t)
    y = draw_gets(d, y, t)
    y = draw_for(d, y, t)
    y = draw_contact(d, bg, y, t)
    footer = "深澜智能 · DEEP AI · 2026 深度AI，一起进化"
    fw = text_size(d, footer, font(40))[0]
    d.text(((W - fw) // 2, H - 98), footer, font=font(40), fill=t.text)

    # Subtle outer vignette for the dark styles.
    if not t.light:
        vignette = Image.new("L", (W, H), 0)
        vd = ImageDraw.Draw(vignette)
        vd.rectangle((0, 0, W, H), fill=0)
        for i in range(90):
            alpha = int(150 * (i / 90) ** 2)
            vd.rectangle((i, i, W - i, H - i), outline=alpha, width=1)
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shadow.putalpha(vignette)
        bg.alpha_composite(shadow)

    out = ROOT / f"ai-content-workshop-{t.slug}.png"
    bg.convert("RGB").save(out, quality=96)
    return out


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    outputs = [render(t) for t in THEMES]
    for p in outputs:
        print(p)


if __name__ == "__main__":
    main()
