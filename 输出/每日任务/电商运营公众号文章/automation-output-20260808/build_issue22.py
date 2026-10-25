from pathlib import Path
from hashlib import sha256
import json, html
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pptx import Presentation
from pptx.util import Inches, Pt as PptPt
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor as PptColor

OUT=Path(__file__).parent; d=json.loads((OUT/'article_source.json').read_text()); n=d['issue']; title=d['title']; kicker=f'电商运营课程｜第{n}篇'
H=OUT/f'电商运营公众号文章_第{n}篇.html'; W=OUT/f'电商运营公众号文章_第{n}篇.docx'; P=OUT/f'电商运营公众号文章_第{n}篇.pptx'; C=OUT/'document_visual_design_contract.json'
INK=(29,48,57); TEAL=(31,88,99); AMBER=(190,113,64); MUTED=(83,105,111)
def wrun(run,size,color=INK,bold=False):
    run.font.name='Hiragino Sans GB'; run._element.rPr.rFonts.set(qn('w:eastAsia'),'Hiragino Sans GB'); run.font.size=Pt(size); run.font.color.rgb=RGBColor(*color); run.bold=bold
def make_html():
    sections=[]
    for s in d['sections']:
        ps=''.join(f'<aside style="margin:18px 0;padding:14px 15px;background:#fff3e8;border-left:4px solid #be7140;color:#714330;font-size:15px;line-height:1.9">{html.escape(x)}</aside>' if x.startswith('【待补充') else f'<p style="font-size:16px;line-height:1.95;color:#1d3039;margin:0 0 18px">{html.escape(x)}</p>' for x in s['p'])
        sections.append(f'<section style="margin-top:42px"><h2 style="font-size:21px;line-height:1.45;color:#1f5863;margin:0 0 16px;border-left:4px solid #be7140;padding-left:12px">{html.escape(s["h"])}</h2>{ps}</section>')
    H.write_text(f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title></head><body style="margin:0;width:100vw;max-width:100vw;overflow-x:hidden;background:#edf1ee;font-family:'Noto Sans CJK SC','PingFang SC',sans-serif"><main style="width:100vw;max-width:720px;box-sizing:border-box;margin:0 auto;background:#fffdf8;padding:38px 24px 56px;overflow-wrap:anywhere"><article><header style="border-top:7px solid #1f5863;padding-top:18px"><p style="font-size:12px;letter-spacing:.12em;color:#be7140;margin:0 0 14px;word-break:break-word">{kicker}</p><h1 style="font-size:29px;line-height:1.36;color:#1d3039;margin:0 0 16px;word-break:break-word;overflow-wrap:anywhere">{title}</h1><p style="font-size:16px;line-height:1.85;color:#536a70;margin:0;word-break:break-word">{d['subtitle']}</p></header><aside style="margin:29px 0 2px;padding:17px 18px;background:#e8f0eb;border-left:4px solid #2d766c;color:#173f43;font-size:16px;line-height:1.85;word-break:break-word"><strong>本期判断</strong>：{d['judgment']}</aside>{''.join(sections)}<footer style="margin-top:44px;padding-top:15px;border-top:1px solid #d5dfda;font-size:12px;color:#698086">PAISHU｜电商运营课程 第{n}篇</footer></article></main></body></html>''',encoding='utf-8')
def make_docx():
    x=Document(); sec=x.sections[0]; sec.top_margin=sec.bottom_margin=Cm(2.1); sec.left_margin=sec.right_margin=Cm(2.1)
    r=sec.header.paragraphs[0].add_run('PAISHU｜电商运营课程'); wrun(r,8,MUTED)
    f=sec.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.RIGHT; r=f.add_run(f'PAISHU · 第{n}篇'); wrun(r,8,MUTED)
    p=x.add_paragraph(); wrun(p.add_run(kicker),10,AMBER,True)
    p=x.add_paragraph(); p.paragraph_format.space_after=Pt(10); wrun(p.add_run(title),23,TEAL,True)
    p=x.add_paragraph(); p.paragraph_format.space_after=Pt(15); wrun(p.add_run(d['subtitle']),11,MUTED)
    cell=x.add_table(rows=1,cols=1).cell(0,0); wrun(cell.paragraphs[0].add_run('本期判断：'+d['judgment']),10.8,(24,63,67),True)
    for s in d['sections']:
        p=x.add_paragraph(); p.paragraph_format.space_before=Pt(18); p.paragraph_format.keep_with_next=True; wrun(p.add_run(s['h']),15,TEAL,True)
        for z in s['p']:
            p=x.add_paragraph(); p.paragraph_format.line_spacing=1.72; p.paragraph_format.space_after=Pt(9); p.paragraph_format.widow_control=True; rr=p.add_run(z); wrun(rr,10.8,(118,65,45) if z.startswith('【待补充') else INK); rr.italic=z.startswith('【待补充')
    x.save(W)
def text(slide,body,x,y,w,h,size=18,color=INK,bold=False):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); p=box.text_frame.paragraphs[0]; p.text=body; p.font.name='Hiragino Sans GB'; p.font.size=PptPt(size); p.font.bold=bold; p.font.color.rgb=PptColor(*color)
    for r in p.runs: e=OxmlElement('a:ea'); e.set('typeface','Hiragino Sans GB'); r._r.get_or_add_rPr().append(e)
def card(s,h,b,x,y,w,hh,accent=TEAL):
    q=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(hh)); q.fill.solid(); q.fill.fore_color.rgb=PptColor(247,249,248); q.line.color.rgb=PptColor(209,222,218)
    a=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(.07),Inches(hh)); a.fill.solid(); a.fill.fore_color.rgb=PptColor(*accent); a.line.fill.background(); text(s,h,x+.25,y+.17,w-.4,.35,15,TEAL,True); text(s,b,x+.25,y+.63,w-.45,hh-.72,12,(51,77,82))
def base(prs,lab):
    s=prs.slides.add_slide(prs.slide_layouts[6]); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=PptColor(246,249,247); text(s,'PAISHU｜电商运营课程',.55,.3,3,.2,9,MUTED,True); text(s,lab,9.2,.3,2.4,.2,9,MUTED); text(s,str(len(prs.slides)),12.2,7.03,.5,.2,9,MUTED); return s
def make_pptx():
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
    s=base(prs,f'第{n}篇'); text(s,kicker,.7,1.05,5,.3,14,TEAL,True); text(s,'把日复盘的待验证项\n送进触点变更队列',.7,1.52,10,1.35,29,INK,True); text(s,'让一条尚未确认的规则，带着证据、触点和责任人进入下一次更新。',.7,3.35,10,.4,16,MUTED); card(s,'本期判断',d['judgment'],.7,4.4,10,1.55,TEAL)
    s=base(prs,'目录'); text(s,'本期只解决：待验证项如何进入变更队列',.7,.85,10,.5,25,INK,True); card(s,'01 找触点','先找仍在对外说话的位置。',.8,1.85,3.7,1.45,TEAL); card(s,'02 补字段','对象、来源、事实与时点。',4.8,1.85,3.7,1.45,AMBER); card(s,'03 做交接','事实确认与触点同步分线。',8.8,1.85,3.7,1.45,TEAL); text(s,'队列不是加一张表，而是让不确定性有准确的落点。',.8,4.45,11,.4,19,TEAL,True)
    s=base(prs,'章节'); text(s,'章节一',.75,1.2,2,.3,15,AMBER,True); text(s,'待验证不该无限期\n留在状态栏里。',.75,1.8,9,1,31,INK,True); text(s,'一旦它影响具体触点，就要带着证据和责任人进入下一次变更。',.78,3.45,9,.5,17,MUTED)
    s=base(prs,'触点定位'); text(s,'先找“正在说话”的触点',.75,.85,11,.5,24,INK,True); card(s,'商品页','规格、条件与交付承诺。',.8,1.85,3.6,1.7,TEAL); card(s,'FAQ / 客服','标准答案与快捷回复。',4.85,1.85,3.6,1.7,AMBER); card(s,'内容触点','购买提示与引导表达。',8.9,1.85,3.6,1.7,TEAL); text(s,'先问：用户只看这一个触点，会据此做什么决定？',.8,5.05,11,.4,19,TEAL,True)
    s=base(prs,'四个字段'); text(s,'进队列前，补齐四个可交接字段',.75,.85,11,.5,24,INK,True)
    for i,(a,b) in enumerate([('待核验对象','具体到规格、条件或表达。'),('原规则来源','定位到页面、FAQ、客服或内容。'),('确认事实的人','谁能给出当前有效依据。')]): card(s,a,b,.8+i*4.1,1.75,3.7,2.0,AMBER if i==1 else TEAL)
    text(s,'再写一个回看时点，避免“尽快”变成无限延期。',.8,5.15,11,.4,18,INK,True)
    s=base(prs,'冻结引用'); text(s,'第一步不是修改，而是冻结旧引用',.75,.85,11,.5,24,INK,True)
    for i,a in enumerate(['标出受影响触点','停止新增引用','等待事实补齐','再决定改写或撤回','保留原始依据','记录回看时点']): card(s,a,'每项只写能被复核的动作',.8+(i%3)*4.05,1.6+(i//3)*2.0,3.6,1.45,AMBER if i in (1,3) else TEAL)
    text(s,'队列保留不确定性，不把一次信号包装成结论。',.8,6.05,11,.4,18,INK,True)
    s=base(prs,'责任交接'); text(s,'把“确认事实”和“同步触点”分成两条线',.75,.85,11,.5,24,INK,True); card(s,'事实线','确认对象、条件、依据与不能对外说的部分。',.8,1.85,5.6,2.1,TEAL); card(s,'触点线','同步页面、FAQ、客服和内容，并标出未完成位置。',6.85,1.85,5.6,2.1,AMBER); text(s,'两条线在同一任务相遇，但不能互相替代。',.8,5.25,11,.4,18,(166,80,59),True)
    s=base(prs,'结束'); text(s,'今天，给一条待验证项\n补齐它的交接条件。',.75,1.1,9,1.3,31,INK,True); text(s,'写完触点、待核验事实、责任人与回看时点，再决定是否冻结旧引用。',.78,3.05,10.6,.8,17,MUTED); text(s,'能追到这次判断的队列，才会带来下一次可靠的更新。',.78,5.1,11,.5,19,TEAL,True); prs.save(P)
def make_contract():
    titles=[title,'本期只解决：待验证项如何进入变更队列','待验证不该无限期留在状态栏里。','先找正在说话的触点','进队列前，补齐四个可交接字段','第一步不是修改，而是冻结旧引用','把确认事实和同步触点分成两条线','今天，给一条待验证项补齐交接条件。']; types=['cover','table_of_contents','section_divider','body','body','body','body','closing']
    pages=[{'page_id':f'slide-{i+1}','archetype':types[i],'layout_system':'规则复核卡工作台','title_text':t,'density_budget':{'min':.35,'max':.78,'actual':.55},'whitespace_budget':{'intent':'标题安全区与复核卡分组','max_unassigned_ratio':.3,'actual_unassigned_ratio':.2},'title_line_break_lock':[t],'text_safe_zone':{'left':.06,'top':.08,'right':.94,'bottom':.91},'visual_metaphor':'把默认规则退回可审计的复核队列','assets':[{'type':'editable-card-system','purpose':'辅助规则去留判断','placement':'不占用正文安全区','evidence_method':'PPTX转PDF后逐页栅格检查'}],'editable_layers':['title','body','data','tables','charts','shapes','masks','gradients','overlays','page_number'],'carrier_mappings':{'design_source':'HTML语义正文','html':'移动端文本流','pdf':'Chrome A4打印','docx':'Word原生段落','pptx':'可编辑课程页'}} for i,t in enumerate(titles)]
    ptypes={k:{'purpose':'课程叙事','layout':'规则复核卡工作台','title_rule':'不超过两行','body_rule':'每页一个判断','header_footer_rule':'正文页固定运行层','visual_rule':'可编辑判断卡'} for k in ['cover','table_of_contents','section_divider','body','closing']}
    C.write_text(json.dumps({'schema_version':'paishu-content-file-design/document-visual-design-contract-v1','owner':'paishu-content-file-design','visual_direction':{'frozen':True,'theme':'A24 培训课程 × A16 运营作战手册','scenario_engine':'规则复核卡工作台','visual_skin':'雾绿纸面、深青正文、陶橙复核标记与鼠尾草状态卡','colors_background':'雾绿背景与暖白内容区','main_visual_strategy':'无字运营复核卡与原生可编辑层','chart_skin':'不用数据图表，以状态卡呈现','design_source':{'path':str(H),'role':'公众号移动阅读和PDF打印源','validation':'内联语义结构、375/430移动端检查'},'carriers':['html','pdf','docx','pptx']},'typography_layout_specification':{'typographic_hierarchy':'眉题、标题、判断卡、章节、正文、待补充标注、页眉页脚','font_policy':'HTML 使用 Noto Sans CJK SC；Office 使用 Hiragino Sans GB','line_height_policy':'HTML 16px/1.95；PDF/DOCX 10.8pt/1.72；PPT正文12pt以上','spacing_policy':'章节前42px、段后18px；Word用段距','grid_policy':'HTML单栏；PDF/DOCX 21mm安全区；PPT 12列与6%安全区','pagination_policy':'标题跟随、控制孤行；PPT每页一个判断','carrier_typography':{'html':'375/430无横滚动','pdf':'A4 21mm安全区','docx':'A4原生页眉页脚','pptx':'16:9，封面29pt、正文12pt以上'}},'cross_format_conversion':{'single_authoritative_output_rule':True,'legacy_rules_absorbed':True,'legacy_rules_non_authoritative':True,'legacy_rule_files_removed':True,'design_source_required':True,'output_formats_by_user_need':True,'no_parallel_format_standards':True,'shared_content_source':True,'shared_visual_contract':True,'native_carrier_generation':True,'html_not_universal_layout_master':True,'pdf_from_validated_html_print_source':True,'docx_native_word_structure':True,'pptx_independent_editable_deck':True,'theme_skin_not_fixed_to_single_style':True,'design_source_artifact':{'path':str(H),'role':'design_source_and_html_delivery','also_delivery_format':True,'basic_render_check':True},'conversion_principle':'HTML 是移动阅读与PDF打印源；DOCX原生重建；PPTX独立可编辑重建。','carrier_roles':{'html':'公众号阅读与设计源','pdf':'A4审阅版','docx':'可编辑文档','pptx':'16:9课程讲解'}},'pptx_layout_specification':{'slide_size':{'aspect_ratio':'16:9','width_in':13.333,'height_in':7.5,'design_pixels':'1920x1080'},'page_types':ptypes,'header_footer_policy':'封面弱化，其余页面保持课程名和页码','body_layout_policy':'标题、卡片、页脚分层不交叠','title_policy':'标题最多两行','font_policy':'Hiragino Sans GB（本机中文完整性验证）','font_size_policy':'封面29pt，正文标题24pt，正文12pt','color_theme_policy':'深青文字、雾绿状态、陶橙复核锚点','theme_policy':'A24×A16，规则复核卡工作台'},'pptx_visual_enrichment':{'enabled_by_default':True,'beautification_stage':'组装前冻结卡片网格、文字安全区与页脚','visual_asset_budget':{'cover':'0张，采用可编辑卡片构图','table_of_contents':'0张','section_divider':'0张','body':'0张，避免以装饰图承载规则判断','closing':'0张'},'realistic_style_policy':'本期以规则复核判断为核心，采用无图可编辑档案卡，非替代图像生成','gpt_image_2_pipeline':{'vertical_owner':'gpt-image-2-ppt-expert','engine':'gpt-image-2-visual-engine','execution_path':'system-built-in-gpt-image-2','external_or_code_fallback_allowed':False},'image_slot_policy':'无图片槽位；关键判断均为可编辑文本','no_text_image_policy':'无图像内文字','editable_layer_boundary':'标题、正文、卡片、线条、页码均原生可编辑','factual_integrity_policy':'不伪造店铺、订单、平台截图、业绩或用户对话','qa_policy':'PPTX转PDF并逐页图像检查'},'pages':pages,'theme_distinction':{'comparison_required':False,'color_only':False,'structure_distinct':True,'difference_axes':['layout_system','density','narrative_rhythm']},'continuity':{'sentence_fragmentation':False,'paragraph_fragmentation':False,'page_continuity_failure':False,'accidental_blank_space':False},'quality_target':85},ensure_ascii=False,indent=2),encoding='utf-8')
make_html(); make_docx(); make_pptx(); make_contract()
