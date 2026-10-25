from __future__ import annotations

import hashlib, json, shutil
from pathlib import Path
from html import escape
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from pptx import Presentation
from pptx.util import Inches, Pt as PPTPt
from pptx.dml.color import RGBColor as PPTColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path.cwd() / "automation-output-20260731"
ROOT.mkdir(exist_ok=True)
TITLE = "第14篇｜触点改动别只写“去修改”：一张变更单要留下什么"
FONT = 'Hiragino Sans GB'
SECTIONS = [
("一条“去修改”，通常丢了三层信息", "把这一周的咨询分类、售后备注和页面改动记录放在一起看，最难处理的往往不是一条明确的问题，而是几句已经被标成“去修改”的备注。它们看起来像完成了分流：有人知道要改页面，有人知道客服需要同步。但下一位接手时仍要重新问一遍：改的是哪个位置，依据是什么，哪些条件已经确认，改完以后该回看什么。", "一条待办只说明有人准备动作；一条变更记录还要保留原问题、落点和复核入口。前者适合催办，后者才适合跨页面、客服和内容协作。第13篇把旧规则放回了相应清单，本期只处理下一步：让被分流的改动不再失去来路。"),
("变更单先锁原触点，再写改动", "“优化详情页”“补一段解释”都不是可复查的对象。先写触点：是商品页的规格说明、固定问答、客服答复、文章里的解释段，还是仍待确认的商品条件。触点写清，才知道用户会在哪个位置看到或听到这件事，也才知道同一内容是否已经在另一个位置存在。", "这一步不是把措辞做得更正式，而是避免同一句话被复制到不同位置后产生版本分叉。页面写了一个版本，客服答了另一个版本，通常不是执行不努力，而是改动一开始没有落到明确触点。"),
("条件不是备注，它决定哪些内容要同步", "咨询、售后记录或一次页面复核都可以触发检查；它们不自动构成可以对外写入的事实。变更单需要把“为什么今天要看它”和“什么已经确认”拆开。反复被追问，只能说明解释值得检查；规格、适用范围、交付或服务条件已经确认，才可以进入页面文案或固定答复。", "条件一变，影响范围也会变。若它只影响一个局部解释，不必把所有触点一起翻新；若它改变了选择、承诺或服务口径，就要标出待同步对象。缺少确认时，动作不是补一句更好听的话，而是退回商品条件清单。"),
("六项最小记录，够下一位运营者复查", "一张最小变更单只保留六项：触点、触发信号、已确认条件、本轮改动、确认/执行/复核责任、复核时点与待同步项。触点回答“改在哪里”；触发信号回答“为什么现在看”；已确认条件把可写事实和待判断内容分开；本轮改动限定这一次真正改了什么。", "责任不必等同于岗位名称。谁能确认事实，谁把内容落到触点，谁在改后回看，三种责任可以由同一人承担，也可能分开。把它们写开，遇到争议时才不会把“没确认”误看成“没执行”。复核时点则让这张单停在一个能被再次打开的位置，而不是停在“已完成”。"),
("证据要能回到来源，不要把聊天搬进表格", "本期不需要虚构店铺案例来演示证据。最小证据可以是受控的页面版本、商品事实卡、服务说明，或脱敏后的问题分类。记录重点是它来自哪里、适用于什么对象和时间，而不是把原始聊天、联系方式或零散情绪搬进表格。", "【待补充本地案例/数据】当没有来源的内容只能保留为观察项。平台规则、价格和售后承诺尤其不能因为在一次讨论里被提到，就被写成固定结论；真实执行时仍要按当日适用的官方入口与业务条件复核。"),
("什么时候先不建跨触点变更单", "变更单不是越多越好。只影响单一位置、尚未确认原因、没有待同步对象的事项，先留在待判断清单更合适。比如某个问题只出现一次，且还分不清是商品条件、表达还是履约造成的，就没有必要立刻创建跨触点动作。", "这也是它的代价：一张单会带来确认、同步和复核成本。只有改动已经有明确触点，且可能影响其他解释、选择或承诺时，才值得把它升级为可协作记录。否则会制造看似完整、其实没有证据的伪版本。"),
("复核时点，让改动有机会被纠正", "改完并不等于规则成立。复核时点不需要承诺某个结果，只要约定回看什么：页面版本是否已同步，客服是否仍需补充解释，商品条件是否补齐，或记录能否区分触点和订单。数据少时，结论只能写成待验证方向；多处同时改动时，也不要把后来的变化归因给其中一句文案。", "从本周已分流的清单里挑一条最小改动。先补齐触点、已确认条件和复核时点；如果条件仍然填不出来，就把它退回商品条件清单。把“去修改”改成一条有边界的变更记录，下一轮复盘就不用从猜测开始。"),
]

