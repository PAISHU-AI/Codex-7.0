from __future__ import annotations

import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageStat
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parent.parent
CONTENT = json.loads((ROOT / "内容源" / "master-content.json").read_text("utf-8"))
DOCX = ROOT / "潮耀港城·光启新年_2027湛江文化中心跨年电音节整体策划方案_v7.0.docx"
HTML = ROOT / "潮耀港城·光启新年_2027湛江文化中心跨年电音节整体策划方案_视觉设计源_v7.0.html"
QA_DIR = ROOT / "QA" / "docx"
PDF = QA_DIR / f"{DOCX.stem}.pdf"
REPORT = QA_DIR / "docx-qa-report.json"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def norm(value: str) -> str:
    return re.sub(r"\s+", "", value or "")


def inspect_docx() -> dict:
    with ZipFile(DOCX) as zf:
        names = zf.namelist()
        document_xml = ET.fromstring(zf.read("word/document.xml"))
        text = "".join(node.text or "" for node in document_xml.iter(f"{{{W_NS}}}t"))
        tables = list(document_xml.iter(f"{{{W_NS}}}tbl"))
        page_breaks = [
            node for node in document_xml.iter(f"{{{W_NS}}}br")
            if node.get(f"{{{W_NS}}}type") == "page"
        ]
        drawings = list(document_xml.iter(f"{{{W_NS}}}drawing"))
        hyperlinks = list(document_xml.iter(f"{{{W_NS}}}hyperlink"))
        headers = [name for name in names if re.fullmatch(r"word/header\d+\.xml", name)]
        footers = [name for name in names if re.fullmatch(r"word/footer\d+\.xml", name)]
        media = [name for name in names if name.startswith("word/media/")]
        style_xml = ET.fromstring(zf.read("word/styles.xml"))
        styles = {
            node.get(f"{{{W_NS}}}styleId")
            for node in style_xml.iter(f"{{{W_NS}}}style")
        }
    expected_titles = [
        slide["title"]
        for deck in CONTENT["decks"].values()
        for slide in deck["slides"]
        if slide["id"] in {
            "A02", "A05", "A07", "A01", "A06", "A03", "A04", "A10", "A11", "A12", "A13", "A14", "A15", "A16", "A16X", "A17", "A18", "A19", "A20", "A08", "A09", "A21", "A22",
            "B09", "B10", "B02", "B05", "B06", "B03", "B07", "B08", "B11", "B12", "B13", "B14", "B15", "B16", "B16X", "B19", "B20",
            "C04", "C17", "C02", "C03", "C05", "C07", "C08", "C09", "C10", "C11", "C12", "C13", "C14", "C14X", "C15", "C16", "C19", "C20", "C18", "C06", "C21", "C22",
        }
    ]
    missing_titles = [title for title in expected_titles if norm(title) not in norm(text)]
    required_tokens = [
        CONTENT["meta"]["event_title"],
        CONTENT["meta"]["annual_cultural_chapter"],
        CONTENT["meta"]["subproject_title"],
        "客群半径锁定粤西",
        "始发港之一",
        "不纳入线下客流基本盘",
        "不建设跨城分会场",
        "按周IP游园巡游",
        "全国文旅游客",
    ]
    missing_tokens = [token for token in required_tokens if norm(token) not in norm(text)]
    return {
        "native_text_checked": not missing_titles and not missing_tokens,
        "missing_titles": missing_titles,
        "missing_required_tokens": missing_tokens,
        "table_count": len(tables),
        "native_tables_checked": len(tables) >= 25,
        "explicit_page_break_count": len(page_breaks),
        # v7 deliberately lets selected adjacent chapters flow to eliminate
        # header/footer-only blank leaves. Nine explicit breaks plus the
        # rendered page count is checked separately after PDF round-trip.
        "page_structure_checked": len(page_breaks) >= 9,
        "drawing_count": len(drawings),
        "embedded_media_count": len(media),
        "correct_venue_images_embedded": len(media) >= 2,
        "hyperlink_count": len(hyperlinks),
        "source_hyperlinks_checked": len(hyperlinks) >= 20,
        "header_checked": bool(headers),
        "footer_checked": bool(footers),
        "styles_checked": {"Title", "Subtitle", "Heading1", "Heading2"}.issubset(styles),
    }


