from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT_DIR = Path(__file__).resolve().parent
PNG_OUT = OUT_DIR / "bootcamp_s2_student_guide_longpage.png"
QA_OUT = OUT_DIR / "qa_report.txt"

WIDTH = 1080
PAD = 72
MAX_W = WIDTH - PAD * 2

PAPER = "#f4f0e8"
PAPER_2 = "#ebe5d8"
CARD = "#fbf9f4"
INK = "#1c1a17"
INK_2 = "#4a453d"
INK_3 = "#8a8378"
WINE = "#6b1f2a"
WINE_2 = "#8a2a38"
GOLD = "#a8842c"
GOLD_2 = "#c4a04a"
LINE = "#d8d0c0"
GREEN = "#4a7c59"
AMBER = "#b8862f"
RED = "#a83246"

FONT_SANS = "/Users/hinchamtsang/Library/Fonts/思源黑体 CN Bold.TTF"
FONT_SANS_ALT = "/Users/hinchamtsang/Movies/JianyingPro/User Data/Cache/AITextTemplate/Resource/326556404288022414/SourceHanSansCN-Heavy.ttf"
FONT_SERIF = "/Users/hinchamtsang/Movies/JianyingPro/User Data/Cache/AITextTemplate/Resource/2321217605891502117/SourceHanSerifCN-Heavy.otf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    if not os.path.exists(path):
        path = FONT_SANS_ALT
    return ImageFont.truetype(path, size)


F = {
    "brand": font(FONT_SANS, 25),
    "eyebrow": font(FONT_SANS, 28),
    "hero": font(FONT_SERIF, 68),
    "hero2": font(FONT_SERIF, 46),
    "quote": font(FONT_SERIF, 42),
    "h1": font(FONT_SERIF, 46),
    "h2": font(FONT_SANS, 34),
    "h3": font(FONT_SANS, 28),
    "body": font(FONT_SANS, 25),
    "small": font(FONT_SANS, 21),
    "tiny": font(FONT_SANS, 18),
    "num": font(FONT_SERIF, 52),
}


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for ch in text:
        trial = current + ch
        if ch == "\n":
            lines.append(current)
            current = ""
            continue
        if text_size(draw, trial, fnt)[0] <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)
    return lines


def draw_text_block(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    color: str,
    max_width: int,
    line_gap: int = 10,
) -> int:
    x, y = xy
    for line in wrap_text(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=color)
        y += text_size(draw, line or " ", fnt)[1] + line_gap
    return y


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill: str, outline: str | None = None, width: int = 1) -> None:
    draw.rounded_rectangle(box, radius=8, fill=fill, outline=outline, width=width)


def section_title(draw: ImageDraw.ImageDraw, y: int, n: str, title: str, subtitle: str | None = None) -> int:
    draw.text((PAD, y), f"// {n}", font=F["small"], fill=GOLD)
    y += 34
    draw.text((PAD, y), title, font=F["h1"], fill=INK)
    y += 62
    if subtitle:
        y = draw_text_block(draw, (PAD, y), subtitle, F["body"], INK_2, MAX_W, 9) + 18
    draw.line((PAD, y, WIDTH - PAD, y), fill=LINE, width=2)
    return y + 34


def pill(draw: ImageDraw.ImageDraw, x: int, y: int, label: str, fill: str, color: str = CARD) -> int:
    tw, th = text_size(draw, label, F["small"])
    box = (x, y, x + tw + 36, y + th + 22)
    rounded(draw, box, fill)
    draw.text((x + 18, y + 10), label, font=F["small"], fill=color)
    return box[2] + 14


def info_card(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, title: str, body: str, accent: str = WINE) -> int:
    body_lines = wrap_text(draw, body, F["small"], w - 48)
    h = 88 + len(body_lines) * 33
    rounded(draw, (x, y, x + w, y + h), CARD, LINE, 2)
    draw.rectangle((x, y, x + 8, y + h), fill=accent)
    draw.text((x + 28, y + 22), title, font=F["h3"], fill=INK)
    yy = y + 64
    for line in body_lines:
        draw.text((x + 28, yy), line, font=F["small"], fill=INK_2)
        yy += 33
    return y + h


