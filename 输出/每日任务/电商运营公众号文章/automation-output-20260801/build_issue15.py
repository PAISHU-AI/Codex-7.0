from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt as PptPt
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.shapes import MSO_SHAPE
from docx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement

OUT = Path(__file__).parent
TITLE = "第15篇｜一条改动要不要留下：运营规则的去留复核"
SUBTITLE = "电商运营课程 · 第15节"
SECTIONS = [
    ("把改动当成候选，不要当成结论", [
        "当你打开上周的变更单，里面往往已经躺着不少“已调整”：详情页补了一句解释，客服话术删了一段，内容选题换了入口，某个 SKU 的推荐顺序也动过。它们做完以后，很容易被顺手写进 SOP，或者在下一次碰到相似问题时被人照搬。麻烦通常不在改得快，而在于那条改动从此失去来处：为什么改、在什么条件下改、准备解决哪个问题，慢慢没人说得清。",
        "变更单的价值，是把一次动作留下来供复核；长期规则的价值，是让后来的人在相同条件下少走弯路。这是两件事。前者可以来自一个待验证的判断，后者必须能说清触发信号、适用范围、证据、责任人和下一次复核。把两者混在一起，运营系统就会不断积累看似勤奋、实际难以执行的条目。",
        "本期只处理一个决策：一条已经执行过的改动，复核后到底该沉淀、暂存，还是撤回。不是为了替团队多写一份规则，而是为了让每一次改动都有合适的去处。"
    ]),
    ("先问：它解决的是重复问题，还是一次性噪声", [
        "复核时不必先看这条改动写得漂不漂亮，先回到它出现的现场。它对应的是哪一个触点：商品页、内容入口、客服答复、履约节点，还是某个 SKU 的呈现？触发它的信号是什么？如果把触点和信号都找不回来，这条记录还不具备升级资格，只能留在待核对清单。",
        "重复出现，不等于“同类词出现过两次”。要看是否是同一个经营问题在相近条件下再次出现。比如一次咨询集中在规格理解上，可能来自页面表达；另一次也问规格，却发生在客服解释之后，原因可能已转成商品事实或库存状态。表面相同，责任域不同，不能共用一条规则。",
        "这里的最低要求很朴素：记录原触点、问题对象、当时条件和动作版本。没有这些，后面只能说“之前改过”，无法判断是否真的该再做一次。知识库里的实验卡也要求把基线、单一变化、时间窗、停止条件和观测分开；没有基线时，最多描述现状，不能把动作包装成稳定结论。"
    ]),
    ("能沉淀的规则，要有五个能被复查的字段", [
        "第一是触发条件。不是“用户不理解就优化页面”，而是把具体信号写出来：什么问题、在哪个触点、由谁发现、在什么时间窗内需要复看。第二是适用范围：针对哪个商品事实、页面版本、渠道角色或客服场景。范围不写，规则很容易从局部修复膨胀成全店习惯。",
        "第三是证据状态。目标、预测、教学推演、观测和已核验的实际结果不能混成一个结论。当前只有条件式观察，也可以留下规则候选，但要把它标成待验证，而不是写成“已经证明有效”。第四是责任归属：谁维护页面，谁更新话术，谁负责在下个周期看它是否仍适用。没有 owner 的规则，通常只会变成会议纪要。",
        "第五是复核与撤回条件。规则不是永久公告。它要写明什么时候再看、看到什么信号时暂停，以及被哪类新证据推翻时撤回。一次结果不直接升级成规律，至少要能回到适用场景、条件、证据和反例。这个字段存在，才让“沉淀”有出口，而不是把所有历史动作都保存为负担。"
    ]),
    ("三种去处，比一张“已完成”更有用", [
        "适合沉淀的，是条件稳定、对象明确、证据可回溯，并且下一次仍可能遇到的动作。它不必写成长篇 SOP，可以先是一张短规则卡：触发什么、做什么、由谁做、何时复核。把它连回商品事实卡、FAQ 或页面检查项，后续才找得到。",
        "适合暂存的，是方向合理但样本不足、同时改了多个变量，或者还无法排除别的原因的改动。暂存并不是否定。它表示这条动作还值得在相同条件下继续观察，但暂时不能要求所有人照做。此时把边界写清楚，比急着收录更重要。",
        "适合撤回或暂停的，常有四类：原来的前提已经消失；记录找不到对象和证据；执行后引入了额外的履约、售后或沟通损耗；新证据显示问题责任不在原触点。撤回也不要只划掉一句话，至少留下撤回日期、替代入口和复核理由，避免后来的人又把旧动作捡回来。",
        "【待补充本地案例/数据】"
    ]),
    ("把复核安排在动作之后，而不是问题爆发之后", [
        "很多团队的规则库之所以越积越厚，是因为复核只在问题再次爆发时才发生。更稳妥的做法，是在写变更单的同一刻，顺手填上复核时点和负责的人。到时间后只做一个小判断：保留、继续验证、暂停或撤回。它不需要开大会议，也不需要先给出结果解释。",
        "有一个边界要守住：当改动涉及价格、活动、平台能力、类目要求或用户数据时，不能把旧记录当作当前规则。平台、账号、类目、地区和时间都会影响适用性；没有当次核验，就只保留官方入口与待复核状态，不把它写成可直接执行的承诺。",
        "今天可以从最近一条变更单开始：给它补上“触发条件、证据状态、复核日、撤回条件”四格。补不出来的，不急着升为规则。先让它继续做一条被看得懂的记录。"
    ])
]

