#!/usr/bin/env python3
"""Convert supplied health-industry reports into governed Markdown knowledge assets.

The script is intentionally resumable. It hashes every source, processes one
canonical copy per byte-identical file, uses native PDF text first, and appends
macOS Vision OCR for pages containing embedded images or pages with little text.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from PIL import Image
from openpyxl import load_workbook
from pypdf import PdfReader


ROOTS = {
    "保健": Path("/Users/hinchamtsang/Downloads/行业文件/保健"),
    "功能性食品饮料": Path("/Users/hinchamtsang/Downloads/行业文件/功能性食品饮料"),
    "康养": Path("/Users/hinchamtsang/Downloads/行业文件/康养"),
    "养老": Path("/Users/hinchamtsang/Downloads/行业文件/养老"),
}
SUPPORTED = {".pdf", ".docx", ".doc", ".png", ".jpg", ".jpeg", ".xlsx", ".txt"}
IMAGE_TYPES = {".png", ".jpg", ".jpeg"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_slug(value: str) -> str:
    value = re.sub(r"\.[^.]+$", "", value).strip()
    value = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", value)
    return value.strip("-")[:70] or "untitled"


def clean_text(text: str) -> str:
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.replace("\x00", "").splitlines()]
    output: list[str] = []
    for line in lines:
        if line and (not output or output[-1] != line):
            output.append(line)
    return "\n".join(output)


def run_ocr(binary: Path, image: Path) -> str:
    if binary.name == "tesseract":
        command = [str(binary), str(image), "stdout", "-l", "chi_sim+eng", "--psm", "6"]
    else:
        command = [str(binary), str(image)]
    try:
        result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5)
    except subprocess.TimeoutExpired:
        return ""
    return clean_text(result.stdout) if result.returncode == 0 else ""


def pdf_page_image_count(page) -> int:
    try:
        return len(list(page.images))
    except Exception:
        return 0


def extract_embedded_image_ocr(page, page_number: int, ocr_binary: Path, tmp_root: Path) -> list[str]:
    """OCR embedded visual objects directly; this avoids re-OCRing native page text."""
    results: list[str] = []
    try:
        images = list(page.images)
    except Exception:
        return results
    for image_number, image_file in enumerate(images, start=1):
        try:
            image = image_file.image.convert("RGB")
            width, height = image.size
            if width * height < 12_000:
                continue
            if max(width, height) > 1600:
                image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
            image_path = tmp_root / f"embedded-{page_number}-{image_number}.png"
            image.save(image_path, format="PNG")
            recognized = run_ocr(ocr_binary, image_path)
            image_path.unlink(missing_ok=True)
            if recognized:
                results.append(f"图片 {image_number}：{recognized}")
        except Exception:
            continue
    return results


def extract_pdf(path: Path, ocr_binary: Path, pdftoppm: Path, tmp_root: Path) -> tuple[str, dict]:
    reader = PdfReader(str(path))
    page_records: list[tuple[int, str]] = []
    ocr_jobs: list[tuple[int, Path]] = []
    stats = {"pages": len(reader.pages), "ocr_pages": 0, "ocr_characters": 0, "text_characters": 0, "errors": []}
    for number, page in enumerate(reader.pages, start=1):
        try:
            native = clean_text(page.extract_text() or "")
        except Exception as exc:
            native = ""
            stats["errors"].append(f"page {number}: native-text {type(exc).__name__}")
        stats["text_characters"] += len(native)
        # OCR full pages without a usable text layer. Native PDF text is retained
        # verbatim, while this pass converts scans, flattened tables/charts, and
        # image-only pages to text without redundantly OCRing every decorative
        # image on otherwise searchable pages.
        if len(native) < 80:
            page_prefix = tmp_root / f"page-{number}"
            render = subprocess.run(
                [str(pdftoppm), "-f", str(number), "-l", str(number), "-r", "90", "-jpeg", "-singlefile", str(path), str(page_prefix)],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120,
            )
            image = page_prefix.with_suffix(".jpg")
            if render.returncode == 0 and image.exists():
                ocr_jobs.append((number, image))
            else:
                stats["errors"].append(f"page {number}: render failed")
        page_records.append((number, native))

    ocr_results: dict[int, str] = {}
    # Two concurrent OCR processes per source worker keeps the four foreground
    # workers within the local machine's practical CPU and memory envelope.
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(run_ocr, ocr_binary, image): (number, image) for number, image in ocr_jobs}
        for future in as_completed(futures):
            number, image = futures[future]
            try:
                result = future.result()
            except Exception as exc:
                result = ""
                stats["errors"].append(f"page {number}: OCR {type(exc).__name__}")
            image.unlink(missing_ok=True)
            if result:
                ocr_results[number] = result

    pages: list[str] = []
    for number, native in page_records:
        ocr = ocr_results.get(number, "")
        if ocr:
            stats["ocr_pages"] += 1
            stats["ocr_characters"] += len(ocr)
        parts = [f"## 第 {number} 页"]
        if native:
            parts.extend(["### 原生文本", native])
        if ocr:
            parts.extend(["### 图片 OCR 文本", ocr])
        if not native and not ocr:
            parts.append("【待审核：未能从本页抽取可用文本】")
        pages.append("\n\n".join(parts))
    return "\n\n---\n\n".join(pages), stats


def extract_docx(path: Path) -> tuple[str, dict]:
    doc = Document(str(path))
    blocks: list[str] = []
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            blocks.append(paragraph.text.strip())
    for table in doc.tables:
        rows = []
        for row in table.rows:
            cells = [clean_text(cell.text).replace("\n", "<br>") for cell in row.cells]
            rows.append(" | ".join(cells))
        if rows:
            blocks.extend(["| " + rows[0] + " |", "| " + " | ".join(["---"] * len(rows[0].split(" | "))) + " |"])
            blocks.extend("| " + row + " |" for row in rows[1:])
    return clean_text("\n\n".join(blocks)), {"pages": None, "ocr_pages": 0, "ocr_characters": 0, "text_characters": sum(len(item) for item in blocks), "errors": []}


def extract_doc(path: Path) -> tuple[str, dict]:
    result = subprocess.run(["/usr/bin/textutil", "-convert", "txt", "-stdout", str(path)], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    text = clean_text(result.stdout) if result.returncode == 0 else ""
    errors = [] if result.returncode == 0 else ["textutil conversion failed"]
    return text, {"pages": None, "ocr_pages": 0, "ocr_characters": 0, "text_characters": len(text), "errors": errors}


def extract_xlsx(path: Path) -> tuple[str, dict]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    output = []
    for sheet in workbook.worksheets:
        output.append(f"## 工作表：{sheet.title}")
        rows = []
        for row in sheet.iter_rows(values_only=True):
            values = ["" if value is None else str(value).replace("|", "\\|").replace("\n", "<br>") for value in row]
            if any(values): rows.append(values)
        if rows:
            output.append("| " + " | ".join(rows[0]) + " |")
            output.append("| " + " | ".join(["---"] * len(rows[0])) + " |")
            output.extend("| " + " | ".join(row) + " |" for row in rows[1:])
    text = "\n\n".join(output)
    return text, {"pages": None, "ocr_pages": 0, "ocr_characters": 0, "text_characters": len(text), "errors": []}


def extract_image(path: Path, ocr_binary: Path) -> tuple[str, dict]:
    text = run_ocr(ocr_binary, path)
    return text or "【待审核：未从独立图片识别到可用文字】", {"pages": 1, "ocr_pages": 1 if text else 0, "ocr_characters": len(text), "text_characters": 0, "errors": []}


def extract_text(path: Path, ocr_binary: Path, pdftoppm: Path, temp_parent: Path) -> tuple[str, dict]:
    ext = path.suffix.lower()
    with tempfile.TemporaryDirectory(prefix="health-ocr-", dir=temp_parent) as temp:
        temp_root = Path(temp)
        if ext == ".pdf": return extract_pdf(path, ocr_binary, pdftoppm, temp_root)
        if ext == ".docx": return extract_docx(path)
        if ext == ".doc": return extract_doc(path)
        if ext == ".xlsx": return extract_xlsx(path)
        if ext in IMAGE_TYPES: return extract_image(path, ocr_binary)
        if ext == ".txt":
            text = clean_text(path.read_text(encoding="utf-8", errors="replace"))
            return text, {"pages": None, "ocr_pages": 0, "ocr_characters": 0, "text_characters": len(text), "errors": []}
    raise ValueError(f"unsupported extension: {ext}")


def report_title(path: Path) -> str:
    return re.sub(r"\.[^.]+$", "", path.name).strip()


def md_document(title: str, category: str, path: Path, digest: str, stats: dict, content: str) -> str:
    lines = [
        "---",
        f'title: "{title.replace(chr(34), chr(39))}"',
        "asset_type: industry_report_conversion",
        f"industry_bucket: {category}",
        f"source_path: {path}",
        f"source_sha256: {digest}",
        f"source_filename: {path.name}",
        "review_status: extracted_pending_semantic_review",
        "authority_scope: external-source",
        "ocr_policy: native_text_plus_vision_ocr_for_image_pages",
        f"extracted_at: {datetime.now(timezone.utc).isoformat()}",
        "---",
        "",
        f"# {title}",
        "",
        "## 转换说明",
        f"- 来源：`{path}`",
        f"- SHA-256：`{digest}`",
        f"- 页数：{stats['pages'] if stats['pages'] is not None else '不适用'}；图片 OCR 页数：{stats['ocr_pages']}。",
        "- 本文保留来源文本与图片 OCR 文本；OCR 结果可能存在字符误识别，关键数据应回看原件核验。",
        "",
        "## 完整转换文本",
        "",
        content or "【待审核：未能抽取到正文】",
    ]
    if stats["errors"]:
        lines.extend(["", "## 抽取例外", *[f"- {item}" for item in stats["errors"]]])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--ocr-binary", required=True, type=Path)
    parser.add_argument("--pdftoppm", required=True, type=Path)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--force", action="store_true", help="rebuild matching conversions (for upgraded OCR coverage)")
    parser.add_argument("--resume", action="store_true", help="reuse the existing source manifest instead of hashing every source again")
    parser.add_argument("--resume-from", type=Path, help="read an existing manifest but write progress to --manifest-name")
    parser.add_argument("--buckets", nargs="+", choices=sorted(ROOTS), help="process only named source buckets")
    parser.add_argument("--manifest-name", default="conversion-manifest.csv", help="independent manifest filename for a bucket worker")
    parser.add_argument("--shard-index", type=int, help="zero-based deterministic worker shard")
    parser.add_argument("--shard-total", type=int, help="number of deterministic worker shards")
    args = parser.parse_args()
    if (args.shard_index is None) != (args.shard_total is None) or (args.shard_total is not None and not 0 <= args.shard_index < args.shard_total):
        parser.error("--shard-index and --shard-total must be supplied together, with 0 <= index < total")
    out = args.output.resolve()
    docs_dir = out / "kb" / "reports"
    meta_dir = out / "source"
    temp_dir = out / "缓存/临时渲染/tmp"
    docs_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)
    temp_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = meta_dir / args.manifest_name
    resume_path = args.resume_from or manifest_path
    if (args.resume or args.resume_from) and resume_path.exists():
        with resume_path.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        canonical = {row["sha256"]: {"id": row["canonical_id"], "output_path": row["output_path"]} for row in rows if row["canonical_id"]}
    else:
        all_files = []
        selected_roots = ROOTS if not args.buckets else {bucket: ROOTS[bucket] for bucket in args.buckets}
        for bucket, root in selected_roots.items():
            if root.exists():
                all_files.extend((bucket, path) for path in sorted(root.rglob("*")) if path.is_file())
        rows = []
        canonical: dict[str, dict] = {}
        for index, (bucket, path) in enumerate(all_files, start=1):
            digest = sha256(path)
            ext = path.suffix.lower()
            row = {"bucket": bucket, "source_path": str(path), "filename": path.name, "extension": ext or "[none]", "sha256": digest, "status": "", "canonical_id": "", "output_path": "", "note": ""}
            if ext not in SUPPORTED:
                row.update(status="excluded", note="incomplete_download_or_unsupported_media")
            elif digest in canonical:
                row.update(status="duplicate", canonical_id=canonical[digest]["id"], output_path=canonical[digest]["output_path"], note="byte_identical_duplicate")
            else:
                doc_id = f"{safe_slug(path.name)}-{digest[:12]}"
                row["canonical_id"] = doc_id
                output_path = docs_dir / f"{doc_id}.md"
                row["output_path"] = str(output_path.relative_to(out))
                canonical[digest] = {"id": doc_id, "output_path": row["output_path"]}
            rows.append(row)
    count = 0
    for row in rows:
        if args.shard_total is not None and int(row["sha256"][:8], 16) % args.shard_total != args.shard_index:
            continue
        if (row["status"] and (not args.force or row["status"] in {"duplicate", "excluded"})) or (args.limit and count >= args.limit):
            continue
        source = Path(row["source_path"])
        target = out / row["output_path"]
        if not args.force and target.exists() and f"source_sha256: {row['sha256']}" in target.read_text(encoding="utf-8", errors="ignore")[:2000]:
            row.update(status="reused", note="matching_existing_conversion")
            count += 1
            continue
        try:
            content, stats = extract_text(source, args.ocr_binary, args.pdftoppm, temp_dir)
            target.write_text(md_document(report_title(source), row["bucket"], source, row["sha256"], stats, content), encoding="utf-8")
            row.update(status="converted", note=json.dumps(stats, ensure_ascii=False))
        except Exception as exc:
            row.update(status="failed", note=f"{type(exc).__name__}: {exc}")
        count += 1
        with manifest_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
            writer.writeheader(); writer.writerows(rows)
        print(json.dumps({"processed": count, "status": row["status"], "id": row["canonical_id"], "source": row["filename"]}, ensure_ascii=False), flush=True)
    with manifest_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader(); writer.writerows(rows)
    summary = Counter(row["status"] or "unprocessed" for row in rows)
    (meta_dir / "conversion-summary.json").write_text(json.dumps({"generated_at": datetime.now(timezone.utc).isoformat(), "source_files": len(rows), "status_counts": summary, "canonical_files": len(canonical)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"source_files": len(rows), "status_counts": summary, "canonical_files": len(canonical), "processed_this_run": count}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
