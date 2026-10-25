from pathlib import Path
from html import escape
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import json

base = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /tmp_article14')
base.mkdir(exist_ok=True)
article = {
  'title': '一条改动上线后，运营规则该留在页面里，还是交给下一个人？',
  'subtitle': '电商运营系列第 14 篇｜把一次校正变成可判断、可交接的规则',
  'lead': '当你把一条高频咨询对应的页面表达改掉，事情通常还没有结束。接下来几天，咨询可能少了，也可能只是换了一种问法；客服可能不再重复解释，却开始遇到另一个条件问题。此时最容易发生的，不是改错，而是把一次局部有效的改动，过早当成所有人都该照抄的规则。',
  'sections': [
    ['别把“这次没再被问到”当成规则成立', [
      '第 13 篇讨论过：一条负反馈出现后，不能直接把它翻译成页面指令。要先分清问题落在表达、商品条件，还是服务说明。完成这一步，运营才有资格做单点校正。可很多团队停在这里：页面改完，聊天框安静几天，就把这段文案复制到所有商品页，或者把一句客服解释写成统一话术。',
      '这中间缺了一次判断。咨询暂时变少，只能说明某个观察窗口里，用户没有以原来的方式提出问题。它不能直接证明用户已经理解了，也不能证明同样的表达适用于不同商品、不同购买场景，更不能说明客服、仓配或售后环节已经接住了新的承诺。',
      '规则不是“改过一次的句子”。规则至少要写清它解决什么问题、适用于什么条件、由谁检查、出现什么信号就失效。没有这些边界，所谓沉淀只是把一次偶然的处理，变成下一次排查更困难的历史遗留。'
    ]],
    ['先把改动放回它发生的那个触点', [
      '要判断一条改动是否值得留下，先回到它原本要处理的触点。用户是在看主图时误解、读规格时犹豫、下单前问条件，还是收到商品后发现预期不同？触点不同，规则的归属也不同。把“付款前总有人问是否包含某项服务”改成商品页说明，和把“签收后才发现使用条件”写进售后话术，看上去都在补充信息，实际承担的是两种责任。',
      '前一种主要解决购买前的信息缺口，页面应当承担解释任务；后一种如果来自商品条件本身或履约流程，仅靠补一句说明，可能只是把矛盾往后推。运营需要把同一问题在“看到—理解—下单—收货—求助”之间标出发生时点，再决定这条改动应留在页面、商品规则，还是服务流程里。',
      '这个动作不需要先建复杂看板。把本周重复出现的一类咨询单独拉出，给每条记录标一个发生时点和当前处理位置，就足够看见：你正在修的是用户理解，还是内部交接。'
    ]],
    ['保留规则，靠的不是文案好不好', [
      '一条规则可以保留，通常不是因为它写得顺，而是因为它满足三个条件：问题的位置相对稳定；这次改动确实对准了这个位置；执行它的人能在下一次识别同样的条件。三个条件缺一个，都不宜急着把它升级为通用模板。',
      '例如，页面上补了一句适用条件后，原来集中在购买前的同类提问减少，而新的咨询没有转移到签收后、客服也没有被迫补充另一套解释。这时可以先把它标为“暂留规则”：记录改动位置、要避免的误解、适用商品范围，以及下一次复核时要看的信号。这里的“暂留”很重要，它提醒团队保留观察权，而不是宣布问题已经被永久解决。',
      '【待补充本地案例/数据】如果本店有页面版本、咨询分类或退款备注，可把同一问题在改动前后的发生时点放在一起核对。没有这类材料时，不要用“感觉顺了”替代判断。'
    ]],
    ['该撤回时，撤回的是错误归属，不只是句子', [
      '有些改动看上去减少了问法，实际上让页面变长、条件更难找，或者把本应由商品规则解决的问题塞进了内容里。更常见的是：同类问题从购买前咨询，转移成下单后的确认、签收后的抱怨，甚至客服需要反复解释“页面那句话并不代表你理解的意思”。这不是规则被验证了，而是问题换了入口。',
      '遇到这种情况，最有价值的动作不是继续往页面加补丁，而是撤回这条规则的“通用资格”。保留事实记录：当时改了什么、原来想解决什么、后来出现了什么新信号；同时取消它在其他商品或其他客服话术中的复制。这样做不是否定试验，而是避免一次误归因扩散。',
      '撤回尤其适合两类情况：商品条件本身仍无法被一句话说明；或者同一解释必须依赖客服根据订单、库存、地区、使用方式再确认。前者应回到商品条件和展示结构，后者应被识别为服务流程问题。把两者混在一段详情页文案里，只会让用户以为已经得到确定答复。'
    ]],
    ['什么时候该升级为交接条件', [
      '当一条判断不再由页面编辑一个人完成，它就不该继续被叫作“文案规则”。比如，页面承诺的条件需要客服核对，客服的解释又取决于商品状态、发货安排或售后处理方式；又比如，运营观察到某类误解反复出现，但每次都要先问产品、客服或履约同事才能回答。这时真正缺的不是更长的说明，而是一个可交接的条件。',
      '交接条件要写得像一次工作确认，而不是一句“请及时同步”。至少包含四项：什么信号触发交接；交给谁判断；对方需要返回什么结论；结论如何回写到页面、商品条件或服务说明。它的作用不是增加流程，而是让同一个问题不必每次从聊天记录里重新猜。',
      '例如，不要写“遇到复杂问题找客服”。可以写成：当用户的问题必须结合订单状态或实际履约条件才能回答时，页面不作确定承诺；客服按现行服务说明确认；若同类问题重复出现，再由运营复核页面是否需要补充条件。这里没有虚构时限或部门制度，但已经把触发、判断和回写拆开了。'
    ]],
    ['让规则带着退出条件往前走', [
      '成熟的运营规则，不只告诉人“照着做”，也告诉人“什么时候别再照着做”。为每一条暂留或升级后的规则增加一个退出条件：商品条件变了、页面结构换了、问题从购买前移到购买后、客服解释出现分歧，任何一个信号出现，就回到复核，而不是继续沿用旧版本。',
      '这会让规则变得更短，也更可靠。因为它不再假装覆盖所有情况，只服务于一个明确的触点和条件。运营、商品、客服之间的交接也因此更清楚：谁发现信号，谁判断归属，谁更新版本，谁停止使用旧说法。',
      '本期不建议你立刻建立一整套跨部门流程。先从一条已经改过的页面表达开始：写下它解决的误解、适用条件和退出信号；如果其中任何一项需要另一个角色才能确认，就把它从“页面文案”改名为“待交接规则”。这个小改名，会逼着下一次处理从猜测走向判断。'
    ]]
  ]
}

