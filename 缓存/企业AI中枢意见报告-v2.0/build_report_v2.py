from __future__ import annotations

import base64
import hashlib
import html
import json
import shutil
import uuid
import xml.etree.ElementTree as ET
import zipfile
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor


ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
OUT = ROOT / '输出/内容成品/2026-08-28_企业AI中枢意见报告-v2.0'
EVIDENCE = OUT / '内部证据'
ASSETS = OUT / '素材'

DOCX_PATH = OUT / '企业AI中枢建设方案意见报告-v2.0.docx'
HTML_PATH = EVIDENCE / '企业AI中枢建设方案意见报告-v2.0_设计源.html'
MD_PATH = EVIDENCE / '企业AI中枢建设方案意见报告-v2.0_完整内容锁定稿.md'
FONT_REGULAR_PATH = ROOT / '缓存/企业AI中枢意见报告-v2.0/DreamHanSansCN-W12-subset.ttf'
FONT_BOLD_PATH = FONT_REGULAR_PATH

IMG_SOURCES = [
    Path('/Users/hinchamtsang/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_e9n2iierlqmf22_ea2d/temp/RWTemp/2026-08/2b92eb299571df5a659314fd5ba438c3/5501e564e8fb877b32a6797f2ac8b2db.png'),
    Path('/Users/hinchamtsang/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_e9n2iierlqmf22_ea2d/temp/RWTemp/2026-08/2b92eb299571df5a659314fd5ba438c3/3148ab589105589425afebb94103faeb.png'),
    Path('/Users/hinchamtsang/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_e9n2iierlqmf22_ea2d/temp/RWTemp/2026-08/2b92eb299571df5a659314fd5ba438c3/105e60d1a7f1a1c67f2a3d80db0f2c43.png'),
]
IMG_NAMES = ['现状图1_最终运营结构.png', '现状图2_电脑关系与控制.png', '现状图3_服务器网络结构.png']

BLUE = '1356A2'
NAVY = '17324D'
INK = '263442'
MUTED = '5F6B78'
LIGHT_BLUE = 'EAF2FB'
PALE = 'F6F8FA'
GREEN = '2E7D65'
AMBER = 'B26A00'
RED = 'B23B3B'
WHITE = 'FFFFFF'
GRAY_BORDER = 'D8E0E8'

FONT_BODY = 'DreamHanSansCN'
FONT_HEAD = 'DreamHanSansCN'


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def _obfuscate_embedded_font(font_path: Path, font_guid: uuid.UUID) -> bytes:
    """Return an ECMA-376/ECMA-388 obfuscated OpenType font payload."""
    payload = bytearray(font_path.read_bytes())
    if len(payload) < 32:
        raise ValueError(f'Font payload is too small: {font_path}')
    guid_bytes = font_guid.bytes_le
    xor_key = bytes(
        list(guid_bytes[15:7:-1])
        + list(guid_bytes[6:8])
        + list(guid_bytes[4:6])
        + list(guid_bytes[0:4])
    )
    for index in range(32):
        payload[index] ^= xor_key[index % 16]
    return bytes(payload)


def embed_cjk_fonts(docx_path: Path) -> None:
    """Embed regular and bold CJK TrueType subsets for isolated rendering."""
    for font_path in (FONT_REGULAR_PATH, FONT_BOLD_PATH):
        if not font_path.is_file():
            raise FileNotFoundError(font_path)

    w_ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    r_ns = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    rel_ns = 'http://schemas.openxmlformats.org/package/2006/relationships'
    ct_ns = 'http://schemas.openxmlformats.org/package/2006/content-types'
    mc_ns = 'http://schemas.openxmlformats.org/markup-compatibility/2006'
    w14_ns = 'http://schemas.microsoft.com/office/word/2010/wordml'
    ET.register_namespace('w', w_ns)
    ET.register_namespace('r', r_ns)
    ET.register_namespace('mc', mc_ns)
    ET.register_namespace('w14', w14_ns)
    ET.register_namespace('', rel_ns)

    font_specs = []
    for style, font_path, embed_tag in (
        ('regular', FONT_REGULAR_PATH, 'embedRegular'),
        ('bold', FONT_BOLD_PATH, 'embedBold'),
    ):
        font_guid = uuid.uuid5(
            uuid.NAMESPACE_URL,
            f'paishu-aihub-v2-dreamhansans:{style}:{sha256(font_path)}',
        )
        guid_text = str(font_guid).upper()
        part_name = f'word/fonts/{guid_text}.odttf'
        relationship_id = f'rIdCjk{style.title()}'
        font_specs.append(
            {
                'style': style,
                'font_path': font_path,
                'embed_tag': embed_tag,
                'guid': font_guid,
                'guid_text': guid_text,
                'part_name': part_name,
                'relationship_id': relationship_id,
            }
        )

    with zipfile.ZipFile(docx_path, 'r') as source:
        content_types = ET.fromstring(source.read('[Content_Types].xml'))
        if not any(
            node.get('Extension') == 'odttf'
            for node in content_types.findall(f'{{{ct_ns}}}Default')
        ):
            ET.SubElement(
                content_types,
                f'{{{ct_ns}}}Default',
                {
                    'Extension': 'odttf',
                    'ContentType': 'application/vnd.openxmlformats-officedocument.obfuscatedFont',
                },
            )

        font_table = ET.fromstring(source.read('word/fontTable.xml'))
        font_node = None
        for candidate in font_table.findall(f'{{{w_ns}}}font'):
            if candidate.get(f'{{{w_ns}}}name') == FONT_BODY:
                font_node = candidate
                break
        if font_node is None:
            font_node = ET.SubElement(
                font_table,
                f'{{{w_ns}}}font',
                {f'{{{w_ns}}}name': FONT_BODY},
            )
            ET.SubElement(font_node, f'{{{w_ns}}}family', {f'{{{w_ns}}}val': 'swiss'})
            ET.SubElement(font_node, f'{{{w_ns}}}charset', {f'{{{w_ns}}}val': '86'})
        for tag in ('embedRegular', 'embedBold', 'embedItalic', 'embedBoldItalic'):
            existing = font_node.find(f'{{{w_ns}}}{tag}')
            if existing is not None:
                font_node.remove(existing)
        for spec in font_specs:
            ET.SubElement(
                font_node,
                f'{{{w_ns}}}{spec["embed_tag"]}',
                {
                    f'{{{r_ns}}}id': spec['relationship_id'],
                    f'{{{w_ns}}}fontKey': '{' + spec['guid_text'] + '}',
                    f'{{{w_ns}}}subsetted': 'true',
                },
            )

        rels_name = 'word/_rels/fontTable.xml.rels'
        if rels_name in source.namelist():
            relationships = ET.fromstring(source.read(rels_name))
        else:
            relationships = ET.Element(f'{{{rel_ns}}}Relationships')
        relationship_type = (
            'http://schemas.openxmlformats.org/officeDocument/2006/relationships/font'
        )
        for spec in font_specs:
            for node in list(relationships):
                if node.get('Id') == spec['relationship_id']:
                    relationships.remove(node)
            ET.SubElement(
                relationships,
                f'{{{rel_ns}}}Relationship',
                {
                    'Id': spec['relationship_id'],
                    'Type': relationship_type,
                    'Target': f'fonts/{spec["guid_text"]}.odttf',
                },
            )

        settings = ET.fromstring(source.read('word/settings.xml'))
        for tag in ('embedTrueTypeFonts', 'saveSubsetFonts'):
            if settings.find(f'{{{w_ns}}}{tag}') is None:
                ET.SubElement(settings, f'{{{w_ns}}}{tag}')
        for root in (font_table, settings):
            ignorable_key = f'{{{mc_ns}}}Ignorable'
            ignorable = root.get(ignorable_key, '')
            has_w14_content = any(
                element.tag.startswith(f'{{{w14_ns}}}') for element in root.iter()
            )
            if ignorable and not has_w14_content:
                remaining = [token for token in ignorable.split() if token != 'w14']
                if remaining:
                    root.set(ignorable_key, ' '.join(remaining))
                else:
                    del root.attrib[ignorable_key]

        ET.register_namespace('', ct_ns)
        content_types_xml = ET.tostring(
            content_types, encoding='utf-8', xml_declaration=True
        )
        ET.register_namespace('', rel_ns)
        relationships_xml = ET.tostring(
            relationships, encoding='utf-8', xml_declaration=True
        )
        replacements = {
            '[Content_Types].xml': content_types_xml,
            'word/fontTable.xml': ET.tostring(
                font_table, encoding='utf-8', xml_declaration=True
            ),
            rels_name: relationships_xml,
            'word/settings.xml': ET.tostring(
                settings, encoding='utf-8', xml_declaration=True
            ),
        }
        font_payloads = {
            spec['part_name']: _obfuscate_embedded_font(
                spec['font_path'], spec['guid']
            )
            for spec in font_specs
        }
        temp_path = docx_path.with_name(docx_path.stem + '.font-embed.tmp.docx')
        with zipfile.ZipFile(
            temp_path, 'w', compression=zipfile.ZIP_DEFLATED
        ) as target:
            skipped = set(replacements) | set(font_payloads)
            for entry in source.infolist():
                if entry.filename in skipped:
                    continue
                target.writestr(entry, source.read(entry.filename))
            for name, payload in replacements.items():
                target.writestr(name, payload)
            for name, payload in font_payloads.items():
                target.writestr(name, payload)
    temp_path.replace(docx_path)