def make_html():
    parts = [f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{TITLE}</title></head><body style="margin:0;background:#eef4f6;color:#172a3a;font-family:'Noto Sans CJK SC','PingFang SC',sans-serif;line-height:1.92;word-break:break-word;"><main style="max-width:680px;margin:0 auto;background:#f8fbfc;padding:26px 18px 52px;box-sizing:border-box;"><header style="border-left:5px solid #e2763d;padding:16px 18px;background:#e4eef1;margin:0 0 22px;"><p style="margin:0 0 10px;font-size:13px;letter-spacing:.12em;color:#486879;">{SUBTITLE}</p><h1 style="margin:0;font-size:25px;line-height:1.3;letter-spacing:.01em;">{TITLE}</h1><p style="margin:13px 0 0;font-size:15px;color:#476273;">运营档案卡 · 把一次改动放回它该去的地方</p></header><aside style="margin:0 0 26px;padding:15px 16px;border:1px solid #bed2d8;background:#f1f7f8;font-size:15px;color:#244456;"><strong>本期判断：</strong>变更记录是复核素材，不是自动生效的长期规则；只有条件、范围、证据、责任与撤回路径都清楚的改动，才值得沉淀。</aside>''']
    for n, (heading, paragraphs) in enumerate(SECTIONS, 1):
        parts.append(f'<section style="margin:0 0 28px;"><p style="margin:0 0 7px;font-size:12px;letter-spacing:.12em;color:#c55f2a;">0{n} / 05</p><h2 style="margin:0 0 13px;font-size:19px;line-height:1.5;color:#17384a;">{heading}</h2>')
        for p in paragraphs:
            tag = 'aside' if p.startswith('【待补充') else 'p'
            style = 'margin:16px 0 0;padding:11px 13px;background:#fff5e9;border-left:3px solid #e2763d;color:#74431f;font-size:14px;' if tag == 'aside' else 'margin:0 0 16px;font-size:16px;'
            parts.append(f'<{tag} style="{style}">{p}</{tag}>')
        parts.append('</section>')
    parts.append('<footer style="margin-top:34px;padding-top:14px;border-top:1px solid #bdd1d7;font-size:12px;color:#5b7280;">PAISHU · 电商运营课程第15节</footer></main></body></html>')
    (OUT / '电商运营公众号文章_第15篇.html').write_text(''.join(parts), encoding='utf-8')
    # This non-delivery print spool preserves the locked visible text while supplying
    # the CSS paged-media directive Chrome needs for an A4 export. The public HTML
    # remains the inline-only WeChat reading/design source.
    print_html = (OUT / '电商运营公众号文章_第15篇.html').read_text(encoding='utf-8').replace(
        '</head>', '<style>@page { size: A4; margin: 0; } body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }</style></head>'
    )
    (OUT / '_print_source_issue15.html').write_text(print_html, encoding='utf-8')

def make_docx():
    doc = Document(); sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = Cm(2.1); sec.left_margin = sec.right_margin = Cm(2.1)
    normal = doc.styles['Normal']; normal.font.name = 'Hiragino Sans GB'; normal.font.size = Pt(10.8)
    normal._element.rPr.rFonts.set(qn('w:eastAsia'), 'Hiragino Sans GB')
    h = doc.add_heading(TITLE, 0); h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    doc.add_paragraph(SUBTITLE)
    p = doc.add_paragraph('本期判断：变更记录是复核素材，不是自动生效的长期规则；只有条件、范围、证据、责任与撤回路径都清楚的改动，才值得沉淀。'); p.runs[0].bold = True
    for heading, paragraphs in SECTIONS:
        doc.add_heading(heading, level=1)
        for text in paragraphs:
            p = doc.add_paragraph(text)
            if text.startswith('【待补充'): p.runs[0].font.color.rgb = RGBColor(180, 85, 35)
    footer = sec.footer.paragraphs[0]; footer.text = 'PAISHU · 电商运营课程第15节'; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.save(OUT / '电商运营公众号文章_第15篇.docx')

def add_text(slide, text, x, y, w, h, size, color, bold=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf=box.text_frame; tf.clear(); p=tf.paragraphs[0]; p.text=text; p.alignment=PP_ALIGN.LEFT
    for r in p.runs:
        r.font.name='Hiragino Sans GB'; r.font.size=PptPt(size); r.font.bold=bold; r.font.color.rgb=PptRGB(*color)
        rPr = r._r.get_or_add_rPr(); ea = OxmlElement('a:ea'); ea.set('typeface', 'Hiragino Sans GB'); rPr.append(ea)

def make_pptx():
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5); blank=prs.slide_layouts[6]
    slides=[
        (TITLE, '把一次改动放回它该去的地方', '封面'),
        ('本节目录', '01 候选与结论\n02 五个复查字段\n03 三种去处\n04 把复核排进动作', '目录'),
        ('规则不是变更单的默认终点', '变更记录：留给复核\n长期规则：留给重复场景\n两者之间，需要一次去留判断。', '章节'),
        ('先回到触发现场', '找回：触点、问题对象、当时条件、动作版本。\n找不回这些信息，先留在待核对清单。', '正文'),
        ('一张规则卡，至少有五格', '触发条件 / 适用范围 / 证据状态 / 责任归属 / 复核与撤回条件', '正文'),
        ('复核后的三种去处', '沉淀：条件稳定，证据可回溯。\n暂存：方向合理，尚待验证。\n撤回或暂停：前提消失、证据不足或被新证据推翻。', '正文'),
        ('不要把旧记录写成当前规则', '价格、活动、平台能力、类目要求和数据权限，都要按当次条件复核。', '正文'),
        ('从一条最近的变更单开始', '补上：触发条件、证据状态、复核日、撤回条件。\n补不出来的，先不升为规则。', '结束')]
    for i,(title,body,kind) in enumerate(slides,1):
        s=prs.slides.add_slide(blank); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=PptRGB(241,247,248)
        band=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,Inches(13.333),Inches(.18)); band.fill.solid(); band.fill.fore_color.rgb=PptRGB(226,118,61); band.line.fill.background()
        add_text(s, '电商运营课程 · 第15节', .62,.42,5,.3,11,(72,104,121), True)
        add_text(s,title,.62,1.05,8.7,1.1,30,(23,56,74),True)
        add_text(s,body,.68,2.45,9.2,2.8,21,(35,68,82))
        card=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.15), Inches(1.45), Inches(2.35), Inches(3.6)); card.fill.solid(); card.fill.fore_color.rgb=PptRGB(222,235,238); card.line.color.rgb=PptRGB(190,210,216)
        add_text(s,kind,10.45,2.02,1.8,.5,14,(197,95,42),True); add_text(s,'运营\n档案卡',10.45,2.72,1.5,1.2,23,(23,56,74),True)
        if i>1: add_text(s,f'{i:02d}',12.0,6.86,.6,.25,10,(72,104,121))
    prs.save(OUT / '电商运营公众号文章_第15篇.pptx')

def make_contract():
    c=json.loads((OUT/'contract-base.json').read_text())
    c['visual_direction'].update({'theme':'A24 培训课程 × A16 运营作战手册','scenario_engine':'规则去留复核','visual_skin':'运营档案卡：雾蓝台账、深青文字、陶橙色判断锚点','colors_background':'雾蓝白背景，深青正文，陶橙色动作锚点','main_visual_strategy':'原生可编辑规则卡与复核路径图','chart_skin':'可编辑五字段规则卡','design_source':{'path':str(OUT/'电商运营公众号文章_第15篇.html'),'role':'HTML设计源与公众号阅读版','validation':'375/430无横向滚动；Chrome A4打印源'}})
    c['cross_format_conversion']['design_source_artifact']['path']=str(OUT/'电商运营公众号文章_第15篇.html')
    c['cross_format_conversion']['design_source_artifact']['basic_render_check']=True
    c['typography_layout_specification']['font_policy']='Noto Sans CJK SC；CJK 完整字体要求，原生载体可编辑'
    c['pptx_visual_enrichment']['visual_asset_budget']['cover']='原生可编辑运营档案卡，不使用虚构店铺或平台截图'
    c['pptx_visual_enrichment']['realistic_style_policy']='无字、无品牌、无订单、无平台截图的原生规则卡视觉'
    c['pptx_visual_enrichment']['image_slot_policy']='封面右侧可编辑规则卡，左侧标题安全区'
    for page in c.get('pages',[]):
        page['title_text']='规则去留复核'; page['title_line_break_lock']=['规则去留复核']; page['visual_metaphor']='可追溯的规则去留卡'
    (OUT/'document_visual_design_contract.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')

make_html(); make_docx(); make_pptx(); make_contract()
