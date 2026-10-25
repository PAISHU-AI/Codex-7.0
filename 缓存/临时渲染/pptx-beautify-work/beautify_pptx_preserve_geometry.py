from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from xml.etree import ElementTree as ET


SRC = Path("/Users/hinchamtsang/Desktop/AI电商内容工厂/AI内容工厂产品介绍.pptx")
OUT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-beautify-work/AI内容工厂产品介绍_美化版.pptx")
QA = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-beautify-work/beautify_qa.json")

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)

A = f"{{{NS['a']}}}"
P = f"{{{NS['p']}}}"


def slide_number(name: str) -> int:
    return int(re.search(r"slide(\d+)\.xml$", name).group(1))


def q(tag: str, ns: str = "a") -> str:
    return f"{{{NS[ns]}}}{tag}"


def text_of(node: ET.Element) -> str:
    return "".join(t.text or "" for t in node.findall(".//a:t", NS))


def set_solid_fill(parent: ET.Element, hex_color: str, alpha: int | None = None) -> None:
    for child in list(parent):
        if child.tag in {q("solidFill"), q("gradFill"), q("noFill"), q("pattFill"), q("blipFill")}:
            parent.remove(child)
    solid = ET.Element(q("solidFill"))
    srgb = ET.SubElement(solid, q("srgbClr"), {"val": hex_color})
    if alpha is not None:
        ET.SubElement(srgb, q("alpha"), {"val": str(alpha)})
    parent.insert(0, solid)


def ensure_run_style(rpr: ET.Element, color: str, font: str, bold: bool | None = None) -> None:
    if bold is not None:
        rpr.set("b", "1" if bold else "0")
    set_solid_fill(rpr, color)
    for tag in ("latin", "ea", "cs"):
        el = rpr.find(f"a:{tag}", NS)
        if el is None:
            el = ET.SubElement(rpr, q(tag))
        el.set("typeface", font)
    rpr.set("kumimoji", "0")
    rpr.set("lang", "zh-CN")


def style_text_shape(sp: ET.Element, slide_idx: int, text_index: int) -> None:
    text = text_of(sp).strip()
    if not text:
        return

    # Dark tech product deck: keep the original layout, tighten only visual hierarchy.
    is_cover = slide_idx in {1, 17}
    is_title = text_index == 0 or text.startswith(("行业案例", "品牌案例", "服务体系", "我们提供什么"))
    is_number = text in {"01", "02", "03", "1", "2", "3", "KEY01", "KEY02", "KEY03"}
    is_accent = any(token in text for token in ("成本", "效率", "增长", "SEO", "GEO", "AI", "365", "100", "20万", "20000", "1000"))

    if is_cover:
        color = "F8FAFC" if text_index == 0 else "D7E8F6"
        bold = text_index == 0
    elif is_title:
        color = "F8FAFC"
        bold = True
    elif is_number:
        color = "43D9FF"
        bold = True
    elif is_accent:
        color = "FF8A3D"
        bold = True
    else:
        color = "D8E2EA"
        bold = None

    for r in sp.findall(".//a:r", NS):
        rpr = r.find("a:rPr", NS)
        if rpr is None:
            rpr = ET.Element(q("rPr"))
            r.insert(0, rpr)
        ensure_run_style(rpr, color, "Noto Sans CJK SC", bold)

    # Placeholder/end-paragraph properties also need the font to keep edit fidelity.
    for end in sp.findall(".//a:endParaRPr", NS):
        ensure_run_style(end, color, "Noto Sans CJK SC", bold)