blocks = [article['title'], article['subtitle'], article['lead']]
for h, ps in article['sections']:
    blocks += [h] + ps
(base/'article.json').write_text(json.dumps(article, ensure_ascii=False, indent=2), encoding='utf-8')

def p_html(text, cls=''):
    if text.startswith('【待补充本地案例/数据】'):
        return f'<aside style="margin:18px 0;padding:12px 14px;background:#f5f6f5;border-left:3px solid #9aa7a0;color:#59645f;font-size:14px;line-height:1.9;">{escape(text)}</aside>'
    return f'<p style="margin:0 0 18px;color:#202725;font-size:16px;line-height:1.95;letter-spacing:0.01em;">{escape(text)}</p>'
html = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"></head><body style="margin:0;background:#ffffff;"><article style="box-sizing:border-box;width:100%;max-width:680px;margin:0 auto;padding:26px 22px 42px;font-family:-apple-system,BlinkMacSystemFont,\'PingFang SC\',\'Noto Sans CJK SC\',\'Microsoft YaHei\',sans-serif;overflow-wrap:anywhere;">']
html += [f'<p style="margin:0 0 12px;color:#55756a;font-size:13px;line-height:1.5;letter-spacing:.08em;">{escape(article["subtitle"])}</p>', f'<h1 style="margin:0 0 20px;color:#13201b;font-size:27px;line-height:1.4;font-weight:700;letter-spacing:-.02em;">{escape(article["title"])}</h1>', f'<p style="margin:0 0 28px;padding:0 0 20px;border-bottom:1px solid #dce5df;color:#405047;font-size:16px;line-height:1.95;">{escape(article["lead"])}</p>']
for h, ps in article['sections']:
    html.append(f'<h2 style="margin:32px 0 14px;color:#183f31;font-size:20px;line-height:1.5;font-weight:700;">{escape(h)}</h2>')
    html.extend(p_html(p) for p in ps)
html.append('</article></body></html>')
(base/'电商运营公众号文章_第14篇.html').write_text(''.join(html), encoding='utf-8')

doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.2); sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)
normal = doc.styles['Normal']; normal.font.name='Noto Sans SC'; normal._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Sans SC'); normal.font.size=Pt(10.8)
normal.paragraph_format.space_after=Pt(9); normal.paragraph_format.line_spacing=1.7
def set_border(paragraph, color='9AA7A0'):
    p = paragraph._p; pPr=p.get_or_add_pPr(); borders=OxmlElement('w:pBdr'); bottom=OxmlElement('w:bottom'); bottom.set(qn('w:val'),'single'); bottom.set(qn('w:sz'),'8'); bottom.set(qn('w:space'),'8'); bottom.set(qn('w:color'),color); borders.append(bottom); pPr.append(borders)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.LEFT; r=p.add_run(article['subtitle']); r.font.name='Noto Sans SC'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Sans SC'); r.font.size=Pt(9.5); r.font.color.rgb=RGBColor(85,117,106)
p=doc.add_paragraph(); r=p.add_run(article['title']); r.font.name='Noto Sans SC'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Sans SC'); r.font.size=Pt(22); r.bold=True; r.font.color.rgb=RGBColor(19,32,27); p.paragraph_format.space_after=Pt(14); set_border(p,'DCE5DF')
p=doc.add_paragraph(article['lead']); p.paragraph_format.space_after=Pt(16); p.paragraph_format.line_spacing=1.75
for h, ps in article['sections']:
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(14); p.paragraph_format.space_after=Pt(8); r=p.add_run(h); r.font.name='Noto Sans SC'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Sans SC'); r.font.size=Pt(15); r.bold=True; r.font.color.rgb=RGBColor(24,63,49)
    for text in ps:
        p=doc.add_paragraph(text); p.paragraph_format.line_spacing=1.7; p.paragraph_format.space_after=Pt(9)
        if text.startswith('【待补充本地案例/数据】'):
            shade=OxmlElement('w:shd'); shade.set(qn('w:fill'),'F2F5F3'); p._p.get_or_add_pPr().append(shade)
            for run in p.runs: run.font.color.rgb=RGBColor(80,94,86); run.font.size=Pt(9.8)
doc.save(base/'电商运营公众号文章_第14篇.docx')
print(base)
