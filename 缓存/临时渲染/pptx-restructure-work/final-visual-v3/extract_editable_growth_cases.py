#!/usr/bin/env python3
import json
import os
import posixpath
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


SOURCE = Path("/Users/hinchamtsang/Desktop/AI电商内容工厂/团队案例分享2025.pptx")
OUT_DIR = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-restructure-work/final-visual-v3/growth-editable-assets")
MEDIA_DIR = OUT_DIR / "media"
MANIFEST = OUT_DIR / "growth_cases_manifest.json"
SLIDE_NUMBERS = list(range(14, 37))

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def local_name(tag):
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def find_xfrm(node):
    for child in node.iter():
        if local_name(child.tag) == "xfrm":
            off = next((c for c in child if local_name(c.tag) == "off"), None)
            ext = next((c for c in child if local_name(c.tag) == "ext"), None)
            if off is not None and ext is not None:
                return {
                    "x": int(off.attrib.get("x", 0)),
                    "y": int(off.attrib.get("y", 0)),
                    "cx": int(ext.attrib.get("cx", 0)),
                    "cy": int(ext.attrib.get("cy", 0)),
                }
    return {"x": 0, "y": 0, "cx": 0, "cy": 0}


def text_from_shape(shape):
    paragraphs = []
    for p in shape.findall(".//a:p", NS):
        parts = []
        for t in p.findall(".//a:t", NS):
            if t.text:
                parts.append(t.text)
        line = "".join(parts).strip()
        if line:
            paragraphs.append(line)
    return "\n".join(paragraphs).strip()


def first_text_style(shape):
    style = {"font_size": None, "color": None, "bold": False, "typeface": None}
    for rpr in shape.findall(".//a:rPr", NS):
        if "sz" in rpr.attrib and style["font_size"] is None:
            style["font_size"] = int(rpr.attrib["sz"]) / 100
        if rpr.attrib.get("b") in ("1", "true"):
            style["bold"] = True
        latin = rpr.find(".//a:latin", NS)
        if latin is not None and latin.attrib.get("typeface"):
            style["typeface"] = latin.attrib["typeface"]
        color = rpr.find(".//a:srgbClr", NS)
        if color is not None and color.attrib.get("val"):
            style["color"] = f"#{color.attrib['val']}"
        if style["font_size"] or style["color"] or style["bold"]:
            break
    return style


def relationships(zf, slide_number):
    rel_path = f"ppt/slides/_rels/slide{slide_number}.xml.rels"
    rels = {}
    if rel_path not in zf.namelist():
        return rels
    root = ET.fromstring(zf.read(rel_path))
    for rel in root.findall("rel:Relationship", NS):
        rid = rel.attrib.get("Id")
        target = rel.attrib.get("Target")
        if rid and target:
            rels[rid] = posixpath.normpath(posixpath.join("ppt/slides", target))
    return rels


def slide_size(zf):
    root = ET.fromstring(zf.read("ppt/presentation.xml"))
    size = root.find(".//p:sldSz", NS)
    if size is None:
        return {"width": 12192000, "height": 6858000}
    return {"width": int(size.attrib["cx"]), "height": int(size.attrib["cy"])}


def extract_manifest():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(SOURCE) as zf:
        manifest = {
            "source": str(SOURCE),
            "slide_size": slide_size(zf),
            "slides": [],
        }
        for slide_number in SLIDE_NUMBERS:
            slide_path = f"ppt/slides/slide{slide_number}.xml"
            root = ET.fromstring(zf.read(slide_path))
            rels = relationships(zf, slide_number)
            objects = []

            for sp in root.findall(".//p:sp", NS):
                text = text_from_shape(sp)
                if not text:
                    continue
                xfrm = find_xfrm(sp)
                obj = {
                    "type": "text",
                    "text": text,
                    "box": xfrm,
                    "style": first_text_style(sp),
                }
                objects.append(obj)

            pic_index = 1
            for pic in root.findall(".//p:pic", NS):
                blip = pic.find(".//a:blip", NS)
                if blip is None:
                    continue
                rid = blip.attrib.get(f"{{{NS['r']}}}embed")
                media_path = rels.get(rid)
                if not media_path or media_path not in zf.namelist():
                    continue
                ext = Path(media_path).suffix.lower() or ".png"
                media_name = f"slide{slide_number:02d}_pic{pic_index:02d}{ext}"
                media_bytes = zf.read(media_path)
                (MEDIA_DIR / media_name).write_bytes(media_bytes)
                objects.append({
                    "type": "image",
                    "name": media_name,
                    "box": find_xfrm(pic),
                    "source_media": media_path,
                    "content_type": "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png",
                })
                pic_index += 1

            objects.sort(key=lambda o: (o["box"]["y"], o["box"]["x"]))
            manifest["slides"].append({
                "page": slide_number,
                "object_count": len(objects),
                "text_count": sum(1 for o in objects if o["type"] == "text"),
                "image_count": sum(1 for o in objects if o["type"] == "image"),
                "objects": objects,
            })

        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(MANIFEST)


if __name__ == "__main__":
    if not SOURCE.exists():
        raise SystemExit(f"missing source pptx: {SOURCE}")
    extract_manifest()
