from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


FONTS = [
    "PingFang SC",
    "Hiragino Sans GB",
    "Alibaba PuHuiTi 3.0",
    "Arial Unicode MS",
    "Heiti SC",
    "Apple LiGothic",
]


def apply_font(run, font_name):
    run.font.name = font_name
    run.font.size = Pt(16)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font_name)


doc = Document()
for font_name in FONTS:
    p = doc.add_paragraph()
    r = p.add_run(f"{font_name}: 中文字体渲染测试 / 海选评分模型 / AI Agent Buddy")
    apply_font(r, font_name)
doc.save("缓存/临时渲染/2026-08-11_超级智能体大赛海选方案评分更新/font_probe.docx")
