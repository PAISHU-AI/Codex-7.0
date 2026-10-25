from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

fonts = ['Arial Unicode MS', 'PingFang SC', 'Source Han Sans CN', '思源黑体 CN Bold', 'Songti SC', 'STHeiti', 'Hiragino Sans GB', 'Heiti SC']
d = Document()
for f in fonts:
    p = d.add_paragraph()
    r = p.add_run(f'{f}: 企业AI中枢建设方案，验证中文字体。')
    r.font.name = f
    r.font.size = Pt(18)
    rp = r._element.get_or_add_rPr()
    for key in ('eastAsia','ascii','hAnsi','cs'):
        rp.rFonts.set(qn(f'w:{key}'), f)
d.save('缓存/企业AI中枢意见报告-v1.0/font-test.docx')
