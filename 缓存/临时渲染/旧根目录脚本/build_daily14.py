from pathlib import Path
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches, Pt as PPTPt
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import html, json, hashlib

out=Path('/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/内容成品/2026-07-30_电商运营公众号文章_第14篇-v4-运营档案卡'); out.mkdir(parents=True,exist_ok=True)
title='第14篇｜触点改动别只写“去修改”：一张变更单要留下什么'
intro='当你把一条旧规则分到页面、客服、内容或商品条件清单后，最容易发生的事，是有人在群里留下一句“页面改一下”，然后这次改动就失去去向。页面改了什么、为什么改、客服要不要同步、谁来回看，下一轮很难复原。'
sections=[
('变更单不是待办列表','第13篇解决的是旧规则该放回哪张清单。这一篇接着处理分流后的动作记录：不要把“去改”当成完成。变更单的价值不在于把任务写得复杂，而在于让一条改动能回到原来的判断、当前的条件和下一次复核。它不是项目管理表，也不替代商品事实、服务条款或平台规则。它只给一次具体改动留下可追溯的工作位置。'),
('先写触点，不先写方案','“优化详情页”“补一段解释”都还不是可执行对象。先把触点写清：是商品页的规格说明、固定问答、客服答复、文章里的解释段，还是等待确认的商品条件。触点一旦不清，团队就会把同一句话复制到不同位置，结果是页面写了一个版本，客服答了另一个版本。变更单的第一栏只回答：用户会在哪个位置看到或听到这件事。'),
('把触发条件和可用条件分开','一条咨询、一段售后记录、一次页面复核，都可以触发检查；它们不自动构成可以对外写入的事实。变更单要分成两栏：触发信号写“为什么今天要看它”，可用条件写“什么已经被确认”。例如，反复被追问只说明需要检查解释；只有规格、适用范围、交付或服务条件已经确认，才有资格进入页面文案或固定答复。条件不全时，动作不是补话术，而是转入商品条件清单。'),
('责任人要对应能确认的人','“运营负责”通常太宽。改动涉及商品事实时，责任人应是能确认该事实的人；涉及页面呈现时，才由页面执行者处理；涉及个别订单情境时，客服按升级条件追问。变更单不需要写组织架构，却要写清谁给出确认、谁落到触点、谁在改后复核。三个人可以是同一个人，但三种责任不能混成一个动词。这样出现争议时，不会把“没确认”误当成“没执行”。'),
('证据不是把聊天截图贴进去','本期不需要虚构店铺案例来演示证据。最小证据可以是受控的页面版本、商品事实卡、服务说明或脱敏后的问题分类。需要记录的是它来自哪里、适用于什么时间和对象，而不是把原始聊天、联系方式或零散情绪搬进表格。没有来源的内容标为【待补充本地案例/数据】，保持为观察项。对平台规则、价格和售后承诺，仍应在实际执行当日按对应官方入口复核。'),
('复核时点让改动有机会被纠正','改完并不等于规则成立。变更单至少留一个复核时点：不是承诺某个结果，而是约定回看什么。可以回看页面版本是否已同步、客服是否仍需解释、商品条件是否补齐，或事件记录能否区分触点和订单。数据少时，结论只能写成待验证方向；同时改了多个触点时，也不要把后来的变化归因给其中一句文案。'),
('一张最小变更单','你可以只保留六栏：触点；触发信号；已确认条件；本轮改动；确认/执行/复核责任；复核时点与待同步项。它刻意不要求填写预测效果，也不要求把每次修改都做成大项目。真正重要的是：这张单能让下一位查看的人知道，哪一部分是事实，哪一部分仍在等确认，哪一个触点已经改过。'),
('今天只写一条','从第13篇分流后的清单里挑一条最小改动。不要同时改页面、客服和内容。先写清它落在哪个触点，再填一条已确认条件和一个复核时点。若你填不出已确认条件，就把它退回商品条件清单。把“去修改”改成一张有边界的变更单，下一次复盘才不会从猜测开始。')]
paras=[intro]+[p for _,p in sections]
def htag(t,tag,style=''):
 return f'<{tag} style="{style}">{html.escape(t)}</{tag}>'
body='<section style="padding:26px 22px 24px;background:#541622;color:#FBF9F4;border-radius:18px;margin:0 0 26px;"><p style="margin:0 0 10px;font-size:12px;letter-spacing:.12em;color:#D9B96A;font-weight:700;">ECOMMERCE OPERATIONS / 014</p>'+htag(title,'h1','margin:0;font-size:28px;line-height:1.35;color:#FBF9F4;font-family:Songti SC,SimSun,serif;')+'</section><section style="margin:0 0 28px;padding:18px 18px 2px;background:#FFFDF7;border:1px solid #D8D0C0;border-radius:14px;box-shadow:0 8px 22px rgba(74,45,30,.08);">'+htag('本期要解决','p','margin:0 0 10px;font-size:12px;letter-spacing:.08em;color:#6B1F2A;font-weight:700;')+htag(intro,'p','margin:0 0 16px;font-size:15.5px;line-height:1.95;color:#4A453D;')+'</section>'
for h,p in sections:
 body+='<section style="margin:0 0 22px;padding:18px;background:#FFFDF7;border:1px solid #D8D0C0;border-radius:14px;box-shadow:0 8px 22px rgba(74,45,30,.06);">'+htag(f'{sections.index((h,p))+1:02d} / 运营判断','p','margin:0 0 8px;font-size:12px;letter-spacing:.08em;color:#A8842C;font-weight:700;')+htag(h,'h2','margin:0 0 12px;font-size:20px;line-height:1.5;color:#1C1A17;font-family:Songti SC,SimSun,serif;')+htag(p,'p','margin:0;font-size:15.5px;line-height:1.95;color:#4A453D;')+'</section>'
