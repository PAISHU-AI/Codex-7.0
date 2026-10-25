from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "输出/PPT与演示/ppt/taichuan-c-end-report-deck-20260724"
ASSET = OUT_DIR / "assets/01-community-smart-home-hero.png"
IMG_DIR = OUT_DIR / "rendered-slides"
PPTX_PATH = OUT_DIR / "taichuan-c-end-report-deck-presentation-safe-2026-07-24.pptx"

W, H = 1920, 1080
FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_ALT = "/System/Library/Fonts/STHeiti Medium.ttc"

BURGUNDY = "#651B2A"
BURGUNDY_DARK = "#43101C"
IVORY = "#F6F0E6"
PAPER = "#FCF9F3"
GOLD = "#B88A2B"
GREEN = "#2F6F50"
GREEN_LIGHT = "#DFEBE2"
CHARCOAL = "#20201E"
MUTED = "#6E6860"
LINE = "#DACFBD"
WHITE = "#FFFFFF"


def font(size, bold=False):
    path = FONT if Path(FONT).exists() else FONT_ALT
    return ImageFont.truetype(path, size)


def draw_wrapped(draw, text, xy, max_width, font_obj, fill=CHARCOAL, line_spacing=8):
    x, y = xy
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for ch in paragraph:
            trial = current + ch
            if draw.textbbox((0, 0), trial, font=font_obj)[2] <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = ch
        if current:
            lines.append(current)
    for line in lines:
        draw.text((x, y), line, font=font_obj, fill=fill)
        y += font_obj.size + line_spacing
    return y


