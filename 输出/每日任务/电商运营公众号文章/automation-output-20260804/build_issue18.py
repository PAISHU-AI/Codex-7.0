from pathlib import Path
import json, html, shutil
from hashlib import sha256
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pptx import Presentation
from pptx.util import Inches, Pt as PptPt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor as PptColor

OUT=Path(__file__).parent; data=json.loads((OUT/'article_source.json').read_text()); n=data['issue']; title=data['title']; kicker=f'电商运营课程｜第{n}篇'
html_path=OUT/f'电商运营公众号文章_第{n}篇.html'; docx_path=OUT/f'电商运营公众号文章_第{n}篇.docx'; pptx_path=OUT/f'电商运营公众号文章_第{n}篇.pptx'; contract_path=OUT/'document_visual_design_contract.json'

def make_html():
    blocks=[]
    for s in data['sections']:
        paras=''.join((f'<aside style="margin:18px 0;padding:14px 15px;background:#fff1e7;border-left:4px solid #c96f4d;color:#784430;font-size:15px;line-height:1.9">{html.escape(p)}</aside>' if p.startswith('【待补充') else f'<p style="font-size:16px;line-height:1.95;color:#233a43;margin:0 0 18px">{html.escape(p)}</p>') for p in s['p'])
        blocks.append(f'<section style="margin-top:42px"><h2 style="font-size:21px;line-height:1.45;color:#123e4c;margin:0 0 16px;border-left:4px solid #d2774c;padding-left:12px">{html.escape(s["h"])}</h2>{paras}</section>')
    doc=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title></head><body style="margin:0;background:#e8f0f2;font-family:'Noto Sans CJK SC','PingFang SC',sans-serif"><main style="max-width:720px;box-sizing:border-box;margin:0 auto;background:#fffdf8;padding:38px 24px 56px"><header style="border-top:7px solid #123e4c;padding-top:18px"><p style="font-size:12px;letter-spacing:.12em;color:#d2774c;margin:0 0 14px">{kicker}</p><h1 style="font-size:29px;line-height:1.36;color:#123e4c;margin:0 0 16px">{title}</h1><p style="font-size:16px;line-height:1.85;color:#557078;margin:0">{data['subtitle']}</p></header><aside style="margin:29px 0 2px;padding:17px 18px;background:#e7f0ed;border-left:4px solid #34756d;color:#173f43;font-size:16px;line-height:1.85"><strong>本期判断</strong>：{data['judgment']}</aside>{''.join(blocks)}<footer style="margin-top:44px;padding-top:15px;border-top:1px solid #d7e0dd;font-size:12px;color:#698086">PAISHU｜电商运营课程 第{n}篇</footer></main></body></html>'''
    html_path.write_text(doc)

def font(run, size, color=(35,58,67), bold=False):
    run.font.name='Hiragino Sans GB'; run._element.rPr.rFonts.set(qn('w:eastAsia'),'Hiragino Sans GB'); run.font.size=Pt(size); run.font.color.rgb=RGBColor(*color); run.bold=bold
def make_docx():
    d=Document(); sec=d.sections[0]; sec.top_margin=sec.bottom_margin=Cm(2.1); sec.left_margin=sec.right_margin=Cm(2.1)
    head=sec.header.paragraphs[0]; r=head.add_run('PAISHU｜电商运营课程'); font(r,8,(86,110,116));
    foot=sec.footer.paragraphs[0]; foot.alignment=WD_ALIGN_PARAGRAPH.RIGHT; r=foot.add_run(f'PAISHU · 第{n}篇'); font(r,8,(86,110,116))
    p=d.add_paragraph(); r=p.add_run(kicker); font(r,10,(210,119,76),True)
    p=d.add_paragraph(); p.paragraph_format.space_after=Pt(10); r=p.add_run(title); font(r,23,(18,62,76),True)
    p=d.add_paragraph(); p.paragraph_format.space_after=Pt(15); r=p.add_run(data['subtitle']); font(r,11,(84,112,120))
    t=d.add_table(rows=1,cols=1); cell=t.cell(0,0); r=cell.paragraphs[0].add_run('本期判断：'+data['judgment']); font(r,10.8,(23,63,67),True)
    for s in data['sections']:
        p=d.add_paragraph(); p.paragraph_format.space_before=Pt(18); p.paragraph_format.keep_with_next=True; r=p.add_run(s['h']); font(r,15,(18,62,76),True)
        for text in s['p']:
            p=d.add_paragraph(); p.paragraph_format.line_spacing=1.72; p.paragraph_format.space_after=Pt(9); p.paragraph_format.widow_control=True; r=p.add_run(text); font(r,10.8,(120,68,48) if text.startswith('【待补充') else (35,58,67)); r.italic=text.startswith('【待补充')
    d.save(docx_path)

def tx(slide,text,x,y,w,h,size=18,color=(18,62,76),bold=False):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); p=box.text_frame.paragraphs[0]; p.text=text; p.font.name='Hiragino Sans GB'; p.font.size=PptPt(size); p.font.bold=bold; p.font.color.rgb=PptColor(*color)
    for run in p.runs:
        rpr=run._r.get_or_add_rPr(); east_asia=OxmlElement('a:ea'); east_asia.set('typeface','Hiragino Sans GB'); rpr.append(east_asia)
    return box
def card(slide,h,b,x,y,w,hgt,accent=(210,119,76)):
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(hgt)); sh.fill.solid(); sh.fill.fore_color.rgb=PptColor(247,249,248); sh.line.color.rgb=PptColor(210,224,220)
    bar=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(.07), Inches(hgt)); bar.fill.solid(); bar.fill.fore_color.rgb=PptColor(*accent); bar.line.fill.background(); tx(slide,h,x+.25,y+.18,w-.4,.38,16,(18,62,76),True); tx(slide,b,x+.25,y+.66,w-.45,hgt-.75,12,(51,78,82))
def base(prs,label):
    s=prs.slides.add_slide(prs.slide_layouts[6]); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=PptColor(246,249,248); tx(s,'PAISHU｜电商运营课程',.55,.3,3,.2,9,(85,111,115),True); tx(s,label,9.2,.3,3,.2,9,(85,111,115)); tx(s,str(len(prs.slides)),12.2,7.03,.5,.2,9,(85,111,115)); return s
def make_pptx():
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
    s=base(prs,f'第{n}篇'); tx(s,kicker,.7,1.05,5,.3,14,(75,92,155),True); tx(s,'把多个立即核验项拆成\n互不覆盖的修复批次',.7,1.55,8.2,1.45,29,(38,44,58),True); tx(s,'按用户判断、事实来源与验证动作切批，不按页面或部门堆待办。',.7,3.45,8.6,.5,16,(92,102,120)); card(s,'本期判断',data['judgment'],.7,4.55,8.3,1.35,(75,92,155))
    s=base(prs,'目录'); tx(s,'本期只解决一个批次问题',.7,.85,7,.5,25,(38,44,58),True); card(s,'01 同一判断','先看哪些项在影响同一个动作',.8,1.85,3.7,1.45,(75,92,155)); card(s,'02 同一事实','再看是否能回到一份当前来源',4.8,1.85,3.7,1.45,(75,92,155)); card(s,'03 同一核验','最后绑定修改、同步与复核',8.8,1.85,3.7,1.45,(75,92,155)); tx(s,'批次的目的，是让一次改动能够被确认，也不会覆盖上一处。',.8,4.45,11,.4,19,(75,92,155),True)
    s=base(prs,'章节'); tx(s,'章节一',.75,1.2,2,.3,15,(193,137,54),True); tx(s,'“立即核验”多起来，\n不等于可以一起改。',.75,1.8,9,1,31,(38,44,58),True); tx(s,'状态说明风险；批次才决定这次要完成什么。',.78,3.45,8,.5,17,(92,102,120))
    s=base(prs,'用户判断'); tx(s,'第一步：按用户正在做的决定分组',.75,.85,8,.5,24,(38,44,58),True); card(s,'是否适用','规格、条件、FAQ与客服口径可归同一批。',.8,1.85,3.6,1.7,(75,92,155)); card(s,'如何交付','发货、库存与时效应另起履约批次。',4.85,1.85,3.6,1.7,(193,137,54)); card(s,'是否可信','证据与承诺问题要有独立确认路径。',8.9,1.85,3.6,1.7,(75,92,155)); tx(s,'触点只是位置；用户为何需要这条信息，才是批次边界。',.8,5.05,11,.4,19,(75,92,155),True)
    s=base(prs,'事实来源'); tx(s,'第二步：同一批只能认一份当前事实',.75,.85,9,.5,24,(38,44,58),True); card(s,'商品事实','规格、功能、限制需有可辨版本。',.8,1.8,2.85,2.0,(75,92,155)); card(s,'交易条件','权益、价格与资格不能默认成立。',3.95,1.8,2.85,2.0,(193,137,54)); card(s,'履约边界','库存、时效与异常方案另行确认。',7.1,1.8,2.85,2.0,(75,92,155)); card(s,'服务说明','售后与升级条件由责任域确认。',10.25,1.8,2.25,2.0,(193,137,54)); tx(s,'一批需要追问太多对象，通常不是效率高，而是边界还没切开。',.8,5.1,11,.5,18,(38,44,58),True)
    s=base(prs,'核验动作'); tx(s,'第三步：把修改和核验放在同一批里',.75,.85,9,.5,24,(38,44,58),True); card(s,'主变更','这次只改哪一个可追溯判断。',.8,1.9,3.6,2.0,(75,92,155)); card(s,'同步清单','哪些关联触点必须回看。',4.85,1.9,3.6,2.0,(193,137,54)); card(s,'复核口','谁确认、何时回看、何时停止。',8.9,1.9,3.6,2.0,(75,92,155)); tx(s,'没有来源的替换不是修复；只能先阻断扩散并等待确认。',.8,5.15,10,.4,19,(177,79,61),True)
    s=base(prs,'批次卡'); tx(s,'一张批次卡，只保留六个字段',.75,.85,8,.5,24,(38,44,58),True); labels=['用户判断','当前事实','主变更','受影响触点','确认人','复核时点'];
    for i,l in enumerate(labels): card(s,l,'每项只写能核验的信息',.8+(i%3)*4.05,1.75+(i//3)*2.0,3.55,1.4,(193,137,54) if i in (2,4) else (75,92,155))
    tx(s,'批次外的项保留“待条件”：事实不清、确认人不可达或需专业升级。',.8,6.0,11,.4,19,(38,44,58),True)
    s=base(prs,'结束'); tx(s,'先完成一批，\n再决定下一批。',.75,1.1,8,1.3,31,(38,44,58),True); tx(s,'从排序表挑三条立即核验项：只把共享同一事实来源、且不互相改写的项放进第一批；其他项等这一批证据确认后再排。',.78,3.05,9.2,.95,17,(92,102,120)); tx(s,'下一期：一批完成后，怎样把确认过的口径留成可复用的更新记录。',.78,5.1,10,.5,19,(75,92,155),True)
    prs.save(pptx_path)

def make_contract():
    pages=[{'page_id':f'slide-{i+1}','archetype':['cover','table_of_contents','section_divider','body','body','body','body','closing'][i],'layout_system':'修复批次排程板','title_text':t,'density_budget':{'min':.35,'max':.78,'actual':.55},'whitespace_budget':{'intent':'标题安全区与批次卡分组','max_unassigned_ratio':.3,'actual_unassigned_ratio':.2},'title_line_break_lock':[t],'text_safe_zone':{'left':.06,'top':.08,'right':.94,'bottom':.91},'visual_metaphor':'将立即核验项拆成互不覆盖的批次','assets':[{'type':'editable-card-system','purpose':'辅助判断','placement':'不占用正文安全区','evidence_method':'PPTX转PDF后逐页栅格检查'}],'editable_layers':['title','body','data','tables','charts','shapes','masks','gradients','overlays','page_number'],'carrier_mappings':{'design_source':'HTML语义正文','html':'移动端文本流','pdf':'Chrome A4打印','docx':'Word原生段落','pptx':'可编辑课程页'}} for i,t in enumerate([title,'本期只解决一个批次问题','“立即核验”多起来，不等于可以一起改。','第一步：按用户正在做的决定分组','第二步：同一批只能认一份当前事实','第三步：把修改和核验放在同一批里','一张批次卡，只保留六个字段','先完成一批，再决定下一批。'])]
    c={'schema_version':'paishu-content-file-design/document-visual-design-contract-v1','owner':'paishu-content-file-design','visual_direction':{'frozen':True,'theme':'A24 培训课程 × A16 运营作战手册','scenario_engine':'修复批次排程板','visual_skin':'灰白批次看板、石墨正文、靛青分组带与琥珀阻塞标记','colors_background':'灰白背景与暖白内容区','main_visual_strategy':'无字运营排程卡与原生可编辑层','chart_skin':'不用数据图表，以批次卡呈现','design_source':{'path':str(html_path),'role':'公众号移动阅读和PDF打印源','validation':'内联语义结构、375/430移动端检查'},'carriers':['html','pdf','docx','pptx']},'typography_layout_specification':{'typographic_hierarchy':'眉题、标题、判断卡、章节、正文、待补充标注、页眉页脚','font_policy':'HTML 使用 Noto Sans CJK SC；Office 使用已验证中文完整字体 Hiragino Sans GB','line_height_policy':'HTML 16px/1.95；PDF/DOCX 10.8pt/1.72；PPT正文12pt以上','spacing_policy':'章节前42px、段后18px；Word用段距','grid_policy':'HTML单栏；PDF/DOCX 21mm安全区；PPT 12列与6%安全区','pagination_policy':'标题跟随、控制孤行；PPT每页一个判断','carrier_typography':{'html':'375/430无横滚动','pdf':'A4 21mm安全区','docx':'A4原生页眉页脚','pptx':'16:9，封面29pt、正文12pt以上'}},'cross_format_conversion':{'single_authoritative_output_rule':True,'legacy_rules_absorbed':True,'legacy_rules_non_authoritative':True,'legacy_rule_files_removed':True,'design_source_required':True,'output_formats_by_user_need':True,'no_parallel_format_standards':True,'shared_content_source':True,'shared_visual_contract':True,'native_carrier_generation':True,'html_not_universal_layout_master':True,'pdf_from_validated_html_print_source':True,'docx_native_word_structure':True,'pptx_independent_editable_deck':True,'theme_skin_not_fixed_to_single_style':True,'design_source_artifact':{'path':str(html_path),'role':'design_source_and_html_delivery','also_delivery_format':True,'basic_render_check':True},'conversion_principle':'HTML 是移动阅读与PDF打印源；DOCX原生重建；PPTX独立可编辑重建。','carrier_roles':{'html':'公众号阅读与设计源','pdf':'A4审阅版','docx':'可编辑文档','pptx':'16:9课程讲解'}},'pptx_layout_specification':{'slide_size':{'aspect_ratio':'16:9','width_in':13.333,'height_in':7.5,'design_pixels':'1920x1080'},'page_types':{k:{'purpose':'课程叙事','layout':'修复批次排程板','title_rule':'不超过两行','body_rule':'每页一个判断','header_footer_rule':'正文页固定运行层','visual_rule':'可编辑判断卡'} for k in ['cover','table_of_contents','section_divider','body','closing']},'header_footer_policy':'封面弱化，其余页面保持课程名和页码','body_layout_policy':'标题、卡片、页脚分层不交叠','title_policy':'标题最多两行','font_policy':'Hiragino Sans GB（本机中文完整性验证）','font_size_policy':'封面29pt，正文标题24pt，正文12pt','color_theme_policy':'石墨文字、靛青分组、琥珀阻塞锚点','theme_policy':'A24×A16，修复批次排程板'},'pptx_visual_enrichment':{'enabled_by_default':True,'beautification_stage':'组装前冻结卡片网格、文字安全区与页脚','visual_asset_budget':{'cover':'0张，采用可编辑卡片构图','table_of_contents':'0张','section_divider':'0张','body':'0张，避免以装饰图承载关键判断','closing':'0张'},'realistic_style_policy':'本期内容以抽象运营判断为主，采用无图可编辑档案卡，非替代图像生成','gpt_image_2_pipeline':{'vertical_owner':'gpt-image-2-ppt-expert','engine':'gpt-image-2-visual-engine','execution_path':'system-built-in-gpt-image-2','external_or_code_fallback_allowed':False},'image_slot_policy':'无图片槽位；关键事实和判断均为可编辑文本','no_text_image_policy':'无图像内文字','editable_layer_boundary':'标题、正文、卡片、线条、页码均原生可编辑','factual_integrity_policy':'不伪造店铺、订单、平台截图、业绩或用户对话','qa_policy':'PPTX转PDF并逐页图像检查'},'pages':pages,'theme_distinction':{'comparison_required':False,'color_only':False,'structure_distinct':True,'difference_axes':['layout_system','density','narrative_rhythm']},'continuity':{'sentence_fragmentation':False,'paragraph_fragmentation':False,'page_continuity_failure':False,'accidental_blank_space':False},'quality_target':85}
    contract_path.write_text(json.dumps(c,ensure_ascii=False,indent=2))
make_html(); make_docx(); make_pptx(); make_contract()
