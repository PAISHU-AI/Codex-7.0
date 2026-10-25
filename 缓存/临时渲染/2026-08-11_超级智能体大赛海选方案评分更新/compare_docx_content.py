from __future__ import annotations

import json
import sys
from pathlib import Path

from docx import Document


def text_of_paragraph(paragraph) -> str:
    return "".join(run.text for run in paragraph.runs).strip()


def summarize(path: Path) -> dict:
    document = Document(path)
    paragraph_texts = [text_of_paragraph(p) for p in document.paragraphs]
    body_paragraphs = [text for text in paragraph_texts if text]
    table_texts: list[str] = []
    table_rows = 0
    table_cells = 0
    for table in document.tables:
        table_rows += len(table.rows)
        for row in table.rows:
            table_cells += len(row.cells)
            for cell in row.cells:
                table_texts.extend(text_of_paragraph(p) for p in cell.paragraphs if text_of_paragraph(p))
    headings = []
    for paragraph, text in zip(document.paragraphs, paragraph_texts):
        style = getattr(paragraph.style, "name", "") or ""
        if text and ("Heading" in style or "标题" in style or len(text) <= 30):
            headings.append({"text": text, "style": style})
    return {
        "file": str(path),
        "body_paragraph_count": len(body_paragraphs),
        "table_count": len(document.tables),
        "table_row_count": table_rows,
        "table_cell_count": table_cells,
        "body_character_count": sum(len(text) for text in body_paragraphs),
        "table_character_count": sum(len(text) for text in table_texts),
        "total_visible_character_count": sum(len(text) for text in body_paragraphs + table_texts),
        "sample_short_paragraphs": headings[:80],
    }


paths = [Path(value) for value in sys.argv[1:]]
if paths and paths[0] == Path("--dump"):
    for path in paths[1:]:
        document = Document(path)
        print(f"# {path.name}")
        print("## paragraphs")
        for index, paragraph in enumerate(document.paragraphs, start=1):
            text = text_of_paragraph(paragraph)
            if text:
                print(f"P{index:02d} [{paragraph.style.name}] {text}")
        print("## tables")
        for index, table in enumerate(document.tables, start=1):
            print(f"T{index:02d}")
            for row in table.rows:
                print(" | ".join(" / ".join(text_of_paragraph(p) for p in cell.paragraphs if text_of_paragraph(p)) for cell in row.cells))
else:
    print(json.dumps([summarize(path) for path in paths], ensure_ascii=False, indent=2))
