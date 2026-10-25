from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = Path(__file__).with_name("第01期-增长不是流量问题-播客稿.docx")
FONT = "Hiragino Sans GB"
BLUE = RGBColor(46, 116, 181)
DARK = RGBColor(31, 77, 120)
INK = RGBColor(35, 35, 35)
MUTED = RGBColor(96, 96, 96)


def font(run, size, bold=False, color=INK):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color


def body_paragraph(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25
    if bold_lead and text.startswith(bold_lead):
        font(p.add_run(bold_lead), 11, True)
        font(p.add_run(text[len(bold_lead):]), 11)
    else:
        font(p.add_run(text), 11)
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    font(p.add_run(text), 16 if level == 1 else 13, True, BLUE if level == 1 else DARK)
    return p


def dialogue(doc, speaker, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_together = True
    font(p.add_run(f"{speaker}："), 11, True, DARK)
    font(p.add_run(text), 11)
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_together = True
    font(p.add_run(text), 11)
    return p


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin = Inches(1)
section.right_margin = Inches(1)
section.header_distance = Inches(0.492)
section.footer_distance = Inches(0.492)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = FONT
normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.25

header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
font(header.add_run("从能力到增长系统｜20 期播客"), 9, False, MUTED)
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
font(footer.add_run("个人品牌、精准获客与 AI 协同实战"), 9, False, MUTED)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(32)
p.paragraph_format.space_after = Pt(6)
font(p.add_run("从能力到增长系统"), 24, True, DARK)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(18)
font(p.add_run("个人品牌、精准获客与 AI 协同实战播客"), 12, False, MUTED)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(26)
font(p.add_run("第 01 期｜增长不是流量问题：先找链路断点"), 16, True, BLUE)

body_paragraph(doc, "节目形式：双人对谈", "节目形式：")
body_paragraph(doc, "角色：主持人 × 增长顾问", "角色：")

heading(doc, "开场")
dialogue(doc, "主持人", "很多人做内容一旦播放不好，第一反应就是：是不是平台不给流量？是不是账号废了？是不是得去投钱？")
dialogue(doc, "增长顾问", "这很常见。但如果一上来就追流量，往往会把真正的问题越放越大。增长不是一条内容的输赢，而是一条链路有没有断点。")
dialogue(doc, "主持人", "也就是说，播放低只是表面症状？")
dialogue(doc, "增长顾问", "对。内容增长里，最常见的失败大致有四种。")

heading(doc, "主体对谈")
heading(doc, "四种看似相同、实则不同的增长问题", 2)
dialogue(doc, "增长顾问", "第一种，内容长期没有流量，问题可能不是“发得不够”，而是内容本身不成立：选题不够具体、开头抓不住人、结构太散，或者表达场景不对。")
dialogue(doc, "增长顾问", "第二种，有流量但没有线索。这个时候，问题通常不在内容，而在定位、主页、产品表达和联系路径。大家看完了，却不知道你是谁、服务谁、怎么找到你。")
dialogue(doc, "增长顾问", "第三种，有人来咨询，但都不精准。原因往往是人群定义太泛，内容没有筛选出真正处在关键阶段、愿意行动的客户。")
dialogue(doc, "增长顾问", "第四种，人群很准，却迟迟不成交。那就该检查信任：你有没有案例、过程、判断、边界和真实的交付能力证明？")
dialogue(doc, "主持人", "听起来，同样是“没结果”，背后可能是完全不同的问题。")
dialogue(doc, "增长顾问", "所以不能用同一种药。内容不行时加预算，只会放大无效内容；人群不准时猛发，只会带来更多低质量沟通；信任不足时不停讲知识，也可能让客户觉得：你会讲，但不一定会做。")

heading(doc, "把增长拆成两段", 2)
dialogue(doc, "主持人", "那我们怎么判断，自己到底卡在哪？")
dialogue(doc, "增长顾问", "先把增长拆成两段。第一段是触达，可以把它理解成：内容供给 × 第一轮启动 × 推荐放大 × 付费助推。它不是精确的统计公式，而是一种诊断方式。只要其中一个环节长期接近零，结果就会被短板拖住。")
dialogue(doc, "增长顾问", "第二段是从播放走到线索：触达结果 × 主页理解度 × 联系便利度 × 客户匹配度 × 首次响应。播放只是中间产物。客户看完之后，有没有进入主页？能不能迅速理解你？有没有方便的联系入口？来的是否是目标客户？你是否及时回应？这些才决定内容能不能变成业务。")
dialogue(doc, "主持人", "所以，别再只问“为什么我没有播放”，而是要问“我的链路到底断在哪”。")
dialogue(doc, "增长顾问", "没错。")

heading(doc, "只修一个漏点", 2)
dialogue(doc, "增长顾问", "今天给大家一个非常简单的动作：在这六个环节里，只找一个最明显的漏点：内容供给、第一轮分发、推荐放大、主页承接、联系入口、首次沟通。")
dialogue(doc, "增长顾问", "不要六个一起改。你只需要回答三个问题：第一，这个环节最明显的症状是什么？第二，你有什么真实数据或客户反馈支持这个判断？第三，接下来七天，你只改哪一个动作？")
dialogue(doc, "主持人", "比如，一个人发现自己每天都在发，但没有稳定更新，那他这一周不该急着改产品，而该先解决内容供给。")
dialogue(doc, "增长顾问", "对。又比如，一个账号播放还可以，但主页没有说清楚服务对象，也没有明确下一步入口。那他最该做的，是改主页承接，而不是继续追更高播放。")
dialogue(doc, "增长顾问", "增长最怕的，就是同时改定位、内容、投放和产品。这样即使结果有变化，你也不知道到底是哪一个动作起了作用。")

heading(doc, "收尾")
dialogue(doc, "主持人", "最后，请你用一句话送给今天还在焦虑流量的人。")
dialogue(doc, "增长顾问", "别急着放大流量，先找到漏水的那一环。增长不是一条内容的输赢，而是一条链路能不能被你持续跑通。")

heading(doc, "本期行动清单")
bullet(doc, "在六个增长环节中，只圈出当前最明显的一个漏点。")
bullet(doc, "写下支持判断的一条真实数据或客户反馈。")
bullet(doc, "为这个漏点设定一个七天内能完成的改动。")
bullet(doc, "七天后复盘：问题是否改善，再决定是否进入下一环。")

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(16)
p.paragraph_format.space_after = Pt(0)
font(p.add_run("下一期预告：六环节漏点诊断——一次只修一个问题。"), 10, True, MUTED)

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