NAVY, BLUE, ORANGE, PALE, INK = "#163A5F", "#2E6A8E", "#D9873D", "#F4F8FA", "#1C2935"

def html_file(print_css=False):
    blocks=[]
    blocks.append(f'<header style="background:{NAVY};color:#fff;padding:28px 24px;border-radius:18px;margin:0 0 22px;"><p style="margin:0 0 9px;font:700 12px/1.4 Arial;letter-spacing:.12em;color:#F3B36B;">ECOMMERCE OPERATIONS / 014</p><h1 style="margin:0;font:700 28px/1.35 {FONT},sans-serif;">{escape(TITLE)}</h1></header>')
    blocks.append(f'<aside style="margin:0 0 22px;padding:18px 18px 16px;border-left:4px solid {ORANGE};background:#fff;box-sizing:border-box;"><p style="margin:0 0 8px;font:700 12px/1.4 Arial;color:{BLUE};letter-spacing:.1em;">本期判断</p><p style="margin:0;font:16px/1.92 Noto Sans CJK SC,sans-serif;color:{INK};">变更单的作用，是让一次改动能回到原触点、被影响的条件和下一次复核，而不是留下一个没有对象的待办。</p></aside>')
    for i,(head,p1,p2) in enumerate(SECTIONS,1):
        blocks.append(f'<section style="margin:0 0 18px;padding:20px 18px;background:#fff;border:1px solid #D9E5EB;border-radius:14px;box-sizing:border-box;"><p style="margin:0 0 8px;font:700 12px/1.4 Arial;color:{ORANGE};letter-spacing:.1em;">{i:02d} / 变更记录</p><h2 style="margin:0 0 12px;font:700 20px/1.45 Noto Sans CJK SC,sans-serif;color:{NAVY};">{escape(head)}</h2><p style="margin:0 0 12px;font:16px/1.92 Noto Sans CJK SC,sans-serif;color:{INK};">{escape(p1)}</p><p style="margin:0;font:16px/1.92 Noto Sans CJK SC,sans-serif;color:{INK};">{escape(p2)}</p></section>')
    print_style = '<style>@page{size:A4;margin:0} body{background:#E7F0F4!important} article{max-width:none!important;padding:21mm!important}</style>' if print_css else ''
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+print_style+'</head><body style="margin:0;background:#E7F0F4;"><article style="max-width:720px;margin:0 auto;padding:28px 20px 48px;box-sizing:border-box;font-family:'+FONT+',sans-serif;">'+''.join(blocks)+f'<footer style="margin-top:24px;font:12px/1.6 Arial;color:{BLUE};">PAISHU · 电商运营课程系列</footer></article></body></html>'