def apply_theme(xml_bytes: bytes) -> bytes:
    root = ET.fromstring(xml_bytes)
    for tag in ("latin", "ea", "cs"):
        for el in root.findall(f".//a:{tag}", NS):
            el.set("typeface", "Noto Sans CJK SC")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def baseline(zip_path: Path) -> dict:
    out = {"slides": {}, "media": {}}
    with ZipFile(zip_path) as z:
        slide_names = sorted(
            [n for n in z.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")],
            key=slide_number,
        )
        for name in slide_names:
            root = ET.fromstring(z.read(name))
            entries = []
            for el in root.findall(".//p:cNvPr", NS):
                obj_id = el.get("id")
                obj_name = el.get("name")
                obj = el
                # Find nearest drawing object with transform.
                cur = el
                # ElementTree has no parent pointer, so scan common containers.
                holder = None
                for candidate in root.findall(".//p:sp", NS) + root.findall(".//p:pic", NS) + root.findall(".//p:graphicFrame", NS) + root.findall(".//p:cxnSp", NS):
                    cnv = candidate.find(".//p:cNvPr", NS)
                    if cnv is el or (cnv is not None and cnv.get("id") == obj_id and cnv.get("name") == obj_name):
                        holder = candidate
                        break
                if holder is None:
                    continue
                xfrm = holder.find(".//a:xfrm", NS)
                xfrm_xml = ET.tostring(xfrm, encoding="unicode") if xfrm is not None else ""
                entries.append({"id": obj_id, "name": obj_name, "xfrm": xfrm_xml, "text": text_of(holder)})
            out["slides"][name] = entries
        for name in z.namelist():
            if name.startswith("ppt/media/") and not name.endswith("/"):
                out["media"][name] = hashlib.sha256(z.read(name)).hexdigest()
    return out


def compare(before: dict, after: dict) -> dict:
    drift = []
    text_drift = []
    for slide, entries in before["slides"].items():
        after_entries = {(e["id"], e["name"]): e for e in after["slides"].get(slide, [])}
        for e in entries:
            other = after_entries.get((e["id"], e["name"]))
            if other is None:
                drift.append({"slide": slide, "id": e["id"], "name": e["name"], "issue": "missing"})
                continue
            if e["xfrm"] != other["xfrm"]:
                drift.append({"slide": slide, "id": e["id"], "name": e["name"], "issue": "xfrm_changed"})
            if e["text"] != other["text"]:
                text_drift.append({"slide": slide, "id": e["id"], "name": e["name"]})
    media_changed = [
        name for name, digest in before["media"].items()
        if after["media"].get(name) != digest
    ]
    return {
        "slide_count_before": len(before["slides"]),
        "slide_count_after": len(after["slides"]),
        "geometry_drift_count": len(drift),
        "text_drift_count": len(text_drift),
        "media_changed_count": len(media_changed),
        "geometry_drift": drift[:20],
        "text_drift": text_drift[:20],
        "media_changed": media_changed[:20],
    }


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    before = baseline(SRC)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        with ZipFile(SRC) as z:
            z.extractall(tmp)

        for theme in (tmp / "ppt" / "theme").glob("theme*.xml"):
            theme.write_bytes(apply_theme(theme.read_bytes()))

        slide_paths = sorted((tmp / "ppt" / "slides").glob("slide*.xml"), key=lambda p: slide_number(str(p)))
        for idx, slide_path in enumerate(slide_paths, 1):
            root = ET.fromstring(slide_path.read_bytes())
            text_idx = 0
            for sp in root.findall(".//p:sp", NS):
                if text_of(sp).strip():
                    style_text_shape(sp, idx, text_idx)
                    text_idx += 1
            slide_path.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True))

        if OUT.exists():
            OUT.unlink()
        with ZipFile(OUT, "w", ZIP_DEFLATED) as zout:
            for path in tmp.rglob("*"):
                if path.is_file():
                    zout.write(path, path.relative_to(tmp).as_posix())

    after = baseline(OUT)
    result = compare(before, after)
    result["source"] = str(SRC)
    result["output"] = str(OUT)
    result["source_sha256"] = hashlib.sha256(SRC.read_bytes()).hexdigest()
    result["output_sha256"] = hashlib.sha256(OUT.read_bytes()).hexdigest()
    QA.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["geometry_drift_count"] or result["text_drift_count"] or result["media_changed_count"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
