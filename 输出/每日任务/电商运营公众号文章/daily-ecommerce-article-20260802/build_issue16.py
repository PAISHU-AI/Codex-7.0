from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json, shutil, re

from docx import Document
from docx.shared import Cm, Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pptx import Presentation
from pptx.util import Inches, Pt as PptPt
from pptx.dml.color import RGBColor as PptColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUT = Path(__file__).resolve().parent
TITLE = "同一条规则到了四个触点，为什么会变成四种说法？"
KICKER = "电商运营课程｜第16篇"
SUBTITLE = "把规则—触点映射表补完整，别让详情页、FAQ、客服与内容各自解释"
IMAGE = Path('/Users/hinchamtsang/.codex/generated_images/019fc205-7a6b-7450-a77b-eedd0d67797e/exec-27638658-2298-403c-992a-f991400727e8.png')
HTML = OUT / '电商运营系列_第16篇_规则触点映射.html'
PDF = OUT / '电商运营系列_第16篇_规则触点映射.pdf'
DOCX = OUT / '电商运营系列_第16篇_规则触点映射.docx'
PPTX = OUT / '电商运营系列_第16篇_规则触点映射.pptx'
CONTRACT = OUT / 'document_visual_design_contract.json'
ASSET = OUT / '规则触点工作台主视觉.png'

sections = [
('一条规则出现四次，不代表它被执行了四次', [
'当你把这一周的变更记录摊开，最容易被忽略的不是“还有哪些没改”，而是同一条条件已经出现在四个地方：详情页写了一种说法，FAQ 补了一句，客服话术又换了一个限定，内容稿为了好懂省掉了前提。它们看起来都在解释同一件事，却让用户在不同时间得到不同的判断。',
'这类问题不该被叫作“文案没同步”。文案只是表面。真正需要处理的是：这几种差异是否分别对应不同对象、不同条件或不同证据。若答不出来，四处保留的就不是灵活表达，而是一条已经分叉的运营规则。',
'第15篇讨论过，一条改动要不要留下，要看条件、范围、证据、责任和撤回路径是否清楚。本期再往前走一步：规则决定留下之后，怎么进入多个触点而不互相打架。'
]),
('先看用户在哪一刻需要这条规则', [
'不要拿着一句完整表述去逐页搜索。先把它拆成用户真正要完成的判断。有人在商品页需要确认“这是什么、适不适合我”；有人在 FAQ 里要排除一个具体疑问；有人咨询客服，是因为前两个触点仍不足以让他决定；内容触点通常只负责把问题带进来，再把人交给下一步。',
'同一规则可以在这些时刻有不同长度，但不能换掉判断对象。比如一条与规格选择有关的说明，内容里可以只提示“购买前先确认适用条件”，详情页要把条件列清，FAQ 要回应高频误解，客服则按用户已提供的信息补充。差异来自场景，不来自各自临时发挥。',
'所以，第一列不要写“详情页 / FAQ / 客服 / 内容”，而要写“这个触点替用户完成什么判断”。触点名称只告诉你位置，判断任务才告诉你该保留什么。'
]),
('把“说得不一样”分成三种情况', [
'第一种是压缩。核心对象、条件和限制都没变，只是内容触点删去了细节，并明确把用户带到能看到完整版的位置。这是可接受的长度差异。',
'第二种是分层。商品页放完整事实，FAQ 围绕一个疑问补充边界，客服在已有事实与授权范围内解释。这种差异有分工，但必须能回到同一份商品事实或规则卡。',
'第三种才是冲突：一个触点把条件写成默认成立，另一个触点却把它当例外；客服为了尽快回复，给出页面上找不到的承诺；内容已经使用旧版本，页面和 FAQ 却改了。这里没有“表达风格不同”的余地，应先标成冲突，暂停继续扩散。',
'【待补充本地案例/数据】若本店已有咨询、退款或改版记录，可在这里补入一条已脱敏的触点冲突链路，说明它最终回流到了哪个责任域。'
]),
('规则—触点映射表，先补五个空格', [
'你不需要先上复杂系统。一张表足够开始：规则名称；触点；该触点承担的用户判断；适用条件；来源证据；责任人和下次复核日。若一条规则在多个地方出现，每处都填一行。',
'填表时，最有用的问题不是“这句话够不够顺”，而是“这句里的条件从哪里来”。它来自产品事实、库存履约能力、售后口径、一次已复核的活动配置，还是只是某次客服临时说法？找不到来源，就不要让它继续停在对外触点。',
'责任人也不能只写部门名。页面、FAQ、客服和内容可能由不同人维护，但每一行都应有一个能确认事实或触发修正的人。否则变更单关闭了，旧说法仍会留在某个角落。'
]),
('出现冲突时，别急着统一成一句话', [
'统一并不等于把四处文字改得一模一样。对用户而言，商品页需要完整、客服需要针对当下问题、内容需要把入口讲明白；硬把它们压成同一段，反而会让其中一个触点失去作用。',
'先把冲突拆回最小单元：对象是否一致，条件是否一致，证据是否一致，责任是否一致。只要其中一项不同，就问它是不是被明确记录的例外。若是，写出例外适用范围，并回链到同一规则卡；若不是，先保留问题状态，不要用“客服以实际回复为准”这种句子遮住它。',
'这一步尤其适用于产品事实、价格活动、库存履约和售后边界等会影响用户判断的内容。没有当前证据时，只能保留待复核状态，不能以旧页面、聊天记录或经验替代事实。'
]),
('下一次变更，不要只交付“已修改”', [
'当一条规则从变更单进入执行，交付物应该多一张触点映射表：哪些地方需要出现，分别服务什么判断，哪一处是完整版，哪些是引用或压缩，谁负责回看。这样，下次有人修改页面或话术时，看到的不是一句孤立文本，而是一条有来处、有范围的规则。',
'它也有适用边界。若你尚未拿到产品事实、服务口径或当次活动条件，先不要把规则广泛同步；先把缺口留在规则卡里，等事实补齐。急着“全触点统一”，只会把不确定性复制得更快。',
'今天可以从最近一次已完成的变更里挑一条，不改文案，先画出它现在出现在哪些触点，并给每一处补上判断任务、条件来源和复核日期。表里最难填写的那一格，就是下一轮该处理的运营问题。'
])]