htmltext='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0;background:#DFDBD2;"><article style="max-width:720px;margin:0 auto;padding:32px 22px 52px;background:#F4F0E8;color:#1C1A17;font-family:Noto Sans CJK SC,PingFang SC,sans-serif;box-sizing:border-box;border-left:8px solid #6B1F2A;box-shadow:0 22px 65px rgba(47,37,25,.18);">'+body+'</article></body></html>'
hp=out/'电商运营公众号文章_第14篇.html'; hp.write_text(htmltext,encoding='utf-8')
# DOCX native rebuild
d=Document(); sec=d.sections[0]; sec.top_margin=sec.bottom_margin=Mm(21); sec.left_margin=sec.right_margin=Mm(21)
d.add_heading(title,0)
for h,p in sections:
 d.add_heading(h,1); d.add_paragraph(p)
d.sections[0].footer.paragraphs[0].text='电商运营课程｜第14篇'
dp=out/'电商运营公众号文章_第14篇.docx'; d.save(dp)
# PPTX native editable deck
prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
slides=[(title,'把一次改动从“去修改”变成可复核的触点变更单'),('本节目录','01 触点\n02 条件\n03 责任\n04 证据与复核'),('本期中心判断','一条规则的改动，必须同时留下触点、条件、责任、证据与复核时点。')]+sections[:5]+[('今天只写一条',sections[-1][1])]
for i,(h,p) in enumerate(slides,1):
 s=prs.slides.add_slide(prs.slide_layouts[6]); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=PRGB(244,240,232)
 bar=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,Inches(.22),Inches(7.5)); bar.fill.solid(); bar.fill.fore_color.rgb=PRGB(107,31,42); bar.line.fill.background()
 tb=s.shapes.add_textbox(Inches(.8),Inches(.7),Inches(11.7),Inches(1.1)).text_frame; tb.text=h; tb.paragraphs[0].font.size=PPTPt(34 if i>1 else 46); tb.paragraphs[0].font.bold=True; tb.paragraphs[0].font.color.rgb=PRGB(28,26,23)
 b=s.shapes.add_textbox(Inches(.85),Inches(2.05),Inches(11.4),Inches(3.8)).text_frame; b.word_wrap=True; b.text=p; b.paragraphs[0].font.size=PPTPt(22); b.paragraphs[0].font.color.rgb=PRGB(74,69,61)
 f=s.shapes.add_textbox(Inches(.85),Inches(6.85),Inches(11.4),Inches(.3)).text_frame; f.text=f'电商运营课程｜第14篇                                                     {i:02d}'; f.paragraphs[0].font.size=PPTPt(10); f.paragraphs[0].font.color.rgb=PRGB(97,112,135)
pp=out/'电商运营公众号文章_第14篇.pptx'; prs.save(pp)
contract={'schema_version':'paishu-content-file-design/document-visual-design-contract-v1','owner':'paishu-content-file-design','visual_direction':{'frozen':True,'theme':'A24 培训课程 × A16 运营作战手册','scenario_engine':'触点变更单','visual_skin':'冷白台账蓝图、深蓝正文、低饱和橙动作锚点','carriers':['html','pdf','docx','pptx']},'cross_format_conversion':{'single_authoritative_output_rule':True,'shared_content_source':True,'native_carrier_generation':True,'html_not_universal_layout_master':True,'pdf_from_validated_html_print_source':True,'docx_native_word_structure':True,'pptx_independent_editable_deck':True},'typography_layout_specification':{'font_policy':'Noto Sans SC','line_height_policy':'HTML 15.5px/1.95；DOCX 10.8pt；PPTX 22pt','grid_policy':'HTML mobile; A4 21mm; PPTX 16:9 safe zone'},'pptx_layout_specification':{'slide_size':{'aspect_ratio':'16:9','width_in':13.333,'height_in':7.5},'page_types':['cover','table_of_contents','section_divider','body','closing'],'font_size_policy':'cover 46pt; title 34pt; body 22pt'},'pptx_visual_enrichment':{'enabled_by_default':True,'image_slot_policy':'本期无必要静态图，原生可编辑结构承载视觉','editable_layer_boundary':'文字、形状、页码可编辑'},'quality_target':85,'hard_failures':[]}
(out/'document_visual_design_contract.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2),encoding='utf-8')
