from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "输出/PPT与演示/ppt/taichuan-c-end-report-deck-20260724"
ASSET = OUT_DIR / "assets/01-community-smart-home-hero.png"
PPTX_PATH = OUT_DIR / "taichuan-c-end-report-deck-2026-07-24.pptx"
NOTES_PATH = OUT_DIR / "taichuan-c-end-report-deck-speaker-notes-2026-07-24.md"

W, H = Inches(13.333), Inches(7.5)

COLORS = {
    "burgundy": RGBColor(101, 27, 42),
    "burgundy_dark": RGBColor(67, 16, 28),
    "ivory": RGBColor(246, 240, 230),
    "paper": RGBColor(252, 249, 243),
    "gold": RGBColor(184, 138, 43),
    "green": RGBColor(47, 111, 80),
    "green_light": RGBColor(223, 235, 226),
    "charcoal": RGBColor(32, 32, 30),
    "muted": RGBColor(110, 104, 96),
    "line": RGBColor(218, 207, 189),
    "white": RGBColor(255, 255, 255),
}


def rgb(hex_color):
    hex_color = hex_color.strip("#")
    return RGBColor(int(hex_color[:2], 16), int(hex_color[2:4], 16), int(hex_color[4:], 16))


def set_run(run, size=18, bold=False, color=None, font="Arial Unicode MS"):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    for tag_name in ("a:latin", "a:ea", "a:cs"):
        node = rpr.find(qn(tag_name))
        if node is None:
            node = OxmlElement(tag_name)
            rpr.append(node)
        node.set("typeface", font)


def fill_bg(slide, color=COLORS["paper"]):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    return bg


def add_text(slide, text, x, y, w, h, size=18, bold=False, color=None, font="Arial Unicode MS", align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size, bold, color or COLORS["charcoal"], font)
    return box


def add_multi(slide, lines, x, y, w, h, size=16, color=None, bullet=False, gap=4):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.level = 0
        if bullet:
            p.text = f"• {line}"
        else:
            p.text = line
        for run in p.runs:
            set_run(run, size, False, color or COLORS["charcoal"])
    return box


def add_header(slide, n, title, kicker="TAICHUAN C-END REPORT"):
    add_text(slide, kicker, 0.7, 0.35, 3.8, 0.3, 8.5, True, COLORS["gold"], font="Aptos")
    add_text(slide, f"{n:02d}", 12.0, 0.32, 0.7, 0.32, 9, True, COLORS["burgundy"], font="Aptos", align=PP_ALIGN.RIGHT)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(0.72), Inches(11.95), Inches(0.01))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS["line"]
    line.line.fill.background()
    add_text(slide, title, 0.7, 0.95, 10.8, 0.65, 24, True, COLORS["burgundy"], font="Arial Unicode MS")


def add_footer(slide):
    add_text(slide, "PAISHU · 2026", 0.7, 7.05, 2.2, 0.22, 7.5, False, COLORS["muted"], font="Aptos")


def rounded_card(slide, x, y, w, h, fill=COLORS["white"], line=COLORS["line"]):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = line
    card.line.width = Pt(0.8)
    return card


def tag(slide, text, x, y, fill=COLORS["green"]):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(1.25), Inches(0.32))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    tx = shape.text_frame
    tx.clear()
    p = tx.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    set_run(run, 8.5, True, COLORS["white"], font="Aptos")
    return shape


def metric(slide, number, label, x, y, w=2.1):
    rounded_card(slide, x, y, w, 1.12, COLORS["ivory"], COLORS["line"])
    add_text(slide, number, x + 0.18, y + 0.16, w - 0.36, 0.38, 22, True, COLORS["burgundy"], font="Aptos")
    add_text(slide, label, x + 0.18, y + 0.63, w - 0.36, 0.3, 10.5, False, COLORS["muted"])


def add_arrow(slide, x, y, w, color=COLORS["gold"]):
    line = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(0.25))
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()
    return line


