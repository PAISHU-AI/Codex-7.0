#!/usr/bin/env python3
import argparse
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def read_xml(zf: zipfile.ZipFile, name: str):
    try:
        return ET.fromstring(zf.read(name))
    except KeyError:
        return None


def rels_for(zf: zipfile.ZipFile, part: str):
    p = Path(part)
    rels_name = str(p.parent / "_rels" / f"{p.name}.rels")
    rels = {}
    root = read_xml(zf, rels_name)
    if root is None:
        return rels
    for rel in root.findall("rel:Relationship", NS):
        rels[rel.attrib.get("Id", "")] = {
            "type": rel.attrib.get("Type", ""),
            "target": rel.attrib.get("Target", ""),
        }
    return rels


def resolve_part(base_part: str, target: str):
    if target.startswith("/"):
        return target.lstrip("/")
    base = Path(base_part).parent
    return str((base / target).as_posix())


def extract_paragraphs(root):
    paragraphs = []
    for p in root.findall(".//a:p", NS):
        runs = []
        for node in p.iter():
            if node.tag == f"{{{NS['a']}}}t" and node.text:
                runs.append(node.text)
            elif node.tag == f"{{{NS['a']}}}br":
                runs.append("\n")
        text = normalize_space("".join(runs))
        if text:
            paragraphs.append(text)
    return paragraphs


def unique_ordered(items):
    seen = set()
    out = []
    for item in items:
        key = item.strip()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(key)
    return out


def extract_shape_text(root):
    shapes = []
    for sp in root.findall(".//p:sp", NS):
        c_nv_pr = sp.find(".//p:cNvPr", NS)
        name = c_nv_pr.attrib.get("name", "") if c_nv_pr is not None else ""
        paragraphs = extract_paragraphs(sp)
        if paragraphs:
            shapes.append({"name": name, "text": paragraphs})
    return shapes


def extract_tables(root):
    tables = []
    for tbl in root.findall(".//a:tbl", NS):
        rows = []
        for tr in tbl.findall("a:tr", NS):
            row = []
            for tc in tr.findall("a:tc", NS):
                row.append(" ".join(extract_paragraphs(tc)))
            if any(cell.strip() for cell in row):
                rows.append(row)
        if rows:
            tables.append(rows)
    return tables


def extract_images(root, rels):
    images = []
    for blip in root.findall(".//a:blip", NS):
        rid = blip.attrib.get(f"{{{NS['r']}}}embed") or blip.attrib.get(f"{{{NS['r']}}}link")
        target = rels.get(rid, {}).get("target") if rid else None
        if target:
            images.append({"rid": rid, "target": target})
    return images


def title_guess(paragraphs):
    for text in paragraphs:
        compact = normalize_space(text)
        if 2 <= len(compact) <= 80:
            return compact
    return paragraphs[0][:80] if paragraphs else ""


def slide_order(zf):
    pres = read_xml(zf, "ppt/presentation.xml")
    rels = rels_for(zf, "ppt/presentation.xml")
    if pres is None:
        return []
    ordered = []
    for sld_id in pres.findall(".//p:sldId", NS):
        rid = sld_id.attrib.get(f"{{{NS['r']}}}id")
        target = rels.get(rid, {}).get("target")
        if target:
            ordered.append(resolve_part("ppt/presentation.xml", target))
    return ordered


def presentation_size(zf):
    pres = read_xml(zf, "ppt/presentation.xml")
    if pres is None:
        return {}
    sld_sz = pres.find(".//p:sldSz", NS)
    if sld_sz is None:
        return {}
    cx = int(sld_sz.attrib.get("cx", "0"))
    cy = int(sld_sz.attrib.get("cy", "0"))
    return {
        "cx_emu": cx,
        "cy_emu": cy,
        "width_in": round(cx / 914400, 3) if cx else None,
        "height_in": round(cy / 914400, 3) if cy else None,
        "ratio": round(cx / cy, 4) if cx and cy else None,
    }


def extract_deck(path: Path):
    with zipfile.ZipFile(path) as zf:
        slides = []
        media = [n for n in zf.namelist() if n.startswith("ppt/media/")]
        embeddings = [n for n in zf.namelist() if n.startswith("ppt/embeddings/")]
        for idx, slide_part in enumerate(slide_order(zf), start=1):
            root = read_xml(zf, slide_part)
            if root is None:
                continue
            rels = rels_for(zf, slide_part)
            shape_text = extract_shape_text(root)
            paragraphs = unique_ordered([t for sh in shape_text for t in sh["text"]])
            notes = []
            notes_rel = next((r for r in rels.values() if r["type"].endswith("/notesSlide")), None)
            if notes_rel:
                notes_part = resolve_part(slide_part, notes_rel["target"])
                notes_root = read_xml(zf, notes_part)
                if notes_root is not None:
                    notes = unique_ordered(extract_paragraphs(notes_root))
            slides.append(
                {
                    "slide_number": idx,
                    "part": slide_part,
                    "title_guess": title_guess(paragraphs),
                    "paragraphs": paragraphs,
                    "notes": notes,
                    "tables": extract_tables(root),
                    "images": extract_images(root, rels),
                    "text_char_count": sum(len(x) for x in paragraphs),
                }
            )
        all_text = "\n".join("\n".join(s["paragraphs"]) for s in slides)
        return {
            "path": str(path),
            "file_name": path.name,
            "size_bytes": path.stat().st_size,
            "presentation_size": presentation_size(zf),
            "slide_count": len(slides),
            "media_count": len(media),
            "embedding_count": len(embeddings),
            "total_text_chars": len(all_text),
            "slides": slides,
        }


def write_summary(data, out_path: Path):
    lines = []
    for deck in data["decks"]:
        lines.append(f"# {deck['file_name']}")
        lines.append(
            f"slides={deck['slide_count']} media={deck['media_count']} chars={deck['total_text_chars']} size={deck['presentation_size']}"
        )
        for s in deck["slides"]:
            text = " | ".join(s["paragraphs"][:4])
            if len(text) > 260:
                text = text[:260] + "..."
            lines.append(f"{s['slide_number']:03d}. {s['title_guess']} :: {text}")
            if s["notes"]:
                note = " | ".join(s["notes"][:2])
                lines.append(f"     notes: {note[:220]}")
        lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-summary", required=True)
    parser.add_argument("pptx", nargs="+")
    args = parser.parse_args()
    decks = [extract_deck(Path(p)) for p in args.pptx]
    data = {"decks": decks}
    Path(args.out_json).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    write_summary(data, Path(args.out_summary))


if __name__ == "__main__":
    main()