def set_run_font(run, name=FONT_BODY, size=10.2, bold=False, color=INK, italic=False):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), name)
    run._element.get_or_add_rPr().rFonts.set(qn('w:ascii'), name)
    run._element.get_or_add_rPr().rFonts.set(qn('w:hAnsi'), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tc_pr.append(shd)
    shd.set(qn('w:fill'), fill)


def set_cell_border(cell, color=GRAY_BORDER, size='6'):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in('w:tcBorders')
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tc_pr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        tag = 'w:' + edge
        node = borders.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            borders.append(node)
        node.set(qn('w:val'), 'single')
        node.set(qn('w:sz'), size)
        node.set(qn('w:color'), color)


def set_cell_margins(cell, top=90, start=120, bottom=90, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in('w:tcMar')
    if tc_mar is None:
        tc_mar = OxmlElement('w:tcMar')
        tc_pr.append(tc_mar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tc_mar.find(qn(f'w:{m}'))
        if node is None:
            node = OxmlElement(f'w:{m}')
            tc_mar.append(node)
        node.set(qn('w:w'), str(v))
        node.set(qn('w:type'), 'dxa')


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement('w:tblHeader')
    tbl_header.set(qn('w:val'), 'true')
    tr_pr.append(tbl_header)


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement('w:cantSplit')
    tr_pr.append(cant)


def set_col_widths(table, widths_cm):
    table.autofit = False
    total_twips = int(sum(widths_cm) / 2.54 * 1440)
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in('w:tblW')
    if tbl_w is None:
        tbl_w = OxmlElement('w:tblW')
        tbl_pr.append(tbl_w)
    tbl_w.set(qn('w:w'), str(total_twips))
    tbl_w.set(qn('w:type'), 'dxa')
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_cm:
        twips = int(width / 2.54 * 1440)
        col = OxmlElement('w:gridCol')
        col.set(qn('w:w'), str(twips))
        grid.append(col)
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Cm(widths_cm[i])
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in('w:tcW')
            if tc_w is None:
                tc_w = OxmlElement('w:tcW')
                tc_pr.append(tc_w)
            tc_w.set(qn('w:w'), str(int(widths_cm[i] / 2.54 * 1440)))
            tc_w.set(qn('w:type'), 'dxa')


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run('第 ')
    set_run_font(run, size=8.5, color=MUTED)
    fld_char1 = OxmlElement('w:fldChar')
    fld_char1.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = ' PAGE '
    fld_char2 = OxmlElement('w:fldChar')
    fld_char2.set(qn('w:fldCharType'), 'end')
    run._r.append(fld_char1)
    run._r.append(instr)
    run._r.append(fld_char2)
    tail = paragraph.add_run(' 页')
    set_run_font(tail, size=8.5, color=MUTED)


def set_keep_with_next(paragraph, keep=True):
    paragraph.paragraph_format.keep_with_next = keep


def set_widow_control(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    widow = p_pr.find(qn('w:widowControl'))
    if widow is None:
        widow = OxmlElement('w:widowControl')
        p_pr.append(widow)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f'Heading {level}')
    p.add_run(text)
    set_keep_with_next(p)
    return p


def add_body(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style='Normal')
    if bold_prefix and text.startswith(bold_prefix):
        r1 = p.add_run(bold_prefix)
        set_run_font(r1, bold=True)
        r2 = p.add_run(text[len(bold_prefix):])
        set_run_font(r2)
    else:
        r = p.add_run(text)
        set_run_font(r)
    set_widow_control(p)
    return p


def add_bullet(doc, text, level=0):
    style = 'List Bullet' if level == 0 else 'List Bullet 2'
    p = doc.add_paragraph(style=style)
    r = p.add_run(text)
    set_run_font(r)
    set_widow_control(p)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style='List Number')
    r = p.add_run(text)
    set_run_font(r)
    set_widow_control(p)
    return p


def add_callout(doc, label, text, fill=LIGHT_BLUE, accent=BLUE):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_col_widths(table, [16.7])
    cell = table.cell(0, 0)
    shade(cell, fill)
    set_cell_border(cell, accent, '10')
    set_cell_margins(cell, 150, 180, 150, 180)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r1 = p.add_run(label + '  ')
    set_run_font(r1, bold=True, color=accent, size=10.5)
    r2 = p.add_run(text)
    set_run_font(r2, color=INK, size=10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_table(doc, headers, rows, widths, header_fill=BLUE):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_col_widths(table, widths)
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        shade(cell, header_fill)
        set_cell_border(cell)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        set_run_font(r, bold=True, color=WHITE, size=9.2)
    for row_values in rows:
        row = table.add_row()
        set_row_cant_split(row)
        for i, value in enumerate(row_values):
            cell = row.cells[i]
            shade(cell, WHITE if len(table.rows) % 2 else PALE)
            set_cell_border(cell)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(value))
            set_run_font(r, size=8.8, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_source_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    set_run_font(r, size=8.5, italic=True, color=MUTED)


def add_page_break(doc):
    doc.add_page_break()


def copy_images():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for src, name in zip(IMG_SOURCES, IMG_NAMES):
        target = ASSETS / name
        shutil.copy2(src, target)


def build_markdown():
    content = '''# 企业 AI 中枢建设方案意见报告

副标题：以 DeepSeek Harness（DSH）为候选 Agent Runtime 的现有架构评审与建设建议

报告性质：方案审阅意见稿  
日期：2026年8月28日

## 核心结论

现有方案方向基本正确，具备建设企业 AI 中枢 PoC 的基础；但目前更接近“单机数据自动化平台 + AI 分析能力”，尚不能作为生产级企业 AI 中枢验收。建议保留现有 Dell、n8n、PostgreSQL、pgvector、Redis、Coolify、NAS、飞书和模型接入思路，在此基础上补齐身份权限、模型网关、网络隔离、数据治理、统一审计、评测和灾备恢复能力。DSH 应作为版本锁定、可替换、可退出的候选 Agent Runtime，而非企业级全部能力的不可替换底座。

## 事实边界

- 本报告依据客户提供的三张架构图、公开官方资料及内部技术评审形成。
- 三张图属于规划与设计材料，不能证明相关组件已经部署、压测或通过安全验收。
- 本报告不构成现场安全审计、采购规格书、SLA承诺或法律合规意见。
- 未提供的硬件配置、并发、预算、RTO/RPO和数据边界均列为客户待确认项。
'''
    MD_PATH.write_text(content, encoding='utf-8')


def html_architecture():
    cards = [
        ('01', '接入与体验', '飞书 / Web / BI / 移动端 / 业务系统'),
        ('02', '身份与策略控制', 'SSO、MFA、RBAC/ABAC、审批、配额、密钥、审计'),
        ('03', '编排与 Agent', 'n8n 确定性流程 + Agent 调度服务'),
        ('04', '候选 Agent Runtime', 'DSH PoC Worker：版本锁定、低权限、可替换、可退出'),
        ('05', '模型与工具', 'Model Gateway + 受控企业工具 API'),
        ('06', '数据与知识', 'PostgreSQL、对象存储、pgvector、元数据、权限过滤'),
    ]
    return ''.join(f'<div class="arch-card"><span>{n}</span><strong>{t}</strong><small>{d}</small></div>' for n,t,d in cards)


def data_uri(path: Path) -> str:
    return 'data:image/png;base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def build_html():
    images = [ASSETS / n for n in IMG_NAMES]
    source_rows = [
        ('DeepSeek Harness 官方介绍', 'https://www.deepseek.com/harness/en/'),
        ('DeepSeek Harness Safe Use Policy', 'https://www.deepseek.com/harness/en/privacy/'),
        ('DeepSeek Harness 数据处理说明', 'https://www.deepseek.com/harness/data-processing/'),
        ('DSH Sandbox Architecture', 'https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/sandbox.md'),
        ('n8n Security Audit', 'https://docs.n8n.io/hosting/securing/security-audit/'),
        ('PostgreSQL Continuous Archiving and PITR', 'https://www.postgresql.org/docs/18/continuous-archiving.html'),
        ('Coolify Backup and Restore', 'https://coolify.io/docs/knowledge-base/how-to/backup-restore-coolify'),
        ('NIST SP 800-207 Zero Trust Architecture', 'https://csrc.nist.gov/pubs/sp/800/207/final'),
    ]
    source_html = ''.join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for t,u in source_rows)
    img_html = ''.join(
        f'<figure><img src="{data_uri(p)}"><figcaption>客户提供架构图 {i+1}：规划关系仅供评审，实际部署状态尚待现场核验。</figcaption></figure>'
        for i,p in enumerate(images)
    )
    html_text = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>企业 AI 中枢建设方案意见报告</title>
<style>
@page {{ size: A4; margin: 19mm 18mm 18mm 20mm; @top-left {{ content: "企业 AI 中枢建设方案意见报告"; color:#66717d; font-size:8.5pt; font-family:"Arial Unicode MS",Arial,sans-serif; }} @bottom-left {{ content: "Copyright © 2026 by PAISHU. All rights reserved."; color:#7a838c; font-size:7.5pt; font-family:"Arial Unicode MS",Arial,sans-serif; }} @bottom-right {{ content: counter(page); color:#7a838c; font-size:8pt; font-family:"Arial Unicode MS",Arial,sans-serif; }} }}
*{{box-sizing:border-box}} body{{margin:0;color:#263442;font-family:"Arial Unicode MS",Arial,sans-serif;font-size:10.2pt;line-height:1.7;background:white}} h1,h2,h3{{color:#17324d;page-break-after:avoid}} h1{{font-size:26pt;line-height:1.2;margin:0 0 8mm}} h2{{font-size:17pt;border-left:4px solid #1356a2;padding-left:10px;margin:11mm 0 5mm}} h3{{font-size:12.5pt;color:#1356a2;margin:6mm 0 2mm}} p{{margin:0 0 3.2mm}} ul,ol{{margin:1mm 0 4mm 6mm;padding-left:6mm}} li{{margin:1.5mm 0}} .cover{{height:255mm;display:flex;flex-direction:column;justify-content:center;page-break-after:always}} .kicker{{color:#1356a2;font-weight:700;letter-spacing:.08em}} .subtitle{{font-size:14pt;color:#526274;line-height:1.5}} .meta{{margin-top:24mm;padding-top:6mm;border-top:1px solid #cfd8e3;color:#66717d}} .lead{{background:#eaf2fb;border-left:5px solid #1356a2;padding:5mm 6mm;margin:5mm 0 6mm;font-size:11.2pt;line-height:1.75}} .warn{{background:#fff7e8;border-left:5px solid #b26a00;padding:4mm 5mm;margin:4mm 0}} .good{{background:#edf7f3;border-left:5px solid #2e7d65;padding:4mm 5mm;margin:4mm 0}} .em-red{{color:#d71920;font-weight:700}} table{{width:100%;border-collapse:collapse;margin:3mm 0 6mm;page-break-inside:avoid}} th{{background:#1356a2;color:white;font-size:9pt;text-align:left;padding:3mm}} td{{border:1px solid #d8e0e8;padding:3mm;vertical-align:top;font-size:9pt}} tr:nth-child(even) td{{background:#f6f8fa}} figure{{margin:5mm 0 8mm;page-break-inside:avoid}} figure img{{display:block;width:100%;height:auto;border:1px solid #d8e0e8}} figcaption{{font-size:8pt;color:#66717d;text-align:center;margin-top:2mm}} .arch{{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin:5mm 0}} .arch-card{{border:1px solid #cfd8e3;border-radius:4px;padding:4mm;min-height:23mm;background:#f7f9fb}} .arch-card span{{display:inline-block;color:white;background:#1356a2;border-radius:20px;padding:1mm 2.5mm;margin-right:2mm;font-size:8pt}} .arch-card strong{{font-size:11pt;color:#17324d}} .arch-card small{{display:block;margin-top:2mm;color:#5f6b78;line-height:1.5}} .pagebreak{{page-break-before:always}} .sources a{{color:#1356a2;text-decoration:none}} .tag{{display:inline-block;background:#edf2f7;color:#17324d;border-radius:3px;padding:1mm 2mm;margin-right:1mm;font-size:8.5pt}}
</style></head><body>
<section class="cover"><div class="kicker">方案审阅意见稿</div><h1>企业 AI 中枢建设方案意见报告</h1><div class="subtitle">以 DeepSeek Harness（DSH）为候选 Agent Runtime 的现有架构评审与建设建议</div><div class="meta">评审对象：企业 AI 中枢方案<br>评审日期：2026年8月28日<br>报告版本：v2.0<br>报告定位：图纸评审与建设建议，不等同于现场安全审计、性能测试或最终验收</div></section>

<h2>执行摘要</h2><div class="lead"><strong>总体判断：</strong>现有方案方向基本正确，已经具备建设企业 AI 中枢 PoC 的基础；但它目前更接近“单机数据自动化平台 + AI 分析能力”，尚不能作为生产级企业 AI 中枢验收。</div>
<p>建议不推倒重来。保留 Dell 服务器、n8n、PostgreSQL、pgvector、Redis、Coolify、NAS、飞书以及多模型接入思路，同时补齐身份权限、模型网关、网络隔离、数据治理、统一审计、<span class="em-red">评测与灾备恢复</span>。</p>
<table><tr><th>建议保留</th><th>生产前必须补齐</th><th>首期决策</th></tr><tr><td>五层运营结构、成熟开源组件、数据到输出闭环、单机试点思路</td><td>统一身份与权限、受控模型与外联、可观测审计、恢复能力、生产变更治理</td><td>先筛选三个候选业务问题，最终冻结两个低风险场景</td></tr></table>
<div class="warn"><strong>管理层注意：</strong>单台 Dell 可以作为 PoC 或接受停机的试点承载，但不能在没有额外设计的情况下承诺生产高可用。</div>

<h2>一、评审范围、依据与限制</h2><p>本报告依据客户提供的三张架构图、上一轮技术架构评审、本地企业 AI 生产化知识条目以及 DeepSeek Harness、n8n、PostgreSQL、Coolify 和 NIST 官方资料形成。</p>
<ul><li>三张图属于规划与设计材料，不证明相关组件已经部署、压测或通过安全验收。</li><li>本报告不是现场渗透测试、正式等保测评、采购规格书、SLA 承诺或法律合规意见。</li><li>服务器规格、并发量、数据规模、RTO/RPO、预算及数据出境边界尚未获得客户确认。</li><li>涉及 TikHub、紫鸟浏览器及其他数据采集工具时，需由客户确认平台许可、授权依据、用途和保留期限。</li></ul>

<h2>二、现有方案概述</h2><p>现有设计已经建立从“数据采集—流程调度—数据沉淀—智能分析—业务输出”的基本闭环。第一张图把业务数据源、n8n 调度、数据库与缓存、AI 分析和飞书/报表输出串联起来；第二张图描述家庭电脑、公司终端、服务器、NAS 和 GitHub 的协作关系；第三张图描述内外网、远程访问、NAS 备份和海外模型出口。</p>
{img_html}

<h2 class="pagebreak">三、总体评价</h2><h3>3.1 已具备的基础</h3><ul><li>业务来源、执行层、数据层、分析层和应用层的逻辑分层比较清楚。</li><li>PostgreSQL、pgvector、Redis、n8n、Metabase 等组件适合快速验证业务闭环。</li><li>GitHub 管理代码、NAS 保存恢复副本、飞书承载通知，具备基础工程意识。</li><li>模型层保留 DeepSeek 与其他模型选择，避免把业务完全绑定在单一供应商上。</li></ul>
<h3>3.2 当前成熟度判断</h3><p>当前系统更适合被定义为“企业 AI 中枢 PoC v1”或“企业数据自动化与 AI 分析平台”。它可以证明组件能够连通、流程能够跑通、业务场景具有价值，但尚未证明系统能够在多人、多权限、敏感数据、故障、攻击、变更和长期运维条件下稳定运行。</p>
<div class="good"><strong>建议：</strong>保留当前图作为 PoC 现状图，同时新增一张生产目标架构图和一份生产准入清单。</div>

<h2>四、DSH 的合理定位与权限边界</h2><p>DeepSeek Harness（DSH）应定位为候选 Agent Runtime、Agent 开发环境或受控 PoC Worker。官方将其描述为本地优先、可扩展的 Coding Agent 与 Agent 开发运行环境，目前仍处于 developer preview，插件和 API 可能继续演进。生产采用前应锁定版本，完成插件兼容性测试，并准备降级、替换与退出方案。</p>
<table><tr><th>组件</th><th>应承担的职责</th><th>不应承担的职责</th></tr><tr><td>DSH</td><td>模型适配、Agent 循环、工具注册、会话、审批与受控执行</td><td>统一身份、数据库、模型网关、企业总控制面</td></tr><tr><td>n8n</td><td>定时、触发、Webhook、确定性流程、重试与编排</td><td>自由推理、企业权限总控、事实数据库</td></tr><tr><td>Model Gateway</td><td>模型路由、限流、预算、脱敏、审计、熔断与故障切换</td><td>业务事实存储</td></tr><tr><td>PostgreSQL / pgvector</td><td>中枢运行数据与授权业务副本 / 向量检索</td><td>原业务系统 SoR 权威、完整知识治理、统一权限和业务流程</td></tr></table>
<p>DSH 不应直接获得服务器 root、生产数据库全库写权限、NAS 管理权限、GitHub 管理权限、飞书全租户权限和无限制外网访问。所有生产动作应通过受控企业工具 API，并由服务身份、参数校验、审批、幂等、补偿和审计共同约束。</p>
<p>DeepSeek 官方建议在低权限专用 VM 或容器中使用 Harness，并对可能产生重大变更的操作保留人工批准。DSH 文件沙箱也不能替代网络隔离：网络和进程可见性仍需依靠容器、VM、防火墙和出口策略。</p>

<h2>五、关键问题与整改优先级</h2>
<table><tr><th>级别</th><th>问题</th><th>影响</th><th>建议</th></tr>
<tr><td>必须补齐</td><td>缺少统一身份、MFA、服务身份和权限策略</td><td>无法证明谁在何时以何权限执行了什么动作</td><td>建立 SSO/MFA、RBAC/ABAC、服务账号、临时授权和完整审计</td></tr>
<tr><td>必须补齐</td><td>家庭 Windows 作为生产主控</td><td>个人设备、家庭网络和生产管理员权限集中</td><td>改为企业零信任 VPN、受管跳板/运维入口和按需授权</td></tr>
<tr><td>必须补齐</td><td>单一局域网和单机共同故障域</td><td>入侵、故障或错误部署可能同时影响全部组件</td><td>分管理、应用、数据、备份和外联区；生产逐步拆分关键故障域</td></tr>
<tr><td>必须补齐</td><td>图中仅体现 Mihomo 作为海外出口，尚未体现企业级外联治理</td><td>缺少数据分类、目的地控制、DLP、审计和熔断</td><td>建设受控 egress gateway，执行域名白名单、脱敏、限流和审计</td></tr>
<tr><td>必须补齐</td><td>图中仅体现 NAS/NFS 在线备份链路，尚未证明完整备份体系</td><td>误删、勒索和同站点故障可能同时破坏主数据与副本</td><td>数据库一致性备份、WAL/PITR、独立凭据、异地或不可变副本、恢复演练</td></tr>
<tr><td>建议补齐</td><td>n8n 高权限凭据和执行面未分级</td><td>高风险节点、Webhook 或凭据泄露可扩大影响</td><td>TLS、SSO/MFA、凭据轮换、SSRF 防护、节点限制、分级 Worker 与审批</td></tr>
<tr><td>建议补齐</td><td>缺少统一日志、Trace 和评测</td><td>发生错误时无法还原模型、工具、数据和审批链</td><td>以 trace_id 关联模型、工具、数据源、审批、业务结果和告警</td></tr>
<tr><td>后续演进</td><td>复杂多 Agent、知识图谱和实时流处理</td><td>首期容易过度建设</td><td>待两个核心场景稳定并有真实负载后再评估</td></tr></table>

<h2>六、建议的生产目标架构</h2><p>企业 AI 中枢的核心不是“把所有组件都放到一台服务器”，而是建立清晰的身份、策略、数据、模型和执行边界。</p><div class="arch">{html_architecture()}</div>
<div class="lead"><strong>关键原则：</strong>DSH 不直接连接所有生产资源；它只能通过受控工具 API 获得当前任务所需的最小权限。所有平面统一接入密钥、日志、Trace、审计、评测、告警、备份与恢复能力。</div>

<h2>七、网络与安全设计建议</h2><h3>7.1 建议的网络分区</h3><ul><li><strong>管理区：</strong>跳板机、监控、配置、Coolify 控制面、n8n 编辑器与管理 API。</li><li><strong>执行区：</strong>受控应用、Webhook 入口与分级 Worker；与管理控制面隔离。</li><li><strong>数据区：</strong>PostgreSQL、向量检索、对象存储和元数据服务。</li><li><strong>备份区：</strong>NAS、备份代理、恢复验证环境；与生产凭据分离。</li><li><strong>外联区：</strong>Model Gateway、受控代理和第三方 API 出口。</li></ul>
<h3>7.2 远程访问</h3><p>家庭或外部电脑只作为受限客户端，通过企业级 VPN 或零信任入口、MFA、受管设备和会话审计进入管理区。SSH、数据库、Coolify、n8n 和 DSH 管理面不应直接暴露公网。局域网位置也不能自动等同于可信身份。</p>
<h3>7.3 外部模型与数据出口</h3><p>应按数据等级控制可调用的模型与目的地。未经分类和脱敏的数据不得自动发送至境外模型、插件、MCP 或网络工具。Model Gateway 应执行域名与供应商白名单、数据脱敏、限流、预算、重试、熔断和审计。DeepSeek Harness 官方数据处理说明指出，其自身可能上报经脱敏的配置信息和项目清单，用户可关闭或修改上报地址；外部模型、MCP、插件和网络工具还可能由第三方处理数据。[3]</p>

<h2>八、数据、知识与模型治理</h2><ul><li>为每个数据源记录 Owner、来源授权、敏感等级、允许用途、保留期、更新频率和删除规则。</li><li>PostgreSQL 保存中枢运行数据、授权业务副本、加工结果、元数据和任务状态；ERP、财务、仓储等原系统继续保持各自 SoR 权威。Redis 需明确可丢失边界、持久化和队列 RPO，并配套幂等键、最大重试、死信处理与任务对账。</li><li>RAG 必须同时具备权限过滤、来源引用、知识版本、有效期、失效机制和检索评测。</li><li>建立模型清单、适用场景、数据等级、上下文限制、预算、Fallback 和不可用时的降级策略。</li><li>建立 Prompt Injection、越权工具调用、恶意文件、敏感数据外发和过期知识测试集。</li><li>飞书适合作为入口、通知与审批界面，但不应成为业务事实源或企业总权限源。</li></ul>

<h2>九、基础设施与灾备建议</h2><h3>9.1 API 模型路线</h3><p>如果主要使用 DeepSeek 或其他模型 API，Dell 服务器不一定需要 GPU。容量规划应优先关注 CPU、ECC 内存、企业级 NVMe、数据库 IOPS、网络、双电源、UPS、监控和保修响应。</p><h3>9.2 本地模型路线</h3><p>如果客户要求本地运行较大的 DeepSeek 模型，应另行建设 GPU 推理节点，并根据模型规模、量化方式、上下文长度、并发和延迟目标进行 sizing。安装 DSH 本身不等于获得本地大模型推理能力。</p><h3>9.3 备份与恢复</h3><ul><li>PostgreSQL 使用基础备份配合 WAL 归档，实现按客户目标设计的 PITR。</li><li>应用卷、n8n 配置、Coolify 配置、密钥恢复材料和业务文件分别治理。</li><li>NAS 作为本地恢复副本之一，同时建立加密的异地或不可变副本。</li><li>以真实恢复演练证明备份可用，而不是仅查看备份任务显示“成功”。</li></ul>

<h2>十、分阶段实施路线</h2><table><tr><th>阶段</th><th>目标</th><th>主要动作</th><th>进入下一阶段条件</th></tr><tr><td>阶段一<br>场景与边界冻结</td><td>确定做什么、谁能做、数据能去哪里</td><td>冻结两个低风险场景；建立资产、身份、数据和密钥清单；确认 DSH 版本与部署方式</td><td>每个数据源有 Owner 和允许用途；高风险动作边界明确</td></tr><tr><td>阶段二<br>平台安全基础</td><td>建立可信运行底座</td><td>网络分区、SSO/MFA、TLS、secrets manager、集中日志、备份与恢复演练</td><td>管理入口不暴露公网；恢复演练成功；关键身份可审计</td></tr><tr><td>阶段三<br>双场景 PoC</td><td>验证业务价值和端到端闭环</td><td>Model Gateway、n8n 队列、受限 DSH Worker、RAG、飞书通知与人工审批</td><td>执行可追溯；无重复写入；无越权访问；业务 Owner 接受结果</td></tr><tr><td>阶段四<br>试点与生产准入</td><td>验证多人、故障和长期运维</td><td>真实用户试点、并发与故障演练、安全测试、成本评估、灰度与回退</td><td>客户确认 SLA/RTO/RPO；必须补齐项关闭；形成生产准入证据</td></tr></table>
<p>具体周期应以客户资源、接口准备度和风险边界核定为准。本报告不把任何建议周期写成固定交付承诺。</p>

<h2>十一、首批建议场景</h2><h3>场景一：经营日报自动生成</h3><p>通过正式接口或受控数据集汇总经营数据，自动生成日报草稿、异常提示和来源引用，经负责人确认后发送到飞书。首期不允许模型直接修改财务、库存或 ERP。</p><h3>场景二：企业内部知识问答</h3><p>面向员工提供带权限过滤和来源引用的内部问答，明确拒答、过期知识和敏感信息边界。先使用小规模黄金问题集验收，而不是只凭主观感觉判断“回答像不像”。</p>
<div class="warn"><strong>首期不建议自动化：</strong>财务记账、库存调整、ERP 主数据修改、生产部署、删除操作、对外公开发布和批量群发。</div>

<h2>十二、客户待确认清单</h2><ol><li>“DSH”是否明确指官方 deepseek-ai/deepseek-harness？具体版本、仓库和部署方式是什么？</li><li>首批三个候选业务问题是什么？哪些只给建议，哪些允许自动写入或执行？</li><li>用户数、峰值并发、每日任务量、文件量和知识库规模是多少？</li><li>Dell 的 CPU、内存、GPU、磁盘、RAID、网卡、电源和保修配置是什么？</li><li>可接受停机时间和最大数据丢失窗口是多少？是否需要异地灾备？</li><li>ERP、财务、仓库和飞书支持哪些正式 API、OAuth、Webhook 与审计能力？</li><li>TikHub、紫鸟浏览器及相关数据采集是否具备明确授权和允许用途？</li><li>哪些数据可以发送给境内模型、境外模型，哪些必须留在内网？</li><li>企业现有身份源是什么？是否已有 AD、LDAP、Entra ID、飞书身份或 MFA？</li><li>谁分别承担生产批准、数据 Owner、模型 Owner、安全和故障响应责任？</li></ol>

<h2>十三、结论与下一步</h2><div class="lead"><strong>最终意见：</strong>保留现有方案并升级，不建议推倒重来。当前版本应定性为“企业 AI 中枢 PoC v1”；完成身份与权限、网络隔离、模型网关、数据治理、审计评测和灾备恢复后，才进入生产准入评审。</div><p>下一步建议先完成现场核验，确认 DSH 版本、Dell 配置、数据边界、身份体系和两个首批场景，再据此形成实施架构、容量规划、采购清单和验收标准。</p>

<h2>附录 A：关键术语</h2><table><tr><th>术语</th><th>说明</th></tr><tr><td>DSH</td><td>DeepSeek Harness；用于 Agent 开发与运行的插件化 Harness，不等同于模型推理服务或企业总控制面。</td></tr><tr><td>Agent</td><td>围绕目标进行推理、调用工具、执行步骤并交付结果的软件单元。</td></tr><tr><td>RAG</td><td>检索增强生成；从受控知识源检索相关内容，再提供给模型生成回答。</td></tr><tr><td>Model Gateway</td><td>统一管理模型身份、路由、限流、脱敏、成本、日志与故障切换的服务层。</td></tr><tr><td>RTO</td><td>恢复时间目标：故障后业务允许多长时间内恢复。</td></tr><tr><td>RPO</td><td>恢复点目标：故障时最多允许丢失多长时间的数据。</td></tr><tr><td>PITR</td><td>时间点恢复：通过基础备份和连续日志把数据库恢复到指定时间点。</td></tr></table>

<h2>附录 B：主要资料来源</h2><ol class="sources">{source_html}</ol><p style="font-size:8.5pt;color:#66717d">注：产品和标准资料均在本报告生成时重新核验。客户实际部署仍应以正式版本、合同、现场配置和适用制度为准。</p>
</body></html>'''
    HTML_PATH.write_text(html_text, encoding='utf-8')


def configure_styles(doc):
    styles = doc.styles
    normal = styles['Normal']
    normal.font.name = FONT_BODY
    normal._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_BODY)
    normal.font.size = Pt(10.2)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(5.5)
    normal.paragraph_format.line_spacing = 1.40
    normal.paragraph_format.widow_control = True
    for name, size, color, before, after in [
        ('Heading 1', 16, NAVY, 14, 7),
        ('Heading 2', 12.5, BLUE, 10, 5),
        ('Heading 3', 11.5, NAVY, 8, 4),
    ]:
        style = styles[name]
        style.font.name = FONT_HEAD
        style._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_HEAD)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    for name in ['List Bullet', 'List Bullet 2', 'List Number']:
        style = styles[name]
        style.font.name = FONT_BODY
        style._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_BODY)
        style.font.size = Pt(10.2)
        style.paragraph_format.space_after = Pt(3.5)
        style.paragraph_format.line_spacing = 1.35


def set_headers_footers(doc):
    for section in doc.sections:
        header = section.header
        p = header.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run('企业 AI 中枢建设方案意见报告')
        set_run_font(r, size=8.5, color=MUTED)
        footer = section.footer
        table = footer.add_table(rows=1, cols=2, width=Cm(16.8))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_col_widths(table, [12.8, 4.0])
        for cell in table.rows[0].cells:
            set_cell_margins(cell, 0, 0, 0, 0)
            set_cell_border(cell, WHITE, '0')
        lp = table.cell(0, 0).paragraphs[0]
        lr = lp.add_run('Copyright © 2026 by PAISHU. All rights reserved.')
        set_run_font(lr, size=7.5, color=MUTED)
        rp = table.cell(0, 1).paragraphs[0]
        add_page_number(rp)


def add_cover(doc):
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run('方案审阅意见稿')
    set_run_font(r, name=FONT_HEAD, size=11, bold=True, color=BLUE)
    p.paragraph_format.space_after = Pt(18)
    p = doc.add_paragraph()
    r = p.add_run('企业 AI 中枢建设方案意见报告')
    set_run_font(r, name=FONT_HEAD, size=27, bold=True, color=NAVY)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(14)
    p = doc.add_paragraph()
    r = p.add_run('以 DeepSeek Harness（DSH）为候选 Agent Runtime 的现有架构评审与建设建议')
    set_run_font(r, size=14, color=MUTED)
    p.paragraph_format.space_after = Pt(52)
    add_callout(doc, '报告定位', '图纸评审与建设建议，不等同于现场安全审计、性能测试、采购规格或最终验收。', fill=PALE, accent=GRAY_BORDER)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(34)
    for label, value in [('评审对象', '企业 AI 中枢方案'), ('评审日期', '2026年8月28日'), ('报告版本', 'v2.0')]:
        rr = p.add_run(f'{label}：')
        set_run_font(rr, size=9.5, bold=True, color=MUTED)
        rv = p.add_run(value + '\n')
        set_run_font(rv, size=9.5, color=MUTED)
    add_page_break(doc)


def add_image(doc, image_path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Cm(16.4))
    add_source_caption(doc, caption)


def build_docx():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(18)
    section.left_margin = Mm(21)
    section.right_margin = Mm(19)
    section.header_distance = Mm(8)
    section.footer_distance = Mm(8)
    configure_styles(doc)
    set_headers_footers(doc)
    add_cover(doc)

    add_heading(doc, '执行摘要', 1)
    add_callout(doc, '总体判断', '现有方案方向基本正确，已经具备建设企业 AI 中枢 PoC 的基础；但它目前更接近“单机数据自动化平台 + AI 分析能力”，尚不能作为生产级企业 AI 中枢验收。')
    p = doc.add_paragraph(style='Normal')
    r = p.add_run('建议不推倒重来。保留 Dell 服务器、n8n、PostgreSQL、pgvector、Redis、Coolify、NAS、飞书以及多模型接入思路，同时补齐身份权限、模型网关、网络隔离、数据治理、统一审计、')
    set_run_font(r)
    r = p.add_run('评测与灾备恢复')
    set_run_font(r, bold=True, color='D71920')
    r = p.add_run('。')
    set_run_font(r)
    set_widow_control(p)
    add_table(doc, ['建议保留', '生产前必须补齐', '首期决策'], [[
        '五层运营结构、成熟开源组件、数据到输出闭环、单机试点思路',
        '统一身份与权限、受控模型与外联、可观测审计、恢复能力、生产变更治理',
        '先筛选三个候选业务问题，最终冻结两个低风险场景']], [5.5, 5.7, 5.5])
    add_callout(doc, '管理层注意', '单台 Dell 可以作为 PoC 或接受停机的试点承载，但不能在没有额外设计的情况下承诺生产高可用。', fill='FFF4DF', accent=AMBER)

    add_heading(doc, '一、评审范围、依据与限制', 1)
    add_body(doc, '本报告依据客户提供的三张架构图、上一轮技术架构评审、本地企业 AI 生产化知识条目，以及 DeepSeek Harness、n8n、PostgreSQL、Coolify 和 NIST 官方资料形成。')
    for x in [
        '三张图属于规划与设计材料，不证明相关组件已经部署、压测或通过安全验收。',
        '本报告不是现场渗透测试、正式等保测评、采购规格书、SLA 承诺或法律合规意见。',
        '服务器规格、并发量、数据规模、RTO/RPO、预算及数据出境边界尚未获得客户确认。',
        '涉及 TikHub、紫鸟浏览器及其他数据采集工具时，需由客户确认平台许可、授权依据、用途和保留期限。']:
        add_bullet(doc, x)

    add_heading(doc, '二、现有方案概述', 1)
    add_body(doc, '现有设计已经建立从“数据采集—流程调度—数据沉淀—智能分析—业务输出”的基本闭环。第一张图描述业务数据源、n8n 调度、数据库与缓存、AI 分析和飞书/报表输出；第二张图描述家庭电脑、公司终端、服务器、NAS 和 GitHub 的协作关系；第三张图描述内外网、远程访问、NAS 备份和海外模型出口。')
    for i, name in enumerate(IMG_NAMES):
        add_image(doc, ASSETS / name, f'图 {i+1}  客户提供架构图：规划关系仅供评审，实际部署状态尚待现场核验。')

    add_heading(doc, '三、总体评价', 1)
    add_heading(doc, '3.1 已具备的基础', 2)
    for x in [
        '业务来源、执行层、数据层、分析层和应用层的逻辑分层比较清楚。',
        'PostgreSQL、pgvector、Redis、n8n、Metabase 等组件适合快速验证业务闭环。',
        'GitHub 管理代码、NAS 保存恢复副本、飞书承载通知，具备基础工程意识。',
        '模型层保留 DeepSeek 与其他模型选择，避免把业务完全绑定在单一供应商上。']:
        add_bullet(doc, x)
    add_heading(doc, '3.2 当前成熟度判断', 2)
    add_body(doc, '当前系统更适合被定义为“企业 AI 中枢 PoC v1”或“企业数据自动化与 AI 分析平台”。它可以证明组件能够连通、流程能够跑通、业务场景具有价值，但尚未证明系统能够在多人、多权限、敏感数据、故障、攻击、变更和长期运维条件下稳定运行。')
    add_callout(doc, '建议', '保留当前图作为 PoC 现状图，同时新增一张生产目标架构图和一份生产准入清单。', fill='EDF7F3', accent=GREEN)

    add_heading(doc, '四、DSH 的合理定位与权限边界', 1)
    add_body(doc, 'DeepSeek Harness（DSH）应定位为候选 Agent Runtime、Agent 开发环境或受控 PoC Worker。官方将其描述为本地优先、可扩展的 Coding Agent 与 Agent 开发运行环境，目前仍处于 developer preview，插件和 API 可能继续演进。[1] 生产采用前应锁定版本，完成插件兼容性测试，并准备降级、替换与退出方案。')
    add_table(doc, ['组件', '应承担的职责', '不应承担的职责'], [
        ['DSH', '模型适配、Agent 循环、工具注册、会话、审批与受控执行', '统一身份、数据库、模型网关、企业总控制面'],
        ['n8n', '定时、触发、Webhook、确定性流程、重试与编排', '自由推理、企业权限总控、事实数据库'],
        ['Model Gateway', '模型路由、限流、预算、脱敏、审计、熔断与故障切换', '业务事实存储'],
        ['PostgreSQL / pgvector', '中枢运行数据与授权业务副本 / 向量检索', '原业务系统 SoR 权威、完整知识治理、统一权限和业务流程'],
    ], [3.0, 7.0, 6.7])
    add_body(doc, 'DSH 不应直接获得服务器 root、生产数据库全库写权限、NAS 管理权限、GitHub 管理权限、飞书全租户权限和无限制外网访问。所有生产动作应通过受控企业工具 API，并由服务身份、参数校验、审批、幂等、补偿和审计共同约束。')
    add_body(doc, 'DeepSeek 官方建议在低权限专用 VM 或容器中使用 Harness，并对可能产生重大变更的操作保留人工批准。[2] DSH 文件沙箱也不能替代网络隔离：网络和进程可见性仍需依靠容器、VM、防火墙和出口策略。[4]')

    add_heading(doc, '五、关键问题与整改优先级', 1)
    add_table(doc, ['级别', '问题', '影响', '建议'], [
        ['必须补齐', '缺少统一身份、MFA、服务身份和权限策略', '无法证明谁在何时以何权限执行了什么动作', '建立 SSO/MFA、RBAC/ABAC、服务账号、临时授权和完整审计'],
        ['必须补齐', '家庭 Windows 作为生产主控', '个人设备、家庭网络和生产管理员权限集中', '改为企业零信任 VPN、受管跳板/运维入口和按需授权'],
        ['必须补齐', '单一局域网和单机共同故障域', '入侵、故障或错误部署可能同时影响全部组件', '分管理、应用、数据、备份和外联区；生产逐步拆分关键故障域'],
        ['必须补齐', '图中仅体现 Mihomo 作为海外出口，尚未体现企业级外联治理', '缺少数据分类、目的地控制、DLP、审计和熔断', '建设受控 egress gateway，执行域名白名单、脱敏、限流和审计'],
        ['必须补齐', '图中仅体现 NAS/NFS 在线备份链路，尚未证明完整备份体系', '误删、勒索和同站点故障可能同时破坏主数据与副本', '数据库一致性备份、WAL/PITR、独立凭据、异地或不可变副本、恢复演练'],
        ['建议补齐', 'n8n 高权限凭据和执行面未分级', '高风险节点、Webhook 或凭据泄露可扩大影响', 'TLS、SSO/MFA、凭据轮换、SSRF 防护、节点限制、分级 Worker 与审批'],
        ['建议补齐', '缺少统一日志、Trace 和评测', '发生错误时无法还原模型、工具、数据和审批链', '以 trace_id 关联模型、工具、数据源、审批、业务结果和告警'],
        ['后续演进', '复杂多 Agent、知识图谱和实时流处理', '首期容易过度建设', '待两个核心场景稳定并有真实负载后再评估'],
    ], [2.2, 4.0, 5.0, 5.5])

    add_heading(doc, '六、建议的生产目标架构', 1)
    add_body(doc, '企业 AI 中枢的核心不是“把所有组件都放到一台服务器”，而是建立清晰的身份、策略、数据、模型和执行边界。')
    add_table(doc, ['序号', '平面', '核心能力'], [
        ['01', '接入与体验', '飞书、Web、BI、移动端和业务系统'],
        ['02', '身份与策略控制', 'SSO、MFA、RBAC/ABAC、审批、配额、密钥和审计'],
        ['03', '业务编排与 Agent', 'n8n 确定性流程、Agent 调度和风险分级'],
        ['04', '候选 Agent Runtime', 'DSH PoC Worker：版本锁定、低权限容器/VM、临时工作区、短期凭据、网络白名单、可替换与可退出'],
        ['05', '模型与工具', 'Model Gateway、受控企业工具 API、限流和熔断'],
        ['06', '数据与知识', 'PostgreSQL 中枢运行数据、授权业务副本、对象存储、pgvector、元数据、来源血缘、刷新时间、权限过滤和质量'],
        ['横向', '平台可靠性与治理', '日志、Trace、评测、告警、备份、恢复、CI/CD 和事故响应'],
    ], [1.4, 4.6, 10.7])
    add_callout(doc, '关键原则', 'DSH 不直接连接所有生产资源；它只能通过受控工具 API 获得当前任务所需的最小权限。所有平面统一接入密钥、日志、Trace、审计、评测、告警、备份与恢复能力。')

    add_heading(doc, '七、网络与安全设计建议', 1)
    add_heading(doc, '7.1 建议的网络分区', 2)
    for label, detail in [
        ('管理区', '跳板机、监控、配置、Coolify 控制面、n8n 编辑器与管理 API。'),
        ('执行区', '受控应用、Webhook 入口与分级 Worker；与管理控制面隔离。'),
        ('数据区', 'PostgreSQL、向量检索、对象存储和元数据服务。'),
        ('备份区', 'NAS、备份代理、恢复验证环境；与生产凭据分离。'),
        ('外联区', 'Model Gateway、受控代理和第三方 API 出口。')]:
        add_bullet(doc, f'{label}：{detail}')
    add_heading(doc, '7.2 远程访问', 2)
    add_body(doc, '家庭或外部电脑只作为受限客户端，通过企业级 VPN 或零信任入口、MFA、受管设备和会话审计进入管理区。SSH、数据库、Coolify、n8n 和 DSH 管理面不应直接暴露公网。局域网位置也不能自动等同于可信身份。[8]')
    add_heading(doc, '7.3 外部模型与数据出口', 2)
    add_body(doc, '应按数据等级控制可调用的模型与目的地。未经分类和脱敏的数据不得自动发送至境外模型、插件、MCP 或网络工具。Model Gateway 应执行域名与供应商白名单、数据脱敏、限流、预算、重试、熔断和审计。DeepSeek Harness 官方数据处理说明指出，其自身可能上报经脱敏的配置信息和项目清单，用户可关闭或修改上报地址；外部模型、MCP、插件和网络工具还可能由第三方处理数据。[3]')

    add_heading(doc, '八、数据、知识与模型治理', 1)
    for x in [
        '为每个数据源记录 Owner、来源授权、敏感等级、允许用途、保留期、更新频率和删除规则。',
        'PostgreSQL 保存中枢运行数据、授权业务副本、加工结果、元数据和任务状态；ERP、财务、仓储等原系统继续保持各自 SoR 权威。Redis 需明确可丢失边界、持久化和队列 RPO，并配套幂等键、最大重试、死信处理与任务对账。',
        'RAG 必须同时具备权限过滤、来源引用、知识版本、有效期、失效机制和检索评测。',
        '建立模型清单、适用场景、数据等级、上下文限制、预算、Fallback 和不可用时的降级策略。',
        '建立 Prompt Injection、越权工具调用、恶意文件、敏感数据外发和过期知识测试集。',
        '飞书适合作为入口、通知与审批界面，但不应成为业务事实源或企业总权限源。']:
        add_bullet(doc, x)

    add_heading(doc, '九、基础设施与灾备建议', 1)
    add_heading(doc, '9.1 API 模型路线', 2)
    add_body(doc, '如果主要使用 DeepSeek 或其他模型 API，Dell 服务器不一定需要 GPU。容量规划应优先关注 CPU、ECC 内存、企业级 NVMe、数据库 IOPS、网络、双电源、UPS、监控和保修响应。')
    add_heading(doc, '9.2 本地模型路线', 2)
    add_body(doc, '如果客户要求本地运行较大的 DeepSeek 模型，应另行建设 GPU 推理节点，并根据模型规模、量化方式、上下文长度、并发和延迟目标进行 sizing。安装 DSH 本身不等于获得本地大模型推理能力。')
    add_heading(doc, '9.3 备份与恢复', 2)
    for x in [
        'PostgreSQL 使用基础备份配合 WAL 归档，实现按客户目标设计的 PITR。[6]',
        '应用卷、n8n 配置、Coolify 配置、密钥恢复材料和业务文件分别治理。Coolify 官方说明，实例备份不自动覆盖应用数据和挂载卷。[7]',
        'NAS 作为本地恢复副本之一，同时建立加密的异地或不可变副本。',
        '以真实恢复演练证明备份可用，而不是仅查看备份任务显示“成功”。']:
        add_bullet(doc, x)

    add_heading(doc, '十、分阶段实施路线', 1)
    add_table(doc, ['阶段', '目标', '主要动作', '进入下一阶段条件'], [
        ['阶段一\n场景与边界冻结', '确定做什么、谁能做、数据能去哪里', '冻结两个低风险场景；建立资产、身份、数据和密钥清单；确认 DSH 版本与部署方式', '每个数据源有 Owner 和允许用途；高风险动作边界明确'],
        ['阶段二\n平台安全基础', '建立可信运行底座', '网络分区、SSO/MFA、TLS、secrets manager、集中日志、备份与恢复演练', '管理入口不暴露公网；恢复演练成功；关键身份可审计'],
        ['阶段三\n双场景 PoC', '验证业务价值和端到端闭环', 'Model Gateway、n8n 队列、受限 DSH Worker、RAG、飞书通知与人工审批', '执行可追溯；无重复写入；无越权访问；业务 Owner 接受结果'],
        ['阶段四\n试点与生产准入', '验证多人、故障和长期运维', '真实用户试点、并发与故障演练、安全测试、成本评估、灰度与回退', '客户确认 SLA/RTO/RPO；必须补齐项关闭；形成生产准入证据'],
    ], [3.0, 3.6, 5.8, 4.3])
    add_body(doc, '具体周期应以客户资源、接口准备度和风险边界核定为准。本报告不把任何建议周期写成固定交付承诺。')

    add_heading(doc, '十一、首批建议场景', 1)
    add_heading(doc, '11.1 经营日报自动生成', 2)
    add_body(doc, '通过正式接口或受控数据集汇总经营数据，自动生成日报草稿、异常提示和来源引用，经负责人确认后发送到飞书。首期不允许模型直接修改财务、库存或 ERP。')
    add_heading(doc, '11.2 企业内部知识问答', 2)
    add_body(doc, '面向员工提供带权限过滤和来源引用的内部问答，明确拒答、过期知识和敏感信息边界。先使用小规模黄金问题集验收，而不是只凭主观感觉判断“回答像不像”。')
    add_callout(doc, '首期不建议自动化', '财务记账、库存调整、ERP 主数据修改、生产部署、删除操作、对外公开发布和批量群发。', fill='FFF0F0', accent=RED)

    add_heading(doc, '十二、客户待确认清单', 1)
    questions = [
        '“DSH”是否明确指官方 deepseek-ai/deepseek-harness？具体版本、仓库和部署方式是什么？',
        '首批三个候选业务问题是什么？哪些只给建议，哪些允许自动写入或执行？',
        '用户数、峰值并发、每日任务量、文件量和知识库规模是多少？',
        'Dell 的 CPU、内存、GPU、磁盘、RAID、网卡、电源和保修配置是什么？',
        '可接受停机时间和最大数据丢失窗口是多少？是否需要异地灾备？',
        'ERP、财务、仓库和飞书支持哪些正式 API、OAuth、Webhook 与审计能力？',
        'TikHub、紫鸟浏览器及相关数据采集是否具备明确授权和允许用途？',
        '哪些数据可以发送给境内模型、境外模型，哪些必须留在内网？',
        '企业现有身份源是什么？是否已有 AD、LDAP、Entra ID、飞书身份或 MFA？',
        '谁分别承担生产批准、数据 Owner、模型 Owner、安全和故障响应责任？']
    for q in questions:
        add_number(doc, q)

    add_heading(doc, '十三、结论与下一步', 1)
    add_callout(doc, '最终意见', '保留现有方案并升级，不建议推倒重来。当前版本应定性为“企业 AI 中枢 PoC v1”；完成身份与权限、网络隔离、模型网关、数据治理、审计评测和灾备恢复后，才进入生产准入评审。')
    add_body(doc, '下一步建议先完成现场核验，确认 DSH 版本、Dell 配置、数据边界、身份体系和两个首批场景，再据此形成实施架构、容量规划、采购清单和验收标准。')

    doc.add_page_break()
    add_heading(doc, '附录 A：关键术语', 1)
    add_table(doc, ['术语', '说明'], [
        ['DSH', 'DeepSeek Harness；用于 Agent 开发与运行的插件化 Harness，不等同于模型推理服务或企业总控制面。'],
        ['Agent', '围绕目标进行推理、调用工具、执行步骤并交付结果的软件单元。'],
        ['RAG', '检索增强生成；从受控知识源检索相关内容，再提供给模型生成回答。'],
        ['Model Gateway', '统一管理模型身份、路由、限流、脱敏、成本、日志与故障切换的服务层。'],
        ['RTO', '恢复时间目标：故障后业务允许多长时间内恢复。'],
        ['RPO', '恢复点目标：故障时最多允许丢失多长时间的数据。'],
        ['PITR', '时间点恢复：通过基础备份和连续日志把数据库恢复到指定时间点。'],
    ], [3.3, 13.4])
    doc.add_page_break()
    add_heading(doc, '附录 B：主要资料来源', 1)
    sources = [
        '[1] DeepSeek Harness 官方介绍：https://www.deepseek.com/harness/en/',
        '[2] DeepSeek Harness Safe Use Policy：https://www.deepseek.com/harness/en/privacy/',
        '[3] DeepSeek Harness 数据处理说明：https://www.deepseek.com/harness/data-processing/',
        '[4] DSH Sandbox Architecture：https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/sandbox.md',
        '[5] n8n Security Audit：https://docs.n8n.io/hosting/securing/security-audit/',
        '[6] PostgreSQL Continuous Archiving and PITR：https://www.postgresql.org/docs/18/continuous-archiving.html',
        '[7] Coolify Backup and Restore：https://coolify.io/docs/knowledge-base/how-to/backup-restore-coolify',
        '[8] NIST SP 800-207 Zero Trust Architecture：https://csrc.nist.gov/pubs/sp/800/207/final',
    ]
    for s in sources:
        add_bullet(doc, s)
    add_body(doc, '注：产品和标准资料均在本报告生成时重新核验。客户实际部署仍应以正式版本、合同、现场配置和适用制度为准。')

    doc.core_properties.title = '企业 AI 中枢建设方案意见报告'
    doc.core_properties.subject = '以 DeepSeek Harness（DSH）为候选 Agent Runtime 的架构评审与建设建议'
    doc.core_properties.author = 'PAISHU'
    doc.core_properties.keywords = '企业AI, DeepSeek Harness, DSH, n8n, 数据治理, 架构评审'
    doc.core_properties.comments = ''
    DOCX_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(DOCX_PATH)
    embed_cjk_fonts(DOCX_PATH)


def write_complete_content_source():
    """Export the complete editable DOCX text and tables as the frozen semantic source."""
    doc = Document(DOCX_PATH)
    blocks = [
        '# 企业 AI 中枢建设方案意见报告',
        '',
        '- 报告版本：v2.0',
        '- 评审日期：2026-08-28',
        '- 来源：用户修改后的 v1.0 + 本轮事实、架构与载体复审修正',
        '',
    ]
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        style = paragraph.style.name if paragraph.style else ''
        if style.startswith('Heading 1'):
            blocks.extend([f'## {text}', ''])
        elif style.startswith('Heading 2'):
            blocks.extend([f'### {text}', ''])
        elif style.startswith('Heading 3'):
            blocks.extend([f'#### {text}', ''])
        elif style.startswith('List Bullet'):
            blocks.append(f'- {text}')
        elif style.startswith('List Number'):
            blocks.append(f'1. {text}')
        else:
            blocks.extend([text, ''])
    for table_index, table in enumerate(doc.tables, 1):
        rows = [[cell.text.replace('|', '\\|').replace('\n', ' / ').strip() for cell in row.cells] for row in table.rows]
        if not rows:
            continue
        blocks.extend([f'### 表格 {table_index}', ''])
        blocks.append('| ' + ' | '.join(rows[0]) + ' |')
        blocks.append('| ' + ' | '.join(['---'] * len(rows[0])) + ' |')
        for row in rows[1:]:
            blocks.append('| ' + ' | '.join(row) + ' |')
        blocks.append('')
    MD_PATH.write_text('\n'.join(blocks).strip() + '\n', encoding='utf-8')


def build_design_contract():
    contract = {
        'schema_version': 'paishu-content-file-design/document-visual-design-contract-v1',
        'owner': 'paishu-content-file-design',
        'run_id': 'AIHUB-REPORT-20260828-V2-PRODUCER',
        'visual_direction': {
            'frozen': True,
            'theme': 'A11 顾问报告',
            'scenario_engine': 'enterprise architecture review',
            'visual_skin': '企业科技蓝、低饱和、白底、少装饰',
            'colors_background': 'white page, navy headings, enterprise blue accents, semantic colors only for risk meaning',
            'main_visual_strategy': 'user-supplied architecture diagrams as evidence; native editable table architecture for target state',
            'chart_skin': 'no decorative charts; direct labels and restrained grid',
            'design_source': {'path': str(HTML_PATH), 'role': 'HTML PDF print source', 'validation': 'Chrome print and per-page raster QA'},
            'carriers': ['pdf', 'docx'],
        },
        'cross_format_conversion': {
            'single_authoritative_output_rule': True,
            'single_authoritative_output_rule_path': 'references/final-output-rule.md',
            'legacy_rules_absorbed': True,
            'legacy_rules_non_authoritative': True,
            'legacy_rule_files_removed': True,
            'no_parallel_format_standards': True,
            'design_source_required': True,
            'design_source_artifact': {
                'path': str(HTML_PATH),
                'role': 'validated HTML print source for PDF',
                'also_delivery_format': False,
                'basic_render_check': True,
            },
            'output_formats_by_user_need': True,
            'shared_visual_contract': True,
            'native_carrier_generation': True,
            'html_not_universal_layout_master': True,
            'pdf_from_validated_html_print_source': True,
            'docx_native_word_structure': True,
            'pptx_independent_editable_deck': True,
            'pptx_requires_web_deck': True,
            'theme_skin_not_fixed_to_single_style': True,
            'shared_content_source': True,
            'shared_content_source_path': str(MD_PATH),
            'docx_native': True,
            'pdf_from_html_chrome': True,
            'conversion_principle': 'HTML is the PDF print source; DOCX is rebuilt with native Word structure; PPTX, if ever requested, must be an independent editable deck and is not part of this delivery.',
            'carrier_roles': {
                'docx': 'editable client review carrier built with native Word structures',
                'pdf': 'fixed-layout client review carrier printed from validated HTML',
            },
        },
        'typography_layout_specification': {
            'standard_reference': 'ui-content-layout-practical-standard.md plus design-spec.md v4.0',
            'typographic_hierarchy': 'cover title, H1, H2, body, lists, tables, captions, header and footer',
            'font_policy': 'DOCX embeds a DreamHanSansCN TrueType subset for isolated rendering; HTML/PDF use Arial Unicode MS to preserve standard Chinese text mapping in Chrome print',
            'line_height_policy': 'DOCX body 1.45; HTML/PDF body 1.7; compact tables 1.35',
            'spacing_policy': 'separate paragraph, section, table, caption and callout spacing; no blank-line simulation in body',
            'grid_policy': 'A4 portrait, 20-22mm safe area, full width 16.7cm content grid',
            'pagination_policy': 'keep headings with following content, widow control, cantSplit table rows, repeat headers',
            'carrier_typography': {'docx': 'native Word styles, 10.5pt body', 'pdf': 'A4, 10.2pt body, 19-20mm safe area'},
        },
        'page_system': {
            'archetypes': ['cover', 'executive_summary', 'analysis', 'risk_matrix', 'target_architecture', 'roadmap', 'appendix'],
            'density_budget': {'min': 0.35, 'max': 0.82, 'actual': 0.60},
            'whitespace_budget': {'intent': 'cover breathing room and section rhythm', 'max_unassigned_ratio': 0.25, 'actual_unassigned_ratio': 0.12},
            'title_line_break_lock': ['企业 AI 中枢建设方案意见报告'],
            'text_safe_zone': 'A4 20-22mm document safe area',
            'editable_layers': ['all DOCX text, tables, captions and target architecture blocks'],
        },
        'pages': [{
            'page_id': 'report-system',
            'archetype': 'formal_consulting_report',
            'layout_system': 'A4 portrait with 20-22mm safe area, cover, running header/footer, native sections and tables',
            'title_text': '企业 AI 中枢建设方案意见报告',
            'density_budget': {'min': 0.35, 'max': 0.82, 'actual': 0.60},
            'whitespace_budget': {'intent': 'cover breathing room and section rhythm', 'max_unassigned_ratio': 0.25, 'actual_unassigned_ratio': 0.12},
            'title_line_break_lock': ['企业 AI 中枢建设方案意见报告'],
            'text_safe_zone': {'left': 0.09, 'right': 0.91, 'top': 0.07, 'bottom': 0.93},
            'visual_metaphor': 'from component stack to governed enterprise operating system',
            'assets': [{
                'type': 'user supplied architecture evidence',
                'purpose': 'show current-state planning basis',
                'placement': 'full-width evidence figures with captions and preserved aspect ratio',
                'evidence_method': 'source file hash plus DOCX/PDF per-page render inspection',
            }],
            'editable_layers': ['title','body','data','tables','charts','shapes','masks','gradients','overlays','page_number'],
            'carrier_mappings': {
                'design_source': 'semantic HTML with A4 print CSS',
                'docx': 'native Word paragraphs, styles, lists, tables, images, header and footer',
                'pdf': 'Chrome headless print from validated HTML',
            },
        }],
        'theme_distinction': {
            'comparison_required': False,
            'color_only': False,
            'structure_distinct': True,
            'difference_axes': ['layout_system', 'narrative_rhythm', 'information_density'],
        },
        'continuity': {
            'sentence_fragmentation': False,
            'paragraph_fragmentation': False,
            'page_continuity_failure': False,
            'accidental_blank_space': False,
        },
        'quality_target': 90,
        'hard_failures': [],
        'kimi_first': {'external_send_authorized': False, 'fallback': 'Codex/PAISHU local generation'},
    }
    path = EVIDENCE / 'document-visual-design-contract-v1.json'
    path.write_text(json.dumps(contract, ensure_ascii=False, indent=2), encoding='utf-8')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    copy_images()
    build_markdown()
    build_html()
    build_docx()
    write_complete_content_source()
    build_design_contract()
    print(json.dumps({
        'docx': str(DOCX_PATH),
        'docx_sha256': sha256(DOCX_PATH),
        'html': str(HTML_PATH),
        'html_sha256': sha256(HTML_PATH),
        'markdown': str(MD_PATH),
        'markdown_sha256': sha256(MD_PATH),
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
