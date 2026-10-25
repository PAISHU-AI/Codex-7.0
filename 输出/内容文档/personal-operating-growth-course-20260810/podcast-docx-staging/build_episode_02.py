from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = Path("/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/内容成品/从能力到增长系统播客/第02期-六环节漏点诊断-播客稿.docx")
FONT = "Source Han Sans CN"
BLUE = RGBColor(46, 116, 181)
DARK = RGBColor(31, 77, 120)
INK = RGBColor(35, 35, 35)
MUTED = RGBColor(96, 96, 96)
EFFECTIVE = re.compile(r"[\u4e00-\u9fffA-Za-z0-9]")


DIALOGUE = [
    ("林见山", "上一期我们说，增长不是只看流量，要找链路断点。但真到自己的账号上，怎么判断究竟哪一环先出了问题？"),
    ("周知衡", "先别从结果倒推原因。没有线索、没有成交，不等于需要立即更多流量。我们可以把链路按顺序放在桌面上：内容供给，第一轮分发，推荐放大，主页承接，联系入口，首次沟通。"),
    ("林见山", "这六环节听起来很直白。是不是每天都要把每一环都优化一遍？"),
    ("周知衡", "相反，一次只修一个问题。因为同时改选题、主页、沟通话术，结果变了，你也不知道哪个动作有效。诊断不是待办清单，而是先找到让人离开的地方。"),
    ("林见山", "那这个第一漏点，怎么找？"),
    ("周知衡", "每次只问三个问题。第一，现在最明显的症状是什么？第二，有什么数据或客户反馈支持判断？第三，接下来七天，只改哪一件事？三个问题都能回答，才不会被情绪和猜测带跑。"),
    ("林见山", "我们先从内容供给讲。很多人说自己没有稳定播放，是不是就是这一环的问题？"),
    ("周知衡", "如果发布本身不稳定，一周中断很多次，这个症状就指向供给。记下发布条数，再看是不是卡在选题、结构或制作时间。七天内只试一个方法，比如固定一次集中整理和录制。"),
    ("林见山", "如果内容发出去了，但新人几乎不从主页往下走呢？"),
    ("周知衡", "这时候不先改内容频率。先看主页承接：对方能不能看懂你是谁，服务谁，解决什么问题，为什么值得了解，以及怎么开始沟通。主页是内容链路里的转化页，不是头衔和句号的陈列架。"),
    ("林见山", "那联系入口和首次沟通，又该怎么看？"),
    ("周知衡", "联系入口看客户需不需要猜下一步。首次沟通看你能不能及时回应，并从对方关心的主题开始。但顾问式成交脚本，课件仍标注为待补充。所以今天不编话术，只记录摩擦和反馈。"),
    ("林见山", "还有一个常见情况：来咨询的人不少，但总是不太匹配。"),
    ("周知衡", "这就要看内容是不是把人群讲得太宽，或者承诺泛化。客户匹配度不是看咨询人数，而要回到阶段、问题和行动意愿。不用改完定位，只拿一条内容看看：它在对处境中的人说话。"),
    ("林见山", "所以这期最后的行动，就是别急着追全链路的完美。"),
    ("周知衡", "对。今天选一个环节，写下一个症状，找一条证据，然后定一个七天动作。七天后先看这一环有没有改善，再决定要不要进入下一个漏点。增长不是比谁改得最多，而是比谁能把变化变成可复盘的经验。"),
]


def effective_characters(items):
    return sum(len(EFFECTIVE.findall(text)) for _, text in items)


def set_font(run, size, bold=False, color=INK):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color


def add_text(doc, text, size=11, bold_lead=None, color=INK, after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.25
    if bold_lead and text.startswith(bold_lead):
        set_font(p.add_run(bold_lead), size, True, DARK)
        set_font(p.add_run(text[len(bold_lead):]), size, False, color)
    else:
        set_font(p.add_run(text), size, False, color)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18 if level == 1 else 14)
    p.paragraph_format.space_after = Pt(10 if level == 1 else 7)
    p.paragraph_format.keep_with_next = True
    set_font(p.add_run(text), 16 if level == 1 else 13, True, BLUE if level == 1 else DARK)
    return p


def add_dialogue(doc, speaker, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_together = True
    set_font(p.add_run(f"{speaker}："), 11, True, DARK)
    set_font(p.add_run(text), 11)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_together = True
    set_font(p.add_run(text), 11)
    return p


count = effective_characters(DIALOGUE)
if count != 750:
    raise RuntimeError(f"口播有效字符数必须为 750，当前为 {count}")

doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.87)
section.bottom_margin = Inches(0.87)
section.left_margin = Inches(0.87)
section.right_margin = Inches(0.87)
section.header_distance = Inches(0.492)
section.footer_distance = Inches(0.492)

normal = doc.styles["Normal"]
normal.font.name = FONT
normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.25

header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
set_font(header.add_run("从能力到增长系统｜20 期播客"), 9, False, MUTED)
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_font(footer.add_run("Copyright © 2026 by PAISHU. All rights reserved."), 8, False, MUTED)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(22)
p.paragraph_format.space_after = Pt(4)
set_font(p.add_run("从能力到增长系统"), 24, True, DARK)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(14)
set_font(p.add_run("个人品牌、精准获客与 AI 协同实战播客"), 12, False, MUTED)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(22)
set_font(p.add_run("第 02 期｜六环节漏点诊断：一次只修一个问题"), 16, True, BLUE)

add_text(doc, "节目形式：双人对谈", bold_lead="节目形式：")
add_text(doc, "可出镜角色：主持人林见山 × 增长系统顾问周知衡", bold_lead="可出镜角色：")
add_text(doc, "口播字数：750｜预计时长：约 5 分钟", bold_lead="口播字数：")

add_heading(doc, "开场")
for speaker, text in DIALOGUE[:5]:
    add_dialogue(doc, speaker, text)

doc.add_page_break()
spacer = doc.add_paragraph()
spacer.paragraph_format.space_after = Pt(36)
set_font(spacer.add_run(" "), 1)
add_heading(doc, "主体对谈")
add_heading(doc, "先用证据圈出第一个漏点", 2)
for speaker, text in DIALOGUE[5:10]:
    add_dialogue(doc, speaker, text)

add_heading(doc, "不同环节，不用同一种改法", 2)
for speaker, text in DIALOGUE[10:14]:
    add_dialogue(doc, speaker, text)

add_heading(doc, "收尾")
for speaker, text in DIALOGUE[14:]:
    add_dialogue(doc, speaker, text)

add_heading(doc, "可执行行动清单")
add_bullet(doc, "在内容供给、第一轮分发、推荐放大、主页承接、联系入口、首次沟通中，只圈定一个最明显的漏点。")
add_bullet(doc, "为这个漏点写下一条已观察到的数据或客户反馈。")
add_bullet(doc, "设定一个七天内只改一件事的小操作，不同时大改其他环节。")
add_bullet(doc, "七天后复盘变化，再决定是否进入下一个漏点。")

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(14)
p.paragraph_format.space_after = Pt(0)
set_font(p.add_run("下一期预告：精准客户——身份之外的阶段、问题与行动意愿。"), 10, True, MUTED)

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(f"{OUT}\n有效字符数={count}")