def make_prs():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # 1 Cover
    s = prs.slides.add_slide(blank)
    s.shapes.add_picture(str(ASSET), 0, 0, width=W, height=H)
    overlay = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(6.4), H)
    overlay.fill.solid()
    overlay.fill.fore_color.rgb = COLORS["burgundy_dark"]
    overlay.fill.transparency = 8
    overlay.line.fill.background()
    add_text(s, "太川 C 端业务汇报", 0.78, 1.58, 5.25, 0.72, 30, True, COLORS["white"], font="Arial Unicode MS")
    add_text(s, "从社区入口到家庭安全服务闭环", 0.82, 2.44, 4.85, 0.45, 17, False, COLORS["ivory"])
    add_text(s, "业务板块简称：自在家", 0.82, 3.08, 2.55, 0.3, 10.5, True, COLORS["gold"])
    add_text(s, "基于解决方案报告与运营执行标准手册整理", 0.82, 3.44, 4.75, 0.36, 10.5, False, COLORS["ivory"])
    add_text(s, "2026-07-24", 0.82, 6.65, 1.6, 0.25, 9, False, COLORS["ivory"], font="Aptos")

    slides = []

    def new_slide(n, title):
        sl = prs.slides.add_slide(blank)
        fill_bg(sl)
        add_header(sl, n, title)
        add_footer(sl)
        return sl

    # 2 Executive judgment
    s = new_slide(2, "C 端不是重做零售品牌，而是把 B 端社区入口变成二次收入")
    add_text(s, "核心判断", 0.78, 1.82, 1.5, 0.28, 11, True, COLORS["gold"], font="Aptos")
    add_text(s, "太川 C 端应从“已交付社区 + 物业入口 + 家庭轻改 + 本地服务”切入，先做低决策成本的家庭安全服务。", 0.78, 2.1, 6.2, 1.0, 21, True, COLORS["charcoal"], font="Arial Unicode MS")
    for x, num, lab in [(0.78, "10", "首批试点社区"), (3.05, "3", "标准产品包"), (5.32, "90", "天跑通闭环")]:
        metric(s, num, lab, x, 3.55)
    rounded_card(s, 7.4, 1.9, 4.7, 3.4, COLORS["white"], COLORS["line"])
    add_text(s, "本次汇报只解决三个问题", 7.75, 2.25, 3.7, 0.32, 16, True, COLORS["burgundy"])
    add_multi(s, ["为什么现在做 C 端", "第一阶段怎么做", "需要哪些决策与资源"], 7.78, 2.82, 3.8, 1.55, 15, COLORS["charcoal"], bullet=True)

    # 3 Why now
    s = new_slide(3, "机会在存量社区：已有入口比公域流量更值得先打穿")
    labels = [
        ("B 端交付", "楼宇对讲、社区设备、物业关系形成入口资产"),
        ("家庭需求", "门口安全、老人儿童看护、燃气烟感、水浸提醒"),
        ("本地服务", "安装、调试、培训、售后比单品价格更能建立信任"),
        ("云端续费", "设备交付后继续形成提醒、存储、家属通知等订阅价值"),
    ]
    x = 0.8
    for idx, (h, b) in enumerate(labels):
        rounded_card(s, x, 2.0, 2.55, 2.35, COLORS["white"], COLORS["line"])
        tag(s, f"0{idx+1}", x + 0.25, 2.25, COLORS["burgundy"] if idx == 0 else COLORS["green"])
        add_text(s, h, x + 0.28, 2.75, 1.9, 0.35, 16, True, COLORS["charcoal"])
        add_text(s, b, x + 0.28, 3.22, 1.95, 0.72, 11.5, False, COLORS["muted"])
        if idx < 3:
            add_arrow(s, x + 2.65, 3.02, 0.43)
        x += 2.85
    add_text(s, "结论：先在存量社区形成可复制样板，再决定是否扩大公域投放。", 0.85, 5.35, 10.7, 0.45, 18, True, COLORS["burgundy"], font="Arial Unicode MS")

    # 4 Strategy positioning
    s = new_slide(4, "业务定位要收窄：自在家先做社区家庭安全与轻智能服务")
    rounded_card(s, 0.78, 1.86, 5.2, 3.9, COLORS["white"], COLORS["line"])
    add_text(s, "第一阶段不做", 1.12, 2.18, 2.1, 0.35, 15, True, COLORS["burgundy"])
    add_multi(s, ["重装修全屋智能", "高成本公域零售", "一次性硬件卖货", "缺少安装售后的低价竞争"], 1.16, 2.78, 3.9, 1.75, 14, COLORS["muted"], bullet=True)
    rounded_card(s, 6.5, 1.86, 5.2, 3.9, COLORS["green_light"], COLORS["green"])
    add_text(s, "第一阶段要做", 6.84, 2.18, 2.1, 0.35, 15, True, COLORS["green"])
    add_multi(s, ["家庭安防入门包", "老人儿童看护包", "智慧家庭轻改包", "社区家庭服务包"], 6.88, 2.78, 3.9, 1.75, 14, COLORS["charcoal"], bullet=True)
    add_text(s, "定位越窄，社区试点越容易成交、交付、复盘和复制。", 1.0, 6.13, 9.8, 0.45, 18, True, COLORS["burgundy"], font="Arial Unicode MS")

    # 5 User segments
    s = new_slide(5, "三类用户决定三套话术：不要用同一套卖法打所有家庭")
    segs = [
        ("存量社区家庭", "已接触太川社区设备，对门禁和物业入口有认知", "从门口安全和社区服务增购切入"),
        ("老人儿童家庭", "家属关注异常通知、紧急呼叫和出入提醒", "从看护安心和远程提醒切入"),
        ("新房旧改家庭", "需要低施工、短周期、能快速验收的轻改方案", "从少施工、快交付和场景联动切入"),
    ]
    for i, (h, d, k) in enumerate(segs):
        x = 0.85 + i * 3.85
        rounded_card(s, x, 1.95, 3.25, 3.9, COLORS["white"], COLORS["line"])
        add_text(s, f"0{i+1}", x + 0.28, 2.2, 0.6, 0.3, 11, True, COLORS["gold"], font="Aptos")
        add_text(s, h, x + 0.28, 2.62, 2.4, 0.36, 16, True, COLORS["burgundy"])
        add_text(s, d, x + 0.28, 3.25, 2.55, 0.82, 11.5, False, COLORS["muted"])
        add_text(s, k, x + 0.28, 4.42, 2.5, 0.62, 12.5, True, COLORS["green"])

    # 6 Product matrix
    s = new_slide(6, "产品不按设备堆清单，而按家庭场景打包")
    data = [
        ("安防入门包", "门口陌生人 / 基础安全", "AI门铃、门磁、烟感/燃气/水浸、云提醒"),
        ("看护关怀包", "老人独居 / 儿童在家", "紧急呼叫、出入提醒、活动感知、家属通知"),
        ("轻改联动包", "旧改 / 新房小改", "中控屏、照明、窗帘、空调/暖通联动"),
        ("社区服务包", "物业服务 / 家庭增购", "报修、通知、访客、运维、增购入口"),
    ]
    x_positions = [0.78, 3.75, 6.72, 9.69]
    for idx, (h, scene, content) in enumerate(data):
        rounded_card(s, x_positions[idx], 1.9, 2.58, 4.08, COLORS["white"], COLORS["line"])
        tag(s, f"PACK {idx+1}", x_positions[idx] + 0.25, 2.15, COLORS["burgundy"] if idx == 0 else COLORS["green"])
        add_text(s, h, x_positions[idx] + 0.25, 2.72, 1.95, 0.34, 15.5, True, COLORS["charcoal"])
        add_text(s, scene, x_positions[idx] + 0.25, 3.28, 1.95, 0.42, 10.5, True, COLORS["gold"])
        add_text(s, content, x_positions[idx] + 0.25, 4.0, 1.95, 0.9, 10.8, False, COLORS["muted"])

    # 7 Channel priority
    s = new_slide(7, "渠道优先级：先社区和物业，再服务商，最后才是公域")
    channels = ["已交付社区/物业", "本地安装服务商", "小程序/私域商城", "电商旗舰店", "公域内容投放"]
    for i, ch in enumerate(channels):
        y = 1.85 + i * 0.82
        width = 9.2 - i * 1.05
        bar = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(y), Inches(width), Inches(0.5))
        bar.fill.solid()
        bar.fill.fore_color.rgb = [COLORS["burgundy"], COLORS["green"], COLORS["gold"], rgb("BFB6A6"), rgb("D8D1C6")][i]
        bar.line.fill.background()
        add_text(s, f"{i+1}. {ch}", 1.05, y + 0.12, width - 0.35, 0.22, 12.5, True, COLORS["white"] if i < 3 else COLORS["charcoal"])
    rounded_card(s, 10.25, 2.05, 2.05, 2.85, COLORS["ivory"], COLORS["line"])
    add_text(s, "判断", 10.55, 2.35, 0.8, 0.25, 10, True, COLORS["gold"], font="Aptos")
    add_text(s, "太川的优势不是从零买流量，而是把已有社区信任转成家庭订单。", 10.55, 2.78, 1.45, 1.15, 13.5, True, COLORS["burgundy"], font="Arial Unicode MS")

    # 8 Operating loop
    s = new_slide(8, "运营闭环必须跑通：触达、成交、安装、售后、续费不能断")
    steps = [
        ("社区筛选", "准入评估"),
        ("物业共识", "联合背书"),
        ("现场体验", "样板展示"),
        ("需求问诊", "套餐匹配"),
        ("小程序下单", "订单留痕"),
        ("预约安装", "上门前确认"),
        ("交付培训", "绑定与测试"),
        ("售后续费", "工单和复购"),
    ]
    for idx, (h, b) in enumerate(steps):
        x = 0.8 + (idx % 4) * 3.0
        y = 1.9 + (idx // 4) * 1.55
        rounded_card(s, x, y, 2.45, 0.95, COLORS["white"], COLORS["line"])
        add_text(s, f"{idx+1:02d}", x + 0.18, y + 0.18, 0.42, 0.22, 8.5, True, COLORS["gold"], font="Aptos")
        add_text(s, h, x + 0.65, y + 0.16, 1.55, 0.25, 13, True, COLORS["burgundy"])
        add_text(s, b, x + 0.65, y + 0.52, 1.45, 0.22, 9.5, False, COLORS["muted"])
    add_text(s, "如果只做销售，不做安装与售后闭环，C 端会退化成低毛利硬件零售。", 1.0, 5.55, 10.3, 0.42, 17.5, True, COLORS["burgundy"], font="Arial Unicode MS")

    # 9 Organization
    s = new_slide(9, "组织分工要按闭环设置，而不是按硬件销售设置")
    roles = [
        ("C端运营负责人", "目标、节奏、数据、跨部门协调"),
        ("社区运营", "社区名单、物业沟通、活动组织"),
        ("销售顾问", "需求问诊、套餐推荐、下单转化"),
        ("安装服务商", "勘测、安装、调试、用户培训"),
        ("售后客服", "工单接收、分派、跟进、回访"),
        ("平台运营", "小程序、云服务、续费、数据看板"),
    ]
    for i, (h, b) in enumerate(roles):
        x = 0.85 + (i % 3) * 3.85
        y = 1.9 + (i // 3) * 1.65
        rounded_card(s, x, y, 3.25, 1.13, COLORS["white"], COLORS["line"])
        add_text(s, h, x + 0.24, y + 0.18, 2.4, 0.25, 13.2, True, COLORS["burgundy"])
        add_text(s, b, x + 0.24, y + 0.56, 2.55, 0.32, 10.2, False, COLORS["muted"])
    add_text(s, "关键管理动作：每个订单必须有责任人、状态、SLA 和关闭记录。", 1.05, 5.65, 9.8, 0.42, 17.5, True, COLORS["green"], font="Arial Unicode MS")

    # 10 Roadmap
    s = new_slide(10, "12 个月路线：先验证模型，再复制城市网络")
    phases = [
        ("0-90天", "试点验证", "10个存量社区、3个套装、安装SOP、售后SLA、小程序闭环"),
        ("90-180天", "网络成型", "城市安装服务商、首批转化数据、客单价和退款率复盘"),
        ("180-365天", "规模复制", "重点城市扩张、云服务续费、家庭复购、物业联合运营"),
    ]
    for i, (time, h, b) in enumerate(phases):
        x = 0.9 + i * 3.95
        rounded_card(s, x, 2.05, 3.25, 3.25, COLORS["white"], COLORS["line"])
        add_text(s, time, x + 0.28, 2.35, 1.35, 0.28, 12, True, COLORS["gold"], font="Aptos")
        add_text(s, h, x + 0.28, 2.82, 2.0, 0.35, 17, True, COLORS["burgundy"])
        add_text(s, b, x + 0.28, 3.45, 2.45, 0.95, 11.5, False, COLORS["muted"])
    add_text(s, "阶段门槛：每一阶段都必须以真实社区数据通过复盘后再扩大投入。", 1.0, 5.95, 10.2, 0.42, 17, True, COLORS["burgundy"], font="Arial Unicode MS")

    # 11 KPI dashboard
    s = new_slide(11, "看板只盯一条漏斗：从社区触达到续费复购")
    kpis = [
        ("触达", "社区触达率"),
        ("线索", "线索转化率"),
        ("成交", "套装客单价"),
        ("履约", "安装履约时长"),
        ("质量", "售后工单率"),
        ("续费", "云服务开通率"),
        ("复购", "年度续费率 / 家庭复购率"),
        ("风险", "投诉率 / 退款率"),
    ]
    for i, (h, b) in enumerate(kpis):
        x = 0.85 + (i % 4) * 3.0
        y = 1.85 + (i // 4) * 1.45
        rounded_card(s, x, y, 2.45, 0.95, COLORS["ivory"] if i < 4 else COLORS["white"], COLORS["line"])
        add_text(s, h, x + 0.2, y + 0.15, 0.9, 0.24, 13, True, COLORS["burgundy"])
        add_text(s, b, x + 0.2, y + 0.52, 1.8, 0.22, 9.5, False, COLORS["muted"])
    add_text(s, "日报看执行，周报看漏斗，月报看模型是否值得复制。", 1.0, 5.35, 10.2, 0.5, 18, True, COLORS["green"], font="Arial Unicode MS")

    # 12 Decisions
    s = prs.slides.add_slide(blank)
    s.shapes.add_picture(str(ASSET), 0, 0, width=W, height=H)
    ov = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    ov.fill.solid()
    ov.fill.fore_color.rgb = COLORS["burgundy_dark"]
    ov.fill.transparency = 12
    ov.line.fill.background()
    add_text(s, "本次需要拍板的三件事", 0.82, 0.9, 5.8, 0.62, 28, True, COLORS["white"], font="Arial Unicode MS")
    decisions = [
        ("试点范围", "确认首批城市与10个存量社区名单"),
        ("产品与价格", "确认3套标准产品包、安装费与云服务权益"),
        ("组织资源", "确认C端负责人、服务商政策和数据看板责任"),
    ]
    for i, (h, b) in enumerate(decisions):
        rounded_card(s, 0.88 + i * 4.05, 4.7, 3.25, 1.35, COLORS["white"], COLORS["line"])
        add_text(s, h, 1.13 + i * 4.05, 4.98, 1.8, 0.3, 16, True, COLORS["burgundy"])
        add_text(s, b, 1.13 + i * 4.05, 5.42, 2.35, 0.36, 10.5, False, COLORS["muted"])
    add_text(s, "建议：批准 90 天试点，以真实成交、履约和续费数据决定下一阶段扩张。", 0.88, 6.55, 9.6, 0.36, 15.5, True, COLORS["ivory"], font="Arial Unicode MS")

    return prs


def write_notes():
    notes = """# 太川 C 端业务汇报口播提纲

## 01 封面
今天汇报的重点不是再讲一遍长报告，而是把 C 端业务压成一条可执行路径：从社区入口进入家庭场景，再通过安装、售后和云服务形成持续收入。

## 02 核心判断
太川不适合一上来就和大众智能家居品牌打公域零售。更好的路径是用已有社区、物业和设备基础，先做家庭安全和轻智能服务的二次转化。

## 03 为什么现在做
C 端的机会来自四个连续资产：B 端交付、家庭安全需求、本地安装服务、云端续费。如果这四个环节能连起来，C 端就不是一次性卖硬件。

## 04 业务定位
第一阶段必须收窄边界。先不做重装修和全屋大包，而是围绕家庭安防、老人儿童看护、轻改联动和社区服务四类场景做标准包。

## 05 用户分层
三类家庭的购买理由不一样。存量社区买的是门口和社区信任，老人儿童家庭买的是异常通知和安心，新房旧改家庭买的是少施工、快交付。

## 06 产品包
产品包不能按设备堆料，要按家庭场景解决问题。每个包都必须同时包含硬件、安装、云服务和售后权益。

## 07 渠道优先级
先打物业和已交付社区，再扩服务商和私域商城。公域内容可以做品牌露出，但不应成为第一阶段的主成交渠道。

## 08 运营闭环
从社区筛选到售后续费，每一步都要有状态和负责人。任何跳过安装、培训、售后的成交，都会把 C 端业务拉回低毛利硬件零售。

## 09 组织分工
组织不能只配销售。C 端负责人、社区运营、销售顾问、安装服务商、售后客服、平台运营要各自对闭环里的一个环节负责。

## 10 十二个月路线
前 90 天只验证模型，中间 90 天验证城市服务网络，后 6 个月再决定重点城市复制。每一阶段都要以数据通过作为扩张条件。

## 11 数据看板
看板只盯一条漏斗：触达、线索、成交、履约、质量、续费、复购、风险。日报看执行，周报看漏斗，月报判断能不能复制。

## 12 决策事项
本次建议拍板三件事：首批社区名单、标准产品包与价格权益、C 端组织和服务商资源。建议先批准 90 天试点。
"""
    NOTES_PATH.write_text(notes, encoding="utf-8")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs = make_prs()
    prs.core_properties.title = "太川C端业务汇报"
    prs.core_properties.subject = "C端解决方案与运营执行路径"
    prs.core_properties.author = "PAISHU"
    prs.save(PPTX_PATH)
    write_notes()
    print(PPTX_PATH)
    print(NOTES_PATH)


if __name__ == "__main__":
    main()