def docx_file():
    d=Document(); sec=d.sections[0]; sec.page_width=Cm(21); sec.page_height=Cm(29.7); sec.top_margin=Cm(2.1); sec.bottom_margin=Cm(2.1); sec.left_margin=Cm(2.1); sec.right_margin=Cm(2.1)
    styles=d.styles; styles['Normal'].font.name=FONT; styles['Normal'].font.size=Pt(10.8)
    title=d.add_paragraph(); title.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=title.add_run(TITLE); r.bold=True; r.font.size=Pt(21); r.font.color.rgb=RGBColor(22,58,95)
    sub=d.add_paragraph('ECOMMERCE OPERATIONS / 014'); sub.alignment=WD_ALIGN_PARAGRAPH.CENTER; sub.runs[0].font.size=Pt(9); sub.runs[0].font.color.rgb=RGBColor(217,135,61)
    lead=d.add_paragraph('本期判断：变更单的作用，是让一次改动能回到原触点、被影响的条件和下一次复核，而不是留下一个没有对象的待办。'); lead.runs[0].bold=True
    for head,p1,p2 in SECTIONS:
        h=d.add_paragraph(); h.style='Heading 1'; rr=h.add_run(head); rr.font.name=FONT; rr.font.size=Pt(15); rr.font.color.rgb=RGBColor(22,58,95)
        for text in (p1,p2):
            p=d.add_paragraph(text); p.paragraph_format.line_spacing=1.65; p.paragraph_format.space_after=Pt(8)
    footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT; footer.add_run('Copyright © 2026 by PAISHU. All rights reserved.')
    d.save(ROOT/'电商运营公众号文章_第14篇.docx')

def add_text(slide, text, x,y,w,h,size=24,color=(22,58,95),bold=False):
    box=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf=box.text_frame; tf.clear(); p=tf.paragraphs[0]; p.alignment=PP_ALIGN.LEFT; r=p.add_run(); r.text=text; r.font.name=FONT; r.font.size=PPTPt(size); r.font.bold=bold; r.font.color.rgb=PPTColor(*color); return box
def pptx_file():
    p=Presentation(); p.slide_width=Inches(13.333); p.slide_height=Inches(7.5); blank=p.slide_layouts[6]
    plans=[('封面',TITLE,'一张变更单，留下触点、条件与下一次复核'),('目录','本期路径','01 原触点\n02 条件与同步\n03 六项最小记录\n04 复核边界'),('章节','从“去修改”到可复核变更','把动作词换成可被下一位运营者打开的记录。')]
    for section,head,body in plans:
        s=p.slides.add_slide(blank); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=PPTColor(244,248,250); add_text(s,'电商运营课程 / 第14篇',0.7,0.35,4,0.3,10,(46,106,142),True); add_text(s,head,0.7,1.25,6.35,2.45,34,(22,58,95),True); add_text(s,body,0.72,4.15,5.8,1.25,20,(28,41,53)); sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(8.3),Inches(1.1),Inches(3.8),Inches(4.7)); sh.fill.solid(); sh.fill.fore_color.rgb=PPTColor(22,58,95); sh.line.fill.background(); add_text(s,section,8.75,2.4,2.7,0.5,23,(255,255,255),True)
        if section == '封面': s.shapes.add_picture(str(ROOT/'运营桌面主视觉.png'), Inches(7.45), Inches(1.0), width=Inches(5.1), height=Inches(5.1))
    for i,(head,p1,p2) in enumerate(SECTIONS[:4],1):
        s=p.slides.add_slide(blank); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=PPTColor(244,248,250); add_text(s,'电商运营课程 / 第14篇',0.7,0.35,4,0.3,10,(46,106,142),True); add_text(s,head,0.7,0.95,11.5,0.9,27,(22,58,95),True); add_text(s,p1,0.7,2.05,5.8,3.4,20,(28,41,53)); add_text(s,p2,6.9,2.05,5.4,3.4,20,(28,41,53)); add_text(s,f'{i:02d}',11.7,6.75,0.5,0.3,10,(217,135,61),True)
    s=p.slides.add_slide(blank); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=PPTColor(22,58,95); add_text(s,'今天只补一条',0.8,1.25,8.5,0.8,42,(255,255,255),True); add_text(s,'从本周一条已确认需改的规则开始：补齐触点、条件、责任、证据与复核时点。',0.8,2.5,8.5,1.2,24,(231,240,244)); add_text(s,'PAISHU · 第14篇',0.8,6.7,3,0.3,10,(243,179,107),True)
    p.save(ROOT/'电商运营公众号文章_第14篇.pptx')

def main():
    (ROOT/'电商运营公众号文章_第14篇.html').write_text(html_file(),encoding='utf-8')
    (ROOT/'电商运营公众号文章_第14篇_打印源.html').write_text(html_file(print_css=True),encoding='utf-8')
    docx_file(); pptx_file()
if __name__=='__main__': main()