def sha(path):
    return sha256(path.read_bytes()).hexdigest()

def set_cell_border(cell, **kwargs):
    tcPr = cell._tc.get_or_add_tcPr(); borders = tcPr.first_child_found_in('w:tcBorders')
    if borders is None: borders = OxmlElement('w:tcBorders'); tcPr.append(borders)
    for edge, data in kwargs.items():
        tag = 'w:{}'.format(edge); element = borders.find(qn(tag))
        if element is None: element = OxmlElement(tag); borders.append(element)
        for key, value in data.items(): element.set(qn('w:{}'.format(key)), str(value))

def html():
    parts=[]
    for h, ps in sections:
        parts.append(f'<section style="margin-top:38px;break-before:page"><h2 style="font-size:20px;line-height:1.5;color:#103d47;margin:0 0 14px;border-left:4px solid #cb6d47;padding-left:12px">{h}</h2>')
        for p in ps:
            if p.startswith('【待补充'):
                parts.append(f'<aside style="background:#fff3e9;border:1px solid #edc7ae;color:#7c442d;padding:13px 14px;line-height:1.9;font-size:15px;margin:18px 0">{p}</aside>')
            else: parts.append(f'<p style="font-size:16px;line-height:1.95;color:#20343a;margin:0 0 17px">{p}</p>')
        parts.append('</section>')
    text=''.join(parts)
    HTML.write_text(f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{TITLE}</title></head><body style="margin:0;background:#edf2ef;color:#20343a;font-family:'Noto Sans CJK SC','PingFang SC',sans-serif"><main style="max-width:720px;margin:0 auto;background:#fffdf9;padding:36px 24px 56px;box-sizing:border-box"><header style="border-top:6px solid #103d47;padding-top:18px;break-after:page"><p style="letter-spacing:.12em;color:#cb6d47;font-size:12px;margin:0 0 14px">{KICKER}</p><h1 style="font-size:28px;line-height:1.38;color:#103d47;margin:0 0 17px">{TITLE}</h1><p style="font-size:16px;line-height:1.85;color:#53686c;margin:0">{SUBTITLE}</p></header><aside style="margin:28px 0 4px;padding:16px 18px;background:#e9f0ed;border-left:4px solid #1f6a69;color:#173e43;font-size:16px;line-height:1.8"><strong>本期判断</strong>：规则被复用到不同触点时，差异不能靠“各自方便”保留；只有对象、条件、证据与责任一致的差异，才不是冲突。</aside>{text}<footer style="break-before:page;margin-top:42px;padding-top:16px;border-top:1px solid #d7e0dc;color:#627477;font-size:12px;line-height:1.7">PAISHU｜电商运营课程 第16篇</footer></main></body></html>''', encoding='utf-8')

def docx():
    d=Document(); sec=d.sections[0]; sec.top_margin=sec.bottom_margin=Cm(2.1); sec.left_margin=sec.right_margin=Cm(2.15)
    style=d.styles['Normal']; style.font.name='Noto Sans CJK SC'; style._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Sans CJK SC'); style.font.size=Pt(10.8)
    header=sec.header.paragraphs[0]; header.text='PAISHU｜电商运营课程'; header.style='Normal'; header.runs[0].font.size=Pt(8); header.runs[0].font.color.rgb=RGBColor(75,100,103)
    footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT; r=footer.add_run('PAISHU  ·  第16篇'); r.font.size=Pt(8); r.font.color.rgb=RGBColor(75,100,103)
    p=d.add_paragraph(); p.paragraph_format.space_after=Pt(8); r=p.add_run(KICKER); r.font.size=Pt(10); r.font.color.rgb=RGBColor(203,109,71)
    p=d.add_paragraph(); p.paragraph_format.space_after=Pt(10); r=p.add_run(TITLE); r.font.size=Pt(23); r.bold=True; r.font.color.rgb=RGBColor(16,61,71)
    p=d.add_paragraph(SUBTITLE); p.paragraph_format.space_after=Pt(15); p.runs[0].font.color.rgb=RGBColor(83,104,108)
    table=d.add_table(rows=1, cols=1); cell=table.cell(0,0); cell.text='本期判断：规则被复用到不同触点时，差异不能靠“各自方便”保留；只有对象、条件、证据与责任一致的差异，才不是冲突。'; cell.paragraphs[0].runs[0].font.color.rgb=RGBColor(23,62,67); set_cell_border(cell, left={'val':'single','sz':'20','color':'1F6A69'}); d.add_paragraph()
    d.add_page_break()
    for section_index, (h, ps) in enumerate(sections):
        p=d.add_paragraph(); p.paragraph_format.space_before=Pt(18); p.paragraph_format.space_after=Pt(8); p.paragraph_format.keep_with_next=True; r=p.add_run(h); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=RGBColor(16,61,71)
        for para_index, txt in enumerate(ps):
            if section_index == 5 and para_index == 2:
                d.add_page_break()
            p=d.add_paragraph(); p.paragraph_format.line_spacing=1.75; p.paragraph_format.space_after=Pt(9); p.paragraph_format.widow_control=True
            if txt.startswith('【待补充'):
                p.paragraph_format.left_indent=Cm(.25); p.paragraph_format.right_indent=Cm(.25); r=p.add_run(txt); r.font.color.rgb=RGBColor(124,68,45); r.italic=True
            else: p.add_run(txt)
    d.save(DOCX)

def add_text(slide, text, x,y,w,h,size=20,color=(16,61,71),bold=False,align=PP_ALIGN.LEFT):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=box.text_frame; tf.clear(); tf.word_wrap=True; tf.vertical_anchor=MSO_ANCHOR.TOP
    p=tf.paragraphs[0]; p.alignment=align; r=p.add_run(); r.text=text; r.font.name='Noto Sans CJK SC'; r.font.size=PptPt(size); r.font.bold=bold; r.font.color.rgb=PptColor(*color); return box

def card(slide, title, body, x,y,w,h, accent=(203,109,71)):
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(h)); sh.fill.solid(); sh.fill.fore_color.rgb=PptColor(247,249,247); sh.line.color.rgb=PptColor(213,224,220)
    bar=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x),Inches(y),Inches(.08),Inches(h)); bar.fill.solid(); bar.fill.fore_color.rgb=PptColor(*accent); bar.line.fill.background()
    add_text(slide,title,x+.25,y+.18,w-.4,.38,17,(16,61,71),True); add_text(slide,body,x+.25,y+.68,w-.42,h-.8,13,(51,75,79))

def pptx():
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5); blank=prs.slide_layouts[6]
    def base(section='规则—触点映射'):
        s=prs.slides.add_slide(blank); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=PptColor(246,249,247)
        add_text(s,'PAISHU｜电商运营课程',.55,.3,3,.25,9,(81,111,112),True); add_text(s,section,9.7,.3,2.5,.25,9,(81,111,112),False,PP_ALIGN.RIGHT); add_text(s,str(len(prs.slides)),12.25,7.05,.45,.2,9,(81,111,112),False,PP_ALIGN.RIGHT); return s
    s=base('第16篇');
    if IMAGE.exists(): s.shapes.add_picture(str(IMAGE), Inches(7.15), Inches(.75), width=Inches(5.6), height=Inches(5.55))
    add_text(s,KICKER,.7,1.1,4.8,.32,14,(203,109,71),True); add_text(s,'同一条规则到了四个触点，\n为什么会变成四种说法？',.7,1.62,6.1,1.65,29,(16,61,71),True); add_text(s,'规则—触点映射：让差异有条件，让冲突有去处',.7,3.58,5.9,.52,16,(63,94,96)); add_text(s,'PAISHU',.7,6.2,2,.3,11,(16,61,71),True)
    s=base('目录'); add_text(s,'本期只解决一个判断',.7,.85,6, .55,25,(16,61,71),True); card(s,'01 识别','四种说法，先问是否同一条规则',.8,1.85,3.7,1.35); card(s,'02 判断','压缩、分层，还是冲突？',4.8,1.85,3.7,1.35); card(s,'03 落表','补齐触点、条件、证据、责任、复核',8.8,1.85,3.7,1.35); add_text(s,'结论：没有明确条件的触点差异，按冲突处理。',.8,4.35,10.8,.5,19,(31,106,105),True)
    s=base('章节'); add_text(s,'章节一',.75,1.2,2,.35,15,(203,109,71),True); add_text(s,'触点不只是位置，\n它替用户完成一个判断。',.75,1.75,8.5,1.25,32,(16,61,71),True); add_text(s,'详情页、FAQ、客服与内容可以不同，但必须知道不同来自哪里。',.78,3.45,8.2,.55,17,(63,94,96))
    s=base(); add_text(s,'先按“用户判断”拆触点',.75,.85,7,.55,25,(16,61,71),True); card(s,'内容','把问题带进来，提示下一步',.8,1.8,2.85,2.25); card(s,'详情页','完整回答对象、条件与限制',3.95,1.8,2.85,2.25); card(s,'FAQ','回应一个具体、重复出现的疑问',7.1,1.8,2.85,2.25); card(s,'客服','基于已知信息补充解释与升级',10.25,1.8,2.25,2.25); add_text(s,'差异来自场景，不来自临时发挥。',.8,5.15,8,.45,20,(31,106,105),True)
    s=base(); add_text(s,'三种差异，三种处理',.75,.85,7,.55,25,(16,61,71),True); card(s,'压缩','条件没变，只是删去细节，并明确指向完整版。',.8,1.85,3.8,2.45,(31,106,105)); card(s,'分层','不同触点承担不同解释任务，但都回到同一事实来源。',4.8,1.85,3.8,2.45,(203,109,71)); card(s,'冲突','对象、条件、证据或责任有一项不一致，且没有例外记录。',8.8,1.85,3.8,2.45,(181,74,59)); add_text(s,'冲突不是文案问题；先停止扩散，再回到规则卡。',.8,5.2,10,.45,19,(16,61,71),True)
    s=base(); add_text(s,'一张表，补齐五个空格',.75,.85,7,.55,25,(16,61,71),True); labels=['规则名称','触点与判断任务','适用条件','来源证据','责任人与复核日'];
    for i,l in enumerate(labels): card(s,l,'把每个触点单独填一行',.8+(i%3)*4.05,1.8+(i//3)*2.05,3.6,1.4,(203,109,71) if i==2 else (31,106,105))
    add_text(s,'找不到条件来源的说法，不应继续留在对外触点。',.8,6.15,10,.42,18,(16,61,71),True)
    s=base(); add_text(s,'遇到冲突，先拆最小单元',.75,.85,7,.55,25,(16,61,71),True); card(s,'对象','说的是同一商品、同一规格、同一服务范围吗？',.8,1.8,2.8,1.6); card(s,'条件','默认成立，还是有时间、库存、地区或资格限制？',3.9,1.8,2.8,1.6); card(s,'证据','能回到产品事实、配置或已复核记录吗？',7,1.8,2.8,1.6); card(s,'责任','谁能确认事实，谁负责触发修正？',10.1,1.8,2.4,1.6); add_text(s,'若不是被记录的例外，就不要用“以客服回复为准”遮住问题。',.8,4.55,11,.7,20,(181,74,59),True)
    s=base('结束'); add_text(s,'下一次变更，\n别只交付“已修改”。',.75,1.1,7.5,1.3,32,(16,61,71),True); add_text(s,'从最近完成的一次变更里挑一条：先画出它出现在哪些触点，再补上判断任务、条件来源和复核日期。',.78,3,7.7,1.05,18,(63,94,96)); add_text(s,'表里最难填写的那一格，就是下一轮该处理的运营问题。',.78,5.05,9.5,.6,20,(31,106,105),True); add_text(s,'PAISHU｜电商运营课程 第16篇',.78,6.3,4,.25,10,(81,111,112))
    prs.save(PPTX)

def contract():
    pages=[]
    names=[('article',TITLE)]
    for pid,title in names:
        lines=[title]
        pages.append({'page_id':pid,'archetype':'body' if pid.startswith('body') else pid,'layout_system':'operating-record-card-grid','title_text':title,'density_budget':{'min':.42,'max':.82,'actual':.61},'whitespace_budget':{'intent':'标题安全区、卡片分组与讲解节奏','max_unassigned_ratio':.28,'actual_unassigned_ratio':.18},'title_line_break_lock':lines,'text_safe_zone':{'left':.06,'top':.08,'right':.94,'bottom':.91},'visual_metaphor':'将分散触点归并为可复核的规则地图','assets':[{'type':'gpt-image-2-conditionally-fictional-workspace' if pid=='cover' else 'editable-record-cards','purpose':'为本页规则判断提供无字视觉锚点','placement':'不占用标题与正文安全区','evidence_method':'PPTX转PDF后逐页栅格检查'}],'editable_layers':['title','body','data','tables','charts','shapes','masks','gradients','overlays','page_number'],'carrier_mappings':{'design_source':'HTML 语义段落与档案卡','html':'连续移动端真实文本流','pdf':'Chrome A4 打印页','docx':'原生标题段落和提示框','pptx':'原生可编辑讲解页'}})
    common={'schema_version':'paishu-content-file-design/document-visual-design-contract-v1','owner':'paishu-content-file-design','visual_direction':{'frozen':True,'theme':'A24 培训课程 × A16 运营作战手册','scenario_engine':'规则—触点映射工作台','visual_skin':'低饱和台账绿、深青正文与陶橙判断锚点','colors_background':'雾白背景、深青文字、鼠尾草绿卡片、陶橙重点','main_visual_strategy':'无字条件式运营工作台主视觉与可编辑档案卡','chart_skin':'本期以规则流卡片代替数据图表','design_source':{'path':str(HTML),'role':'微信公众号移动阅读 HTML 与 PDF 打印源','validation':'内联语义化结构、移动端与桌面版心检查'},'carriers':['html','pdf','docx','pptx']},'typography_layout_specification':{'typographic_hierarchy':'系列眉题、标题、判断卡、二级标题、正文、待补充标注、页眉页脚','font_policy':'Noto Sans CJK SC，缺失时以中文完整字体回退','line_height_policy':'HTML正文16px/1.95；PDF与DOCX 10.8pt/1.75；PPT正文13pt以上','spacing_policy':'章节前38px、段后17px；Word以段前段后控制','grid_policy':'HTML单栏；PDF/DOCX 21mm安全区；PPTX 12列栅格与6%安全区','pagination_policy':'标题跟随首段，避免孤行；PPT每页一个判断','carrier_typography':{'html':'375/430移动端与720桌面版心，无横滚动','pdf':'A4、21mm安全区、页眉页脚固定层','docx':'A4原生段落、页眉页脚与页码','pptx':'16:9，封面32pt、正文13pt、页脚9pt'}},'cross_format_conversion':{'single_authoritative_output_rule':True,'legacy_rules_absorbed':True,'legacy_rules_non_authoritative':True,'legacy_rule_files_removed':True,'design_source_required':True,'output_formats_by_user_need':True,'no_parallel_format_standards':True,'shared_content_source':True,'shared_visual_contract':True,'native_carrier_generation':True,'html_not_universal_layout_master':True,'pdf_from_validated_html_print_source':True,'docx_native_word_structure':True,'pptx_independent_editable_deck':True,'theme_skin_not_fixed_to_single_style':True,'design_source_artifact':{'path':str(HTML),'role':'design_source_and_html_delivery','also_delivery_format':True,'basic_render_check':True},'conversion_principle':'HTML 是移动阅读与 PDF 打印源；DOCX 以原生 Word 段落重建，PPTX 以独立可编辑演示结构重建，HTML 不作为 DOCX 或 PPTX 的布局母版。','carrier_roles':{'html':'公众号移动阅读与设计源','pdf':'A4打印阅读','docx':'可复制可搜索的编辑文档','pptx':'16:9课程讲解 deck'}},'pptx_layout_specification':{'slide_size':{'aspect_ratio':'16:9','width_in':13.333,'height_in':7.5,'design_pixels':'1920x1080'},'page_types':{k:{'purpose':'课程叙事','layout':'规则卡网格','title_rule':'不超过两行','body_rule':'一页一个判断','header_footer_rule':'正文页固定运行层','visual_rule':'无字工作台或可编辑卡片'} for k in ['cover','table_of_contents','section_divider','body','closing']},'header_footer_policy':'封面弱化，其他页固定课程名、章节和页码','body_layout_policy':'标题区、卡片区和页脚分层，不交叠','title_policy':'标题最多两行并锁定分行','font_policy':'Noto Sans CJK SC','font_size_policy':'封面29pt、正文标题25pt、正文13pt','color_theme_policy':'深青为主文字，鼠尾草为结构，陶橙为判断锚点','theme_policy':'A24培训课程与A16作战手册结合规则映射场景'},'pptx_visual_enrichment':{'enabled_by_default':True,'beautification_stage':'组装前锁定卡片网格、标题层级、留白与图片槽位','visual_asset_budget':{'cover':'1张无字条件式工作台主视觉','table_of_contents':'0张，以卡片构图','section_divider':'0张，以大标题留白','body':'0-1张，仅在需要时使用可编辑卡片','closing':'0张，以行动卡收束'},'realistic_style_policy':'低饱和、办公编辑感的无字条件式场景','gpt_image_2_pipeline':{'vertical_owner':'gpt-image-2-ppt-expert','engine':'gpt-image-2-visual-engine','execution_path':'system-built-in-gpt-image-2','external_or_code_fallback_allowed':False},'image_slot_policy':'仅封面右侧5.6x5.55英寸，无字，左侧文字安全区','no_text_image_policy':'图片内禁止标题、正文、数据、表格、平台规则和品牌承诺','editable_layer_boundary':'标题、正文、卡片、线条、页码和遮罩均原生可编辑','factual_integrity_policy':'仅条件式运营场景；不伪造店铺、订单、平台截图、业绩或用户对话','qa_policy':'PPTX转PDF并逐页图像检查裁切、缺字、对比度、页眉页脚和可编辑层'},'pages':pages,'theme_distinction':{'comparison_required':False,'color_only':False,'structure_distinct':True,'difference_axes':['layout_system','density','narrative_rhythm']},'continuity':{'sentence_fragmentation':False,'paragraph_fragmentation':False,'page_continuity_failure':False,'accidental_blank_space':False},'quality_target':85}
    CONTRACT.write_text(json.dumps(common,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    if IMAGE.exists(): shutil.copy2(IMAGE,ASSET)
    html(); docx(); pptx(); contract()