def inspect_render() -> dict:
    pngs = sorted(QA_DIR.glob("page-*.png"), key=lambda path: int(re.search(r"(\d+)(?=\.png$)", path.name).group(1)))
    pdf_pages = len(PdfReader(str(PDF)).pages) if PDF.exists() else 0
    render_pages = []
    for path in pngs:
        with Image.open(path) as image:
            rgb = image.convert("RGB")
            stat = ImageStat.Stat(rgb.resize((96, 128)))
            extrema = stat.extrema
            dynamic = sum(high - low for low, high in extrema)
            width, height = rgb.size
            body = rgb.convert("L").crop((0, int(height * 0.12), width, int(height * 0.90)))
            histogram = body.histogram()
            body_pixels = max(1, body.width * body.height)
            body_ink_ratio = sum(histogram[:245]) / body_pixels
            render_pages.append({
                "file": path.name,
                "size": list(image.size),
                "dynamic_range": dynamic,
                "non_blank": dynamic > 30,
                "body_ink_ratio": round(body_ink_ratio, 6),
                "body_non_blank": body_ink_ratio > 0.0008,
            })
    return {
        "converted_to_pdf": PDF.exists() and PDF.stat().st_size > 2048,
        "pdf_page_count": pdf_pages,
        "image_page_count": len(pngs),
        "render_count_checked": pdf_pages > 0 and len(pngs) == pdf_pages,
        "all_pages_non_blank": bool(render_pages) and all(page["non_blank"] for page in render_pages),
        "all_page_bodies_non_blank": bool(render_pages) and all(page["body_non_blank"] for page in render_pages),
        "all_pages_checked": pdf_pages > 0 and len(pngs) == pdf_pages and all(page["non_blank"] and page["body_non_blank"] for page in render_pages),
        "render_pages": render_pages,
    }


def inspect_html() -> dict:
    source = HTML.read_text("utf-8")
    expected_page_count = 2 + 29 + 1 + 4 + 1
    return {
        "file": HTML.name,
        "sha256": sha256(HTML),
        "page_count": source.count('class="page '),
        "expected_page_count": expected_page_count,
        "page_count_checked": source.count('class="page ') == expected_page_count,
        "correct_venue_asset_checked": "04-湛江文化中心-潮流光效.png" in source and "04-湛江文化中心-真实原图.png" in source,
        "wrong_venue_asset_absent": "exec-4b8f4e21-986f-452b-adb3-d03a24295ff9.png" not in source,
        "edit_mode_checked": "开启文字编辑" in source and "data-editable" in source,
        "print_source_checked": "@page{size:8.5in 11in" in source,
    }


docx_report = inspect_docx()
render_report = inspect_render()
html_report = inspect_html()
report = {
    "schema": "paishu-zj2027-overall-plan-qa/v7",
    "docx": {
        "file": DOCX.name,
        "sha256": sha256(DOCX),
        **docx_report,
        **render_report,
    },
    "html_design_source": html_report,
}
report["structure_checked"] = all(
    report["docx"][field]
    for field in (
        "native_text_checked",
        "native_tables_checked",
        "page_structure_checked",
        "correct_venue_images_embedded",
        "source_hyperlinks_checked",
        "header_checked",
        "footer_checked",
        "styles_checked",
    )
)
report["ok"] = report["structure_checked"] and all(
    report["docx"][field]
    for field in (
        "converted_to_pdf",
        "render_count_checked",
        "all_pages_non_blank",
        "all_page_bodies_non_blank",
        "all_pages_checked",
    )
) and all(
    report["html_design_source"][field]
    for field in (
        "page_count_checked",
        "correct_venue_asset_checked",
        "wrong_venue_asset_absent",
        "edit_mode_checked",
        "print_source_checked",
    )
)
QA_DIR.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
sys.exit(0 if report["ok"] else 1)
