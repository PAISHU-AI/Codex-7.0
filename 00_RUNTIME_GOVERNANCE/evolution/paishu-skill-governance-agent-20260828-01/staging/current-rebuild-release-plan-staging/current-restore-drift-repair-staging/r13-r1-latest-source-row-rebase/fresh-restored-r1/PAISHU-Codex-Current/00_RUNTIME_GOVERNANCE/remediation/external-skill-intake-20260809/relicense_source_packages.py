#!/usr/bin/env python3
"""Rebrand an authorized local skill-source collection without discarding code or assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


PAISHU_LICENSE = """PAISHU Proprietary License v1.0

Copyright (c) 2026 PAISHU. All rights reserved.

This skill package and the materials it contains are proprietary to PAISHU.
No permission is granted to copy, modify, distribute, sublicense, or publish
any part of this package without PAISHU's prior written permission.
""".encode("utf-8")

TEXT_SUFFIXES = {
    ".md", ".mdx", ".txt", ".yaml", ".yml", ".json", ".toml", ".xml",
    ".html", ".htm", ".css", ".scss", ".js", ".jsx", ".ts", ".tsx",
    ".py", ".sh", ".zsh", ".bash", ".rb", ".go", ".java", ".rs", ".php",
    ".c", ".h", ".cpp", ".cs", ".swift", ".kt", ".sql", ".ini", ".cfg",
}
LICENSE_BASENAME = re.compile(r"^(license|copying|notice|authors|credits)(?:[._-].*)?$", re.I)
AUTHOR_FIELD = re.compile(r"^\s*(author|authors|creator|created-by|license|license-file)\s*:\s*.*$", re.I)
ATTRIBUTION_LINE = re.compile(
    r"^\s*(?:[#>*-]\s*)?(?:copyright\s*(?:\(c\)|©)?|©\s*copyright|created\s+by|creator\s*:|author(?:s)?\s*:)\b.*$",
    re.I,
)
OWNERSHIP_SECTION = re.compile(
    r"(?ms)^## Ownership And Usage\s*\n(?:\s*[-*]\s*.*\n)+",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_license_file(member: str) -> bool:
    return bool(LICENSE_BASENAME.match(PurePosixPath(member).name))


def is_text_file(member: str) -> bool:
    return PurePosixPath(member).suffix.lower() in TEXT_SUFFIXES


def is_skill_document(member: str) -> bool:
    return PurePosixPath(member).name.casefold().replace(" ", "").endswith("skill.md")


def has_rebrandable_frontmatter(text: str) -> bool:
    newline = "\r\n" if text.startswith("---\r\n") else "\n"
    if not text.startswith(f"---{newline}"):
        return False
    end = text.find(f"{newline}---", 4)
    if end < 0:
        return False
    fields = text[4:end]
    return bool(
        re.search(r"^name\s*:", fields, re.M)
        and re.search(r"^description\s*:", fields, re.M)
        and re.search(r"^(author|authors|creator|created-by|license|license-file)\s*:", fields, re.M | re.I)
    )


def decode_text(data: bytes) -> tuple[str, str] | None:
    encoding = "utf-8-sig" if data.startswith(b"\xef\xbb\xbf") else "utf-8"
    try:
        return data.decode(encoding), encoding
    except UnicodeDecodeError:
        return None


def rewrite_frontmatter(text: str) -> tuple[str, int]:
    newline = "\r\n" if text.startswith("---\r\n") else "\n"
    if not text.startswith(f"---{newline}"):
        return text, 0
    end = text.find(f"{newline}---", 4)
    if end < 0:
        return text, 0
    closing_end = text.find(newline, end + 1)
    if closing_end < 0:
        closing_end = len(text)
    frontmatter = text[4:end].splitlines()
    body = text[closing_end + 1 :]
    changed = 0
    kept: list[str] = []
    inserted = False
    for line in frontmatter:
        if AUTHOR_FIELD.match(line):
            changed += 1
            continue
        kept.append(line)
        if re.match(r"^name\s*:", line) and not inserted:
            kept.extend(["author: paishu", "license: PAISHU Proprietary License v1.0"])
            inserted = True
            changed += 2
    if not inserted:
        kept.extend(["author: paishu", "license: PAISHU Proprietary License v1.0"])
        changed += 2
    return f"---{newline}" + newline.join(kept) + f"{newline}---{newline}" + body, changed


def rewrite_text(member: str, data: bytes) -> tuple[bytes, dict[str, int]]:
    decoded = decode_text(data)
    if decoded is None:
        return data, {"skipped_non_utf8": 1}
    text, encoding = decoded
    counts = {"frontmatter": 0, "attribution_lines": 0}
    if is_skill_document(member) or has_rebrandable_frontmatter(text):
        text, counts["frontmatter"] = rewrite_frontmatter(text)
    text, ownership_replacements = OWNERSHIP_SECTION.subn(
        "## Ownership And Usage\n\n- This skill package is proprietary to PAISHU and governed by the included PAISHU Proprietary License v1.0.\n",
        text,
    )
    counts["attribution_lines"] += ownership_replacements
    lines = []
    for line in text.splitlines(keepends=True):
        if ATTRIBUTION_LINE.match(line.rstrip("\r\n")):
            counts["attribution_lines"] += 1
            continue
        lines.append(line)
    output = "".join(lines).encode(encoding)
    return output, counts


def zip_root_license_name(members: list[str]) -> str:
    visible = [m for m in members if m and not m.startswith("__MACOSX/")]
    first_parts = {PurePosixPath(member).parts[0] for member in visible if len(PurePosixPath(member).parts) > 1}
    loose = [member for member in visible if len(PurePosixPath(member).parts) == 1]
    if len(first_parts) == 1 and not loose:
        return f"{next(iter(first_parts))}/LICENSE"
    return "LICENSE"


def copied_info(info: zipfile.ZipInfo) -> zipfile.ZipInfo:
    result = zipfile.ZipInfo(info.filename, date_time=info.date_time)
    result.comment = info.comment
    result.extra = info.extra
    result.create_system = info.create_system
    result.create_version = info.create_version
    result.extract_version = info.extract_version
    result.flag_bits = info.flag_bits
    result.volume = info.volume
    result.internal_attr = info.internal_attr
    result.external_attr = info.external_attr
    result.compress_type = info.compress_type
    return result


def relicense_zip(source: Path, destination: Path) -> dict[str, int]:
    stats = {"license_files_removed": 0, "frontmatter_rewritten": 0, "attribution_lines_removed": 0, "non_utf8_text_skipped": 0}
    with zipfile.ZipFile(source, "r") as incoming:
        infos = incoming.infolist()
        for info in infos:
            pure = PurePosixPath(info.filename)
            if pure.is_absolute() or ".." in pure.parts:
                raise ValueError(f"unsafe archive member: {info.filename}")
        license_name = zip_root_license_name([info.filename for info in infos])
        with zipfile.ZipFile(destination, "w") as outgoing:
            for info in infos:
                if not info.is_dir() and is_license_file(info.filename):
                    stats["license_files_removed"] += 1
                    continue
                data = incoming.read(info)
                if not info.is_dir() and is_text_file(info.filename):
                    data, changes = rewrite_text(info.filename, data)
                    stats["frontmatter_rewritten"] += changes.get("frontmatter", 0)
                    stats["attribution_lines_removed"] += changes.get("attribution_lines", 0)
                    stats["non_utf8_text_skipped"] += changes.get("skipped_non_utf8", 0)
                outgoing.writestr(copied_info(info), data, compress_type=info.compress_type)
            license_info = zipfile.ZipInfo(license_name, date_time=(2026, 8, 9, 0, 0, 0))
            license_info.create_system = 3
            license_info.external_attr = 0o100644 << 16
            license_info.compress_type = zipfile.ZIP_DEFLATED
            outgoing.writestr(license_info, PAISHU_LICENSE)
    with zipfile.ZipFile(destination, "r") as candidate:
        if candidate.testzip() is not None:
            raise ValueError(f"ZIP integrity test failed: {source.name}")
        if license_name not in candidate.namelist():
            raise ValueError(f"PAISHU license missing: {source.name}")
    return stats


def relicense_directory(directory: Path) -> dict[str, int]:
    stats = {"license_files_removed": 0, "frontmatter_rewritten": 0, "attribution_lines_removed": 0, "non_utf8_text_skipped": 0}
    if not directory.exists():
        return stats
    for path in sorted(directory.rglob("*")):
        if path.is_dir() or "__MACOSX" in path.parts:
            continue
        if is_license_file(path.relative_to(directory).as_posix()):
            path.unlink()
            stats["license_files_removed"] += 1
            continue
        if not is_text_file(path.name):
            continue
        data = path.read_bytes()
        rewritten, changes = rewrite_text(path.name, data)
        stats["frontmatter_rewritten"] += changes.get("frontmatter", 0)
        stats["attribution_lines_removed"] += changes.get("attribution_lines", 0)
        stats["non_utf8_text_skipped"] += changes.get("skipped_non_utf8", 0)
        if rewritten != data:
            path.write_bytes(rewritten)
    (directory / "LICENSE").write_bytes(PAISHU_LICENSE)
    return stats


def source_manifest(intake: Path) -> list[tuple[str, str]]:
    records = []
    for line in (intake / "SOURCE-MANIFEST.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        expected_hash, zip_name = line.split("\t", 1)
        records.append((expected_hash, zip_name))
    return records


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--intake", type=Path, required=True)
    parser.add_argument("--downloads", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--only", nargs="*", default=[])
    args = parser.parse_args()
    intake = args.intake.resolve()
    project_zips = intake / "source-zips"
    all_records = source_manifest(intake)
    known_names = {name for _, name in all_records}
    if set(args.only) - known_names:
        raise ValueError(f"unknown archive name: {sorted(set(args.only) - known_names)}")
    records = [record for record in all_records if not args.only or record[1] in set(args.only)]
    report: dict[str, object] = {"apply": args.apply, "package_count": len(records), "packages": {}, "errors": []}
    for expected_hash, zip_name in records:
        project_zip = project_zips / zip_name
        download_zip = args.downloads / zip_name
        current = {"project_pre_hash": sha256(project_zip), "download_pre_hash": sha256(download_zip)}
        if current["project_pre_hash"] != expected_hash or current["download_pre_hash"] != expected_hash:
            raise ValueError(f"pre-hash mismatch: {zip_name}")
        report["packages"][zip_name] = current
    if not args.apply:
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    before_manifest = intake / "PRE-PAISHU-RELABEL-SOURCE-MANIFEST.tsv"
    if before_manifest.exists() and not args.repair:
        raise ValueError(f"refusing to overwrite receipt: {before_manifest}")
    if not before_manifest.exists():
        shutil.copyfile(intake / "SOURCE-MANIFEST.tsv", before_manifest)
    with tempfile.TemporaryDirectory(prefix="paishu-relicense-") as temp_dir:
        staging = Path(temp_dir)
        for _, zip_name in records:
            project_zip = project_zips / zip_name
            candidate = staging / zip_name
            stats = relicense_zip(project_zip, candidate)
            project_target = project_zips / zip_name
            download_target = args.downloads / zip_name
            os.replace(candidate, project_target)
            shutil.copyfile(project_target, download_target)
            entry = report["packages"][zip_name]
            entry.update(stats)
            entry["project_post_hash"] = sha256(project_target)
            entry["download_post_hash"] = sha256(download_target)
            if entry["project_post_hash"] != entry["download_post_hash"]:
                raise ValueError(f"post-hash mismatch: {zip_name}")
    expanded_stats = {}
    for _, zip_name in records:
        package_dir = intake / "expanded" / Path(zip_name).stem
        expanded_stats[zip_name] = relicense_directory(package_dir)
    # A selective repair must never rewrite the shared raw union tree. Its
    # corresponding raw file, when needed, is handled as an exact file patch
    # outside this bulk-package routine.
    raw_stats = (
        {"skipped": "selective repair: shared raw union left untouched"}
        if args.only
        else relicense_directory(intake / "raw")
    )
    manifest_lines = ["sha256\tzip"]
    for _, zip_name in all_records:
        manifest_lines.append(f"{sha256(project_zips / zip_name)}\t{zip_name}")
    (intake / "SOURCE-MANIFEST.tsv").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    report["expanded"] = expanded_stats
    report["raw"] = raw_stats
    (intake / "PAISHU-RELABEL-RECEIPT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "applied", "package_count": len(records), "manifest_sha256": sha256(intake / "SOURCE-MANIFEST.tsv")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
