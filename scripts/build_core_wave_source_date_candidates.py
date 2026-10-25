#!/usr/bin/env python3
"""Extract conservative, redacted source-date candidates for a core review wave."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_core_review_wave as wave
from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/core-wave-source-date-candidates-v1"
ISO_DATE = re.compile(r"(?<!\d)(20\d{2})[-/.](0?[1-9]|1[0-2])[-/.](0?[1-9]|[12]\d|3[01])(?!\d)")
CN_DATE = re.compile(r"(?<!\d)(20\d{2})年(0?[1-9]|1[0-2])月(0?[1-9]|[12]\d|3[01])日")
COMPACT_DATE = re.compile(r"(?<!\d)(20\d{2})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])(?!\d)")
CONTEXT_LABELS = {
    "source_date": ("source_date", "来源日期", "资料日期", "publication_date", "发布日期"),
    "captured_at": ("captured", "captured_at", "采集时间", "收集时间"),
    "generated_at": ("generated_at", "生成时间"),
    "organized_at": ("整理时间", "编撰时间"),
    "user_instruction": ("用户当前指令", "用户指令", "当前任务", "当前 codex 对话"),
    "reviewed_at": ("last_reviewed", "reviewed_at", "复核时间", "审核时间"),
    "updated_at": ("updated_at", "更新时间"),
    "created_at": ("created_at", "创建时间"),
}


class DateCandidateError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise DateCandidateError(message)


def normalize_date(year: str, month: str, day: str) -> str | None:
    try:
        return date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return None


def line_label(line: str) -> str | None:
    folded = line.casefold()
    for label, tokens in CONTEXT_LABELS.items():
        if any(token.casefold() in folded for token in tokens):
            return label
    return None


def extract_text_candidates(text: str) -> list[dict]:
    candidates = set()
    for line in text.splitlines():
        label = line_label(line)
        if label is None:
            continue
        for pattern in (ISO_DATE, CN_DATE):
            for match in pattern.finditer(line):
                value = normalize_date(*match.groups())
                if value:
                    candidates.add((value, label))
    return [{"value": value, "evidence_type": label, "confidence":
             "strong" if label == "source_date" else "candidate_only"}
            for value, label in sorted(candidates)]


def extract_filename_candidates(name: str) -> list[dict]:
    values = set()
    for match in COMPACT_DATE.finditer(name):
        value = normalize_date(*match.groups())
        if value:
            values.add(value)
    return [{"value": value, "evidence_type": "source_filename",
             "confidence": "candidate_only"} for value in sorted(values)]


def build(root: Path, wave_path: Path, output: Path) -> dict:
    require(wave_path.is_file() and not wave_path.is_symlink(), "wave missing or symlinked")
    manifest = json.loads(wave_path.read_text(encoding="utf-8"))
    require(manifest.get("schema_version") == wave.SCHEMA
            and manifest.get("document_count") == 25, "wave schema or coverage mismatch")
    documents = []
    for row in manifest["documents"]:
        found = []
        for source in row["sources"]:
            path = root / row["asset_path"] / source["relative_path"]
            require(path.is_file() and not path.is_symlink(), "source missing or symlinked")
            require(validator.sha256_file(path) == source["sha256"], "source hash drift")
            source_candidates = extract_filename_candidates(path.name)
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeError, OSError):
                text = ""
            source_candidates.extend(extract_text_candidates(text))
            for candidate in source_candidates:
                found.append({"global_source_key": source["global_source_key"],
                              "source_basename": path.name, **candidate})
        unique = {(item["global_source_key"], item["value"], item["evidence_type"]): item
                  for item in found}
        candidates = [unique[key] for key in sorted(unique)]
        documents.append({"knowledge_id": row["knowledge_id"], "title": row["title"],
                          "document_path": row["document_path"],
                          "candidates": candidates,
                          "candidate_count": len(candidates),
                          "approved_source_date": None,
                          "decision": "pending_source_date_review"})
    counts = Counter("has_candidates" if row["candidate_count"] else "no_candidates"
                     for row in documents)
    result = {"schema_version": SCHEMA, "wave_id": manifest["wave_id"],
              "document_count": len(documents), "candidate_coverage": dict(counts),
              "approved_source_dates": 0, "mutation_authority": False,
              "knowledge_mutated": False, "matched_source_text_emitted": False,
              "documents": documents,
              "boundary": "redacted date candidates only; no source_date approval or knowledge mutation"}
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    rows = [{"knowledge_id": row["knowledge_id"], "title": row["title"],
             "candidate_count": row["candidate_count"],
             "candidate_dates": ", ".join(sorted({c["value"] for c in row["candidates"]})) or "none",
             "decision": row["decision"]} for row in documents]
    markdown = "\n".join(["# Core Wave 1 Source-Date Candidates", "",
        f"- Documents with candidates: `{counts.get('has_candidates', 0)}`",
        f"- Documents without candidates: `{counts.get('no_candidates', 0)}`",
        "- Approved source dates: `0`", "- Knowledge mutation: `none`", "",
        "Dates are redacted candidates from whitelisted source labels or filenames. They are not approved source dates.", "",
        common.table(("knowledge_id", "title", "candidate_count", "candidate_dates", "decision"), rows).rstrip(), ""])
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".source-dates-", dir=output.parent))
    try:
        common.write_text(temporary, temporary / "candidates.json",
                          json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "SOURCE_DATE_CANDIDATES.md", markdown)
        common.write_text(temporary, temporary / "README.md",
                          "# Source-Date Candidate Research\n\nCandidate evidence only; no source date is approved or written back.\n")
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "wave_id": result["wave_id"],
            "document_count": len(documents), "candidate_coverage": dict(counts),
            "approved_source_dates": 0, "mutation_authority": False,
            "knowledge_mutated": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--wave", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        result = build(args.root.resolve(), args.wave.resolve(), args.output.resolve(strict=False))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (DateCandidateError, common.CandidateError, OSError, UnicodeError,
            ValueError, KeyError, TypeError) as exc:
        print("source-date candidate build refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