def card(draw, xy, radius=22, fill=WHITE, outline=LINE, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def header(draw, n, title):
    draw.text((110, 72), "TAICHUAN C-END REPORT", font=font(24), fill=GOLD)
    draw.text((1780, 70), f"{n:02d}", font=font(24), fill=BURGUNDY, anchor="ra")
    draw.line((110, 118, 1810, 118), fill=LINE, width=2)
    draw_wrapped(draw, title, (110, 158), 1500, font(46), fill=BURGUNDY, line_spacing=6)
    draw.text((110, 1015), "PAISHU · 2026", font=font(18), fill=MUTED)


def save_slide(img, idx):
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    path = IMG_DIR / f"slide-{idx:02d}.png"
    img.save(path)
    return path


def base():
    return Image.new("RGB", (W, H), PAPER)


def cover(idx):
    hero = Image.open(ASSET).convert("RGB").resize((W, H))
    overlay = Image.new("RGBA", (860, H), (*tuple(int(BURGUNDY_DARK[i:i+2], 16) for i in (1, 3, 5)), 235))
    hero.paste(overlay, (0, 0), overlay)
    d = ImageDraw.Draw(hero)
    d.text((118, 270), "太川 C 端业务汇报", font=font(64), fill=WHITE)
    d.text((122, 390), "从社区入口到家庭安全服务闭环", font=font(34), fill=IVORY)
    d.text((122, 475), "业务板块简称：自在家", font=font(25), fill=GOLD)
    d.text((122, 525), "基于解决方案报告与运营执行标准手册整理", font=font(24), fill=IVORY)
    d.text((122, 1010), "2026-07-24", font=font(22), fill=IVORY)
    return save_slide(hero, idx)


def slide_2(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "C 端不是重做零售品牌，而是把 B 端社区入口变成二次收入")
    d.text((115, 265), "核心判断", font=font(25), fill=GOLD)
    draw_wrapped(d, "太川 C 端应从“已交付社区 + 物业入口 + 家庭轻改 + 本地服务”切入，先做低决策成本的家庭安全服务。", (115, 315), 780, font(38), fill=CHARCOAL, line_spacing=12)
    for x, num, lab in [(115, "10", "首批试点社区"), (430, "3", "标准产品包"), (745, "90", "天跑通闭环")]:
        card(d, (x, 660, x + 270, 805), fill=IVORY)
        d.text((x + 35, 684), num, font=font(48), fill=BURGUNDY)
        d.text((x + 35, 755), lab, font=font(22), fill=MUTED)
    card(d, (1080, 290, 1720, 750), radius=34, fill=WHITE)
    d.text((1135, 350), "本次汇报只解决三个问题", font=font(34), fill=BURGUNDY)
    for i, item in enumerate(["为什么现在做 C 端", "第一阶段怎么做", "需要哪些决策与资源"]):
        d.text((1150, 435 + i * 75), f"• {item}", font=font(30), fill=CHARCOAL)
    return save_slide(img, idx)


def four_cards(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "机会在存量社区：已有入口比公域流量更值得先打穿")
    items = [("B 端交付", "楼宇对讲、社区设备、物业关系形成入口资产"), ("家庭需求", "门口安全、老人儿童看护、燃气烟感、水浸提醒"), ("本地服务", "安装、调试、培训、售后比单品价格更能建立信任"), ("云端续费", "设备交付后继续形成提醒、存储、家属通知等订阅价值")]
    for i, (h, b) in enumerate(items):
        x = 115 + i * 445
        card(d, (x, 295, x + 365, 620), radius=24)
        d.rounded_rectangle((x + 28, 330, x + 138, 374), radius=16, fill=BURGUNDY if i == 0 else GREEN)
        d.text((x + 55, 337), f"0{i+1}", font=font(22), fill=WHITE)
        d.text((x + 30, 420), h, font=font(32), fill=BURGUNDY)
        draw_wrapped(d, b, (x + 30, 485), 285, font(23), fill=MUTED)
        if i < 3:
            d.polygon([(x + 385, 445), (x + 430, 470), (x + 385, 495)], fill=GOLD)
    d.text((120, 780), "结论：先在存量社区形成可复制样板，再决定是否扩大公域投放。", font=font(36), fill=BURGUNDY)
    return save_slide(img, idx)


def positioning(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "业务定位要收窄：自在家先做社区家庭安全与轻智能服务")
    card(d, (120, 285, 860, 760), radius=24); d.text((170, 340), "第一阶段不做", font=font(34), fill=BURGUNDY)
    for i, item in enumerate(["重装修全屋智能", "高成本公域零售", "一次性硬件卖货", "缺少安装售后的低价竞争"]):
        d.text((185, 425 + i * 62), f"• {item}", font=font(28), fill=MUTED)
    card(d, (1010, 285, 1750, 760), radius=24, fill=GREEN_LIGHT, outline=GREEN); d.text((1060, 340), "第一阶段要做", font=font(34), fill=GREEN)
    for i, item in enumerate(["家庭安防入门包", "老人儿童看护包", "智慧家庭轻改包", "社区家庭服务包"]):
        d.text((1075, 425 + i * 62), f"• {item}", font=font(28), fill=CHARCOAL)
    d.text((140, 880), "定位越窄，社区试点越容易成交、交付、复盘和复制。", font=font(36), fill=BURGUNDY)
    return save_slide(img, idx)


def user_segments(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "三类用户决定三套话术：不要用同一套卖法打所有家庭")
    segs = [("存量社区家庭", "已接触太川社区设备，对门禁和物业入口有认知", "从门口安全和社区服务增购切入"), ("老人儿童家庭", "家属关注异常通知、紧急呼叫和出入提醒", "从看护安心和远程提醒切入"), ("新房旧改家庭", "需要低施工、短周期、能快速验收的轻改方案", "从少施工、快交付和场景联动切入")]
    for i, (h, desc, key) in enumerate(segs):
        x = 120 + i * 580
        card(d, (x, 300, x + 455, 785), radius=24)
        d.text((x + 35, 345), f"0{i+1}", font=font(24), fill=GOLD)
        d.text((x + 35, 415), h, font=font(34), fill=BURGUNDY)
        draw_wrapped(d, desc, (x + 35, 505), 360, font(24), fill=MUTED)
        draw_wrapped(d, key, (x + 35, 655), 360, font(26), fill=GREEN)
    return save_slide(img, idx)


def product_matrix(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "产品不按设备堆清单，而按家庭场景打包")
    data = [("安防入门包", "门口陌生人 / 基础安全", "AI门铃、门磁、烟感/燃气/水浸、云提醒"), ("看护关怀包", "老人独居 / 儿童在家", "紧急呼叫、出入提醒、活动感知、家属通知"), ("轻改联动包", "旧改 / 新房小改", "中控屏、照明、窗帘、空调/暖通联动"), ("社区服务包", "物业服务 / 家庭增购", "报修、通知、访客、运维、增购入口")]
    for i, (h, scene, content) in enumerate(data):
        x = 115 + i * 440
        card(d, (x, 300, x + 360, 780), radius=24)
        d.rounded_rectangle((x + 30, 340, x + 170, 382), radius=16, fill=BURGUNDY if i == 0 else GREEN)
        d.text((x + 45, 348), f"PACK {i+1}", font=font(19), fill=WHITE)
        d.text((x + 30, 430), h, font=font(31), fill=CHARCOAL)
        draw_wrapped(d, scene, (x + 30, 510), 285, font(23), fill=GOLD)
        draw_wrapped(d, content, (x + 30, 610), 285, font(23), fill=MUTED)
    return save_slide(img, idx)


def channel_priority(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "渠道优先级：先社区和物业，再服务商，最后才是公域")
    channels = ["已交付社区/物业", "本地安装服务商", "小程序/私域商城", "电商旗舰店", "公域内容投放"]
    colors = [BURGUNDY, GREEN, GOLD, "#BFB6A6", "#D8D1C6"]
    for i, ch in enumerate(channels):
        y = 300 + i * 105; w = 1120 - i * 135
        d.rounded_rectangle((120, y, 120 + w, y + 64), radius=18, fill=colors[i])
        d.text((150, y + 15), f"{i+1}. {ch}", font=font(28), fill=WHITE if i < 3 else CHARCOAL)
    card(d, (1400, 345, 1725, 725), radius=24, fill=IVORY)
    d.text((1445, 395), "判断", font=font(24), fill=GOLD)
    draw_wrapped(d, "太川的优势不是从零买流量，而是把已有社区信任转成家庭订单。", (1445, 465), 230, font(29), fill=BURGUNDY)
    return save_slide(img, idx)


def operating_loop(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "运营闭环必须跑通：触达、成交、安装、售后、续费不能断")
    steps = [("社区筛选", "准入评估"), ("物业共识", "联合背书"), ("现场体验", "样板展示"), ("需求问诊", "套餐匹配"), ("小程序下单", "订单留痕"), ("预约安装", "上门前确认"), ("交付培训", "绑定与测试"), ("售后续费", "工单和复购")]
    for i, (h, b) in enumerate(steps):
        x = 120 + (i % 4) * 445; y = 300 + (i // 4) * 210
        card(d, (x, y, x + 355, y + 128), radius=20)
        d.text((x + 26, y + 28), f"{i+1:02d}", font=font(22), fill=GOLD)
        d.text((x + 100, y + 25), h, font=font(29), fill=BURGUNDY)
        d.text((x + 100, y + 75), b, font=font(22), fill=MUTED)
    d.text((135, 790), "如果只做销售，不做安装与售后闭环，C 端会退化成低毛利硬件零售。", font=font(36), fill=BURGUNDY)
    return save_slide(img, idx)


def organization(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "组织分工要按闭环设置，而不是按硬件销售设置")
    roles = [("C端运营负责人", "目标、节奏、数据、跨部门协调"), ("社区运营", "社区名单、物业沟通、活动组织"), ("销售顾问", "需求问诊、套餐推荐、下单转化"), ("安装服务商", "勘测、安装、调试、用户培训"), ("售后客服", "工单接收、分派、跟进、回访"), ("平台运营", "小程序、云服务、续费、数据看板")]
    for i, (h, b) in enumerate(roles):
        x = 120 + (i % 3) * 580; y = 300 + (i // 3) * 220
        card(d, (x, y, x + 455, y + 145), radius=20)
        d.text((x + 30, y + 30), h, font=font(30), fill=BURGUNDY)
        d.text((x + 30, y + 82), b, font=font(22), fill=MUTED)
    d.text((135, 815), "关键管理动作：每个订单必须有责任人、状态、SLA 和关闭记录。", font=font(36), fill=GREEN)
    return save_slide(img, idx)


def roadmap(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "12 个月路线：先验证模型，再复制城市网络")
    phases = [("0-90天", "试点验证", "10个存量社区、3个套装、安装SOP、售后SLA、小程序闭环"), ("90-180天", "网络成型", "城市安装服务商、首批转化数据、客单价和退款率复盘"), ("180-365天", "规模复制", "重点城市扩张、云服务续费、家庭复购、物业联合运营")]
    for i, (time, h, b) in enumerate(phases):
        x = 130 + i * 575
        card(d, (x, 315, x + 455, 725), radius=24)
        d.text((x + 34, 360), time, font=font(28), fill=GOLD)
        d.text((x + 34, 430), h, font=font(36), fill=BURGUNDY)
        draw_wrapped(d, b, (x + 34, 530), 360, font(24), fill=MUTED)
    d.text((140, 840), "阶段门槛：每一阶段都必须以真实社区数据通过复盘后再扩大投入。", font=font(36), fill=BURGUNDY)
    return save_slide(img, idx)


def kpi_dashboard(idx):
    img = base(); d = ImageDraw.Draw(img); header(d, idx, "看板只盯一条漏斗：从社区触达到续费复购")
    kpis = [("触达", "社区触达率"), ("线索", "线索转化率"), ("成交", "套装客单价"), ("履约", "安装履约时长"), ("质量", "售后工单率"), ("续费", "云服务开通率"), ("复购", "年度续费率 / 家庭复购率"), ("风险", "投诉率 / 退款率")]
    for i, (h, b) in enumerate(kpis):
        x = 120 + (i % 4) * 445; y = 285 + (i // 4) * 205
        card(d, (x, y, x + 355, y + 132), radius=20, fill=IVORY if i < 4 else WHITE)
        d.text((x + 28, y + 28), h, font=font(30), fill=BURGUNDY)
        d.text((x + 28, y + 80), b, font=font(21), fill=MUTED)
    d.text((140, 775), "日报看执行，周报看漏斗，月报看模型是否值得复制。", font=font(38), fill=GREEN)
    return save_slide(img, idx)


def close(idx):
    hero = Image.open(ASSET).convert("RGB").resize((W, H))
    shade = Image.new("RGBA", (W, H), (67, 16, 28, 180))
    hero.paste(shade, (0, 0), shade)
    d = ImageDraw.Draw(hero)
    d.text((122, 150), "本次需要拍板的三件事", font=font(58), fill=WHITE)
    decisions = [("试点范围", "确认首批城市与10个存量社区名单"), ("产品与价格", "确认3套标准产品包、安装费与云服务权益"), ("组织资源", "确认C端负责人、服务商政策和数据看板责任")]
    for i, (h, b) in enumerate(decisions):
        x = 125 + i * 565
        card(d, (x, 655, x + 455, 815), radius=24, fill=WHITE)
        d.text((x + 35, 695), h, font=font(30), fill=BURGUNDY)
        d.text((x + 35, 750), b, font=font(21), fill=MUTED)
    d.text((125, 940), "建议：批准 90 天试点，以真实成交、履约和续费数据决定下一阶段扩张。", font=font(33), fill=IVORY)
    return save_slide(hero, idx)


def build_images():
    paths = [
        cover(1), slide_2(2), four_cards(3), positioning(4), user_segments(5), product_matrix(6),
        channel_priority(7), operating_loop(8), organization(9), roadmap(10), kpi_dashboard(11), close(12),
    ]
    return paths


def build_ppt(paths):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    for p in paths:
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(str(p), 0, 0, width=prs.slide_width, height=prs.slide_height)
    prs.core_properties.title = "太川C端业务汇报-放映安全版"
    prs.core_properties.author = "PAISHU"
    prs.save(PPTX_PATH)
    print(PPTX_PATH)


if __name__ == "__main__":
    build_ppt(build_images())