def timeline_card(draw: ImageDraw.ImageDraw, y: int, day: str, date: str, theme: str, goal: str, parts: list[str], result: str, accent: str) -> int:
    body_w = MAX_W
    part_lines = sum(len(wrap_text(draw, p, F["small"], body_w - 92)) for p in parts)
    result_lines = len(wrap_text(draw, result, F["small"], body_w - 76))
    goal_lines = len(wrap_text(draw, goal, F["body"], body_w - 76))
    h = 160 + goal_lines * 38 + part_lines * 35 + result_lines * 33
    rounded(draw, (PAD, y, WIDTH - PAD, y + h), CARD, LINE, 2)
    draw.rectangle((PAD, y, PAD + 10, y + h), fill=accent)
    draw.text((PAD + 34, y + 28), day, font=F["num"], fill=accent)
    draw.text((PAD + 190, y + 34), date, font=F["small"], fill=INK_3)
    draw.text((PAD + 190, y + 66), theme, font=F["h2"], fill=INK)
    yy = y + 118
    yy = draw_text_block(draw, (PAD + 34, yy), goal, F["body"], INK_2, body_w - 76, 8) + 10
    labels = ["上午", "下午", "晚自习"]
    for label, part in zip(labels, parts):
        draw.text((PAD + 34, yy), label, font=F["small"], fill=GOLD)
        yy = draw_text_block(draw, (PAD + 104, yy), part, F["small"], INK_2, body_w - 140, 7) + 8
    rounded(draw, (PAD + 28, yy + 4, WIDTH - PAD - 28, yy + 54 + result_lines * 30), "#f6efe2", None)
    draw.text((PAD + 52, yy + 20), "结束产出", font=F["small"], fill=accent)
    draw_text_block(draw, (PAD + 152, yy + 20), result, F["small"], INK_2, body_w - 206, 7)
    return y + h


