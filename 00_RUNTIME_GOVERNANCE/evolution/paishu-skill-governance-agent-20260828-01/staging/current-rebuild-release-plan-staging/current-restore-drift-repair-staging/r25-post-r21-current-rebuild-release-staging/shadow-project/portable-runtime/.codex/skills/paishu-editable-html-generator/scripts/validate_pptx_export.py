#!/usr/bin/env python3
"""Validate browser-generated editable PPTX structure without third-party packages."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


REQUIRED_PARTS = {
    "[Content_Types].xml",
    "_rels/.rels",
    "ppt/presentation.xml",
    "ppt/_rels/presentation.xml.rels",
}
FORBIDDEN_EDITOR_TEXT = {
    "文字编辑",
    "替换素材",
    "导出海报",
    "导出 Word",
    "导出 MD",
    "下载 PDF",
    "导出 PPTX",
    "保存新版 HTML",
}
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}
EMU_PER_INCH = 914400


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--expected-slides", type=int, required=True)
    parser.add_argument("--expected-text", action="append", default=[])
    parser.add_argument("--require-picture", action="store_true")
    parser.add_argument("--expected-width-in", type=float)
    parser.add_argument("--expected-height-in", type=float)
    return parser.parse_args()


def fail(code: str) -> None:
    print(json.dumps({"ok": False, "error": code}, ensure_ascii=False))
    raise SystemExit(1)


def slide_number(path: str) -> int:
    match = re.search(r"slide(\d+)\.xml$", path)
    return int(match.group(1)) if match else 0


def main() -> None:
    args = parse_args()
    if not args.pptx.is_file() or args.pptx.is_symlink():
        fail("PPTX_MISSING_OR_SYMLINK")
    raw = args.pptx.read_bytes()
    if len(raw) < 4 or raw[:2] != b"PK":
        fail("PPTX_ZIP_SIGNATURE_INVALID")
    try:
        with zipfile.ZipFile(args.pptx) as archive:
            if archive.testzip() is not None:
                fail("PPTX_ZIP_CRC_INVALID")
            names = set(archive.namelist())
            missing = sorted(REQUIRED_PARTS - names)
            if missing:
                fail(f"PPTX_REQUIRED_PARTS_MISSING:{','.join(missing)}")
            try:
                presentation_root = ET.fromstring(archive.read("ppt/presentation.xml"))
            except ET.ParseError:
                fail("PPTX_PRESENTATION_XML_INVALID")
            slide_size = presentation_root.find("p:sldSz", NS)
            if slide_size is None:
                fail("PPTX_SLIDE_SIZE_MISSING")
            slide_width_in = int(slide_size.attrib.get("cx", "0")) / EMU_PER_INCH
            slide_height_in = int(slide_size.attrib.get("cy", "0")) / EMU_PER_INCH
            if args.expected_width_in is not None and abs(slide_width_in - args.expected_width_in) > 0.01:
                fail(f"PPTX_SLIDE_WIDTH_MISMATCH:{slide_width_in:.3f}")
            if args.expected_height_in is not None and abs(slide_height_in - args.expected_height_in) > 0.01:
                fail(f"PPTX_SLIDE_HEIGHT_MISMATCH:{slide_height_in:.3f}")
            slides = sorted(
                (name for name in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)),
                key=slide_number,
            )
            if len(slides) != args.expected_slides:
                fail(f"PPTX_SLIDE_COUNT_MISMATCH:{len(slides)}")
            text_values: list[str] = []
            shape_count = 0
            picture_count = 0
            for slide in slides:
                try:
                    root = ET.fromstring(archive.read(slide))
                except ET.ParseError:
                    fail(f"PPTX_SLIDE_XML_INVALID:{slide}")
                text_values.extend(node.text or "" for node in root.findall(".//a:t", NS))
                shape_count += len(root.findall(".//p:sp", NS))
                picture_count += len(root.findall(".//p:pic", NS))
            combined = "".join(text_values)
            if not combined.strip() or shape_count == 0:
                fail("PPTX_NATIVE_TEXT_SHAPE_MISSING")
            for expected in args.expected_text:
                if expected not in combined:
                    fail(f"PPTX_EXPECTED_TEXT_MISSING:{expected}")
            forbidden = sorted(text for text in FORBIDDEN_EDITOR_TEXT if text in combined)
            if forbidden:
                fail(f"PPTX_EDITOR_TEXT_PRESENT:{','.join(forbidden)}")
            media_files = sorted(name for name in names if name.startswith("ppt/media/") and not name.endswith("/"))
            if args.require_picture and (picture_count == 0 or not media_files):
                fail("PPTX_NATIVE_PICTURE_MISSING")
    except zipfile.BadZipFile:
        fail("PPTX_BAD_ZIP")

    print(
        json.dumps(
            {
                "ok": True,
                "path": str(args.pptx.resolve()),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "bytes": len(raw),
                "slides": len(slides),
                "native_shape_count": shape_count,
                "native_picture_count": picture_count,
                "media_file_count": len(media_files),
                "native_text_values": text_values,
                "slide_width_in": round(slide_width_in, 3),
                "slide_height_in": round(slide_height_in, 3),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
