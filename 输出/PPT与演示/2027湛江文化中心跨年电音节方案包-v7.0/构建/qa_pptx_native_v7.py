from __future__ import annotations

import json
import re
import hashlib
from html import unescape
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageStat
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parent.parent
CONTENT = json.loads((ROOT / "内容源" / "master-content.json").read_text("utf-8"))
QA_ROOT = ROOT / "QA" / "pptx"
REPORT = QA_ROOT / "pptx-qa-report.json"
FILES = {
    "A": "A_内部股东长期化与资源协同决策方案_v7.0.pptx",
    "B": "B_湛江文化中心联合共建与年度运营合作方案_v7.0.pptx",
    "C": "C_战略出资与年度共建伙伴方案_v7.0.pptx",
}
NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main", "p": "http://schemas.openxmlformats.org/presentationml/2006/main"}


def norm(value: str) -> str:
    return re.sub(r"\s+", "", value or "")


def sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def slide_number(path: str) -> int:
    match = re.search(r"slide(\d+)\.xml$", path)
    return int(match.group(1)) if match else 0


def expected_strings(slide: dict) -> list[str]:
    return [
        slide.get("kicker"),
        slide.get("title"),
        slide.get("claim"),
        *(slide.get("bullets") or []),
        *[cell for row in (slide.get("metrics") or []) for cell in row],
        *((slide.get("table") or {}).get("headers") or []),
        *[cell for row in ((slide.get("table") or {}).get("rows") or []) for cell in row],
    ]


def inspect_pptx(edition: str, name: str) -> dict:
    path = ROOT / name
    with ZipFile(path) as archive:
        names = archive.namelist()
        slide_names = sorted(
            (name for name in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)),
            key=slide_number,
        )
        slide_texts = []
        text_shape_count = 0
        for slide_name in slide_names:
            xml = archive.read(slide_name).decode("utf-8", errors="replace")
            # Text in DrawingML is editable at shape level, not a single page image.
            text_shape_count += xml.count("<p:sp>")
            values = [unescape(value) for value in re.findall(r"<a:t>(.*?)</a:t>", xml, flags=re.DOTALL)]
            slide_texts.append("".join(values))
        full_text = "".join(slide_texts)
        media = [name for name in names if name.startswith("ppt/media/")]
        notes = [name for name in names if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", name)]
        # Protect against old false venue imagery leaking through package references.
        banned_venue_reference = any("exec-4b8f4e21" in archive.read(name).decode("utf-8", errors="ignore") for name in slide_names)
    missing_by_slide = []
    for slide, visible in zip(CONTENT["decks"][edition]["slides"], slide_texts):
        missing = [value for value in expected_strings(slide) if value and norm(value) not in norm(visible)]
        if missing:
            missing_by_slide.append({"slide_id": slide["id"], "missing": missing})
    expected_count = len(CONTENT["decks"][edition]["slides"])
    return {
        "file": name,
        "sha256": sha256(path),
        "native_slide_count": len(slide_names),
        "expected_slide_count": expected_count,
        "slide_count_checked": len(slide_names) == expected_count,
        "native_editable_text_shape_count": text_shape_count,
        "native_editable_text_checked": text_shape_count >= expected_count * 4,
        "native_text_content_checked": not missing_by_slide,
        "missing_content": missing_by_slide,
        "packaged_media_count": len(media),
        "media_checked": len(media) >= 2,
        "speaker_notes_count": len(notes),
        "speaker_notes_checked": len(notes) == expected_count,
        "wrong_venue_reference_absent": not banned_venue_reference,
    }


def inspect_render(edition: str, expected_count: int) -> dict:
    pdf = QA_ROOT / "pdf" / f"{edition}.pdf"
    image_dir = QA_ROOT / "render" / edition
    images = sorted(image_dir.glob("slide-*.png"), key=lambda path: int(re.search(r"(\d+)", path.stem).group(1)))
    pages = len(PdfReader(str(pdf)).pages) if pdf.exists() else 0
    checks = []
    for image_path in images:
        with Image.open(image_path) as image:
            rgb = image.convert("RGB")
            stat = ImageStat.Stat(rgb.resize((96, 54)))
            dynamic = sum(hi - lo for lo, hi in stat.extrema)
            checks.append({"file": image_path.name, "size": list(rgb.size), "dynamic_range": dynamic, "non_blank": dynamic > 25})
    return {
        "pdf_exists": pdf.exists() and pdf.stat().st_size > 2048,
        "pdf_page_count": pages,
        "image_page_count": len(images),
        "roundtrip_count_checked": pages == expected_count and len(images) == expected_count,
        "all_pages_non_blank": bool(checks) and all(item["non_blank"] for item in checks),
        "render_pages": checks,
    }


report = {"schema": "paishu-native-pptx-qa/v7", "decks": {}}
for edition, filename in FILES.items():
    native = inspect_pptx(edition, filename)
    rendered = inspect_render(edition, native["expected_slide_count"])
    merged = {**native, **rendered}
    merged["ok"] = all(
        merged[key]
        for key in (
            "slide_count_checked",
            "native_editable_text_checked",
            "native_text_content_checked",
            "media_checked",
            "speaker_notes_checked",
            "wrong_venue_reference_absent",
            "pdf_exists",
            "roundtrip_count_checked",
            "all_pages_non_blank",
        )
    )
    report["decks"][edition] = merged
report["ok"] = all(deck["ok"] for deck in report["decks"].values())
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(0 if report["ok"] else 1)