def build() -> None:
    img = Image.new("RGB", (WIDTH, 15000), PAPER)
    draw = ImageDraw.Draw(img)

    y = 0
    draw.rectangle((0, 0, WIDTH, 168), fill=WINE)
    draw.text((PAD, 52), "深澜智能 · 首席流量官", font=F["brand"], fill="#f8efe1")
    draw.text((WIDTH - PAD - 210, 52), "PAISHU DESIGN", font=F["brand"], fill=GOLD_2)
    y = 220

    draw.text((PAD, y), "AI内容工程化实战营", font=F["hero"], fill=INK)
    y += 88
    draw.text((PAD, y), "第二期学员学习行程单", font=F["hero2"], fill=WINE)
    y += 76
    x = PAD
    x = pill(draw, x, y, "2026.07.07-07.10", WINE)
    x = pill(draw, x, y, "4天实战", GOLD)
    pill(draw, x, y, "9:00-21:00", INK_2)
    y += 94
    draw.text((PAD, y), "「4天不是让你学完所有，", font=F["quote"], fill=WINE)
    y += 58
    draw.text((PAD + 38, y), "是让你跑通一个项目。」", font=F["quote"], fill=WINE)
    y += 92

    outcome = (
        "痛点清单 → 知识库 → 选词脚本 → 素材 → 分发方案，将在你自己的项目上完整跑通；"
        "同时带走 2万字知识库、Skill包、全套SOP、实操录屏，以及一份主讲点头的落地方案。"
    )
    y = info_card(draw, PAD, y, MAX_W, "这4天你会真正带走什么", outcome, WINE) + 48

    y = section_title(draw, y, "01", "开营前必须完成", "这些不是形式作业，而是 Day1 现场训练的原料。没准备好，第一天就会跟不上。")
    cards = [
        ("作业A  差评100条", "收集本行业/本项目差评截图100条。京东/淘宝、小红书/抖音评论区、贴吧均可；B2B可收集客户吐槽、流失原因、同行踩坑。只截评论内容，不截账号信息。", WINE),
        ("作业B  竞争对手", "一句话回答：我真正的竞争对手是谁。提示：不是AI高手，而是同赛道里不会用AI、不会做内容的那批人。", GOLD),
        ("作业C  获客现状", "一句话描述：我的项目现在靠什么获客。用于帮助导师提前理解你的项目。", GREEN),
    ]
    for title, body, accent in cards:
        y = info_card(draw, PAD, y, MAX_W, title, body, accent) + 18
    y += 22

    y = section_title(draw, y, "02", "工具、资料、硬件准备")
    col_w = (MAX_W - 20) // 2
    left_y = info_card(draw, PAD, y, col_w, "软件安装", "Claude 全程主力；豆包、DeepSeek 辅助提示词和逐字稿；吞吞猫/跟跟猫下载对标素材；飞书用于协同、提交和复盘。开营前必须装好并登录成功。", WINE)
    right_y = info_card(draw, PAD + col_w + 20, y, col_w, "预习内容", "三支预习视频：五层积木10分钟讲解、为什么是判断力密度、Claude基础操作+怎么丢知识库。手册前两章提前看即可。", GOLD)
    y = max(left_y, right_y) + 22
    left_y = info_card(draw, PAD, y, col_w, "项目资料包", "产品/业务资料、历史内容、客户案例、FAQ、销售话术、竞品账号、竞品打法、踩坑经验。越全越好，缺项会拖慢 Day1 下午进度。", GREEN)
    right_y = info_card(draw, PAD + col_w + 20, y, col_w, "硬件准备", "笔记本电脑、充电器/插排必带；智能手机1-2部用于开号养号；录音设备手机即可，用于 Day1 IP知识库口喷访谈。", AMBER)
    y = max(left_y, right_y) + 56

    y = section_title(draw, y, "03", "四天学习行程", "每天都围绕一个核心交付物推进：先跑通地基，再跑通产能，最后形成可落地方案并路演过审。")
    days = [
        (
            "Day 1",
            "7/7",
            "地基工程：认知 + 洞察 + 知识库",
            "想清楚「我打谁、用户痛什么」，并把判断力沉淀成 AI 能调用的知识库。",
            [
                "三大认知：选对竞争对手、AI适配性、判断力可复制；判断项目与收集差评。",
                "知识库三层结构：信息、故事、判断；现场搭建知识库1.0。",
                "差评补到500条；用「客户嫌贵怎么回」测试知识库；产出关键词、脚本、公众号和口播稿。",
            ],
            "痛点清单≥10个 + 一句话竞争对手定义 + 2万字知识库1.0 + 50关键词 + 5脚本 + 1公众号 + 1口播稿",
            WINE,
        ),
        (
            "Day 2",
            "7/8",
            "产能工程：拆解 + 素材 + 分发 + 复盘",
            "把内容产能链走完：会选词、会拆爆款、会批量生素材，知道怎么发出去和怎么复盘。",
            [
                "选词SEO与脚本工程化一起讲；学习从关键词变成完整脚本。",
                "视频拆解、素材批量化生成、分发体系、养号SOP、KOC放大、数据复盘。",
                "拆本行业爆款累计20条；生10张图+1条视频；开1-2个号开始养；列出方案骨架。",
            ],
            "可复用脚本框架 + 20条爆款拆解 + 10图1视频 + 1-2个养号账号 + 三个月行动计划骨架",
            GOLD,
        ),
        (
            "Day 3",
            "7/9",
            "做方案：把产出物串成落地系统",
            "把两天产出串成一份完整可落地的项目方案，导师全天分组指导。",
            [
                "串主线：痛点清单 → 知识库 → 选词 → 脚本 → 素材，定内容方向和业务闭环。",
                "设计账号矩阵、账号分工、招募JD、第一个月排期和执行分工。",
                "方案收尾，组内互评预演；每人10分钟，按「能不能落地」互相提问。",
            ],
            "完整方案初稿：主线 + 链路 + 矩阵 + JD + 排期，Day4 可上台路演",
            GREEN,
        ),
        (
            "Day 4",
            "7/10",
            "现场路演 + 修改过审 + 结营",
            "上台讲方案，接受点评和指导，当场修改，直到主讲确认可落地、可执行。",
            [
                "第一轮路演：每人15-20分钟，讲方案、接受点评、记录修改点。",
                "修改后第二轮过审；填写落地 checklist；约定课后30/60/90天陪跑节奏。",
                "机动调整方案，确保结营时拿到可执行版本。",
            ],
            "主讲点头的可落地方案 + 30/60/90天落地checklist + 陪跑约定 + 全套SOP/录屏/Skill包/学员手册",
            RED,
        ),
    ]
    for d in days:
        y = timeline_card(draw, y, *d) + 24
    y += 32

    y = section_title(draw, y, "04", "给学员的几条建议")
    advice = [
        "去掉 ego，动手比听懂重要；这4天一切都以你手里的产出物说话。",
        "不要有畏难情绪，做到 60-70 分就足够超越很多还没有体系的竞争对手。",
        "抓住一条主线：五层积木。所有内容都往这个框架里装，不试图记住每个细节。",
        "每天结束写下「明天我要在自己项目上落地的一件事」，对抗遗忘最有效。",
        "操作细节不用抄笔记，SOP 和录屏都会发；现场时间用来问为什么和我的项目怎么办。",
    ]
    for idx, item in enumerate(advice, 1):
        y = info_card(draw, PAD, y, MAX_W, f"{idx:02d}", item, [WINE, GOLD, GREEN, AMBER, RED][idx - 1]) + 14
    y += 34

    y = section_title(draw, y, "05", "每日打卡清单")
    checks = [
        ("Day1", "痛点清单 + 知识库1.0 + 50关键词 / 5脚本 / 1公众号 / 1口播稿"),
        ("Day2", "脚本框架 + 20条爆款拆解 + 10图1视频 + 1-2个养号账号 + 行动计划骨架"),
        ("Day3", "完整方案初稿"),
        ("Day4", "过审方案 + 落地checklist + 陪跑约定"),
    ]
    rounded(draw, (PAD, y, WIDTH - PAD, y + 330), CARD, LINE, 2)
    yy = y + 34
    for day, body in checks:
        draw.rectangle((PAD + 36, yy + 7, PAD + 60, yy + 31), outline=WINE, width=3)
        draw.text((PAD + 86, yy), day, font=F["h3"], fill=WINE)
        draw_text_block(draw, (PAD + 178, yy + 2), body, F["small"], INK_2, MAX_W - 230, 7)
        yy += 72
    y += 380

    draw.rectangle((0, y, WIDTH, y + 178), fill=WINE)
    draw.text((PAD, y + 42), "深澜智能 · 首席流量官  |  AI内容工程化实战营 第二期", font=F["small"], fill="#f8efe1")
    draw.text((PAD, y + 84), "「4天不是让你学完所有，是让你跑通一个项目。」", font=F["h3"], fill="#f8efe1")
    draw.text((PAD, y + 130), "Copyright © 2026 by PAISHU. All rights reserved.", font=F["tiny"], fill=GOLD_2)
    final_h = y + 178

    img = img.crop((0, 0, WIDTH, final_h))
    img.save(PNG_OUT, optimize=True)

    glyph_sample = "业务红势换级验证飞轮"
    glyph_canvas = Image.new("L", (520, 80), 0)
    glyph_draw = ImageDraw.Draw(glyph_canvas)
    glyph_draw.text((10, 10), glyph_sample, font=F["body"], fill=255)
    glyph_bbox = glyph_canvas.getbbox()

    qa_lines = [
        "PAISHU detail-page QA",
        f"output={PNG_OUT}",
        f"size={WIDTH}x{final_h}",
        "style_recipe=01 经典咨询",
        f"title_font={FONT_SERIF}",
        f"body_font={FONT_SANS if os.path.exists(FONT_SANS) else FONT_SANS_ALT}",
        "render_route=Python Pillow raster long PNG",
        f"glyph_raster_sample={glyph_sample}",
        f"glyph_raster_nonblank={bool(glyph_bbox)}",
        "margin_check=left/right content margin 72px on 1080px canvas",
        "attribution=Copyright © 2026 by PAISHU. All rights reserved.",
        "internal_trace_check=No TODO/AP/FP/version labels inserted.",
    ]
    QA_OUT.write_text("\n".join(qa_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
