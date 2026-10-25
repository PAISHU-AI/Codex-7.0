#!/usr/bin/env python3
"""Build a read-only, byte-bound queue for historical-year language in health KB.

The queue is evidence for review, not a fact check or a knowledge-state update.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


LEDGER_REL = Path(
    "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/"
    "FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json"
)
OUTPUT_STEM = "HEALTH_FORECAST_194_TEMPORAL_QUEUE__20260926"
DISPOSITIONS = {
    "review_health_pdf_missing",
    "review_health_nonpdf_missing",
    "review_health_pdf_mismatch",
}
SECTION_START = re.compile(r"(?m)^## 完整转换文本[ \t]*$")
SECTION_END = re.compile(r"(?m)^## Evidence and source mapping[ \t]*$")
# Reconstructed from the published 194-count description. Its exact historical
# implementation was not retained, so the 11-character DOTALL window is explicit.
YEAR_SIGNAL = re.compile(
    r"(?P<marker>预计|预期|预测|有望|将于|到|至).{0,11}"
    r"(?P<year>201\d|202[0-6])年",
    re.S,
)
STRONG_MARKERS = {"预计", "预期", "预测", "有望", "将于"}


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def bounded_section(text: str) -> tuple[str, int] | None:
    start = SECTION_START.search(text)
    if start is None:
        return None
    end = SECTION_END.search(text, start.end())
    if end is None:
        raise ValueError("missing_evidence_section_after_conversion_text")
    return text[start.end() : end.start()], start.end()


def match_class(match: re.Match[str]) -> str:
    strong = match.group("marker") in STRONG_MARKERS
    cross_line = "\n" in match.group(0)
    return ("explicit" if strong else "range_connector") + (
        "_cross_line" if cross_line else "_same_line"
    )


def build(project_root: Path) -> tuple[dict, str]:
    project_root = project_root.resolve()
    ledger_path = project_root / LEDGER_REL
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    knowledge_root = project_root / "knowledge-retrieval"
    source_rows = [
        row
        for row in ledger["records"]
        if row["status"] == "review" and row["disposition"] in DISPOSITIONS
    ]
    if len(source_rows) != 559 or len({r["knowledge_id"] for r in source_rows}) != 559:
        raise ValueError("health_review_target_set_changed")

    records: list[dict] = []
    sections = 0
    verified = 0
    for row in source_rows:
        relative = Path(row["current_document_path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("unsafe_document_path")
        if "10_知识文档_KB" not in relative.parts or relative.suffix != ".md":
            raise ValueError("not_formal_markdown")
        path = knowledge_root / relative
        if not path.resolve().is_relative_to(knowledge_root.resolve()):
            raise ValueError("document_path_escape")
        raw = path.read_bytes()
        digest = "sha256:" + sha256(raw)
        if digest != row["current_document_sha256"]:
            raise ValueError("current_document_sha_drift:" + row["knowledge_id"])
        verified += 1
        text = raw.decode("utf-8")
        section = bounded_section(text)
        if section is None:
            continue
        sections += 1
        body, body_start = section
        matches = list(YEAR_SIGNAL.finditer(body))
        if not matches:
            continue
        classes = Counter(match_class(match) for match in matches)
        priority = (
            "explicit_same_line",
            "explicit_cross_line",
            "range_connector_same_line",
            "range_connector_cross_line",
        )
        chosen_class = next(name for name in priority if classes[name])
        chosen = next(m for m in matches if match_class(m) == chosen_class)
        char_offset = body_start + chosen.start()
        line = text.count("\n", 0, char_offset) + 1
        source_date_line = re.search(r"(?m)^source_date:[ \t]*(.+)$", text[:body_start])
        if source_date_line is None:
            raise ValueError("missing_formal_source_date:" + row["knowledge_id"])
        source_date = source_date_line.group(1).strip().strip('"')
        records.append(
            {
                "knowledge_id": row["knowledge_id"],
                "current_document_path": row["current_document_path"],
                "current_document_sha256": digest,
                "source_date": None if source_date == "null" else source_date,
                "signal_class": chosen_class,
                "marker": chosen.group("marker"),
                "year": int(chosen.group("year")),
                "line": line,
                "signal_occurrences": len(matches),
                "signal_class_counts": dict(sorted(classes.items())),
                "disposition": "historical_year_context_review_only",
                "current_outcome_verified": False,
            }
        )

    records.sort(key=lambda row: row["knowledge_id"])
    if verified != 559 or sections != 558 or len(records) != 194:
        raise ValueError(
            f"snapshot_drift: verified={verified}, sections={sections}, candidates={len(records)}"
        )
    classes = Counter(row["signal_class"] for row in records)
    markers = Counter(row["marker"] for row in records)
    payload = {
        "schema_version": "paishu/health-forecast-temporal-queue-v1",
        "as_of": "2026-09-26",
        "owner": "PAISHU",
        "mutation_authority": False,
        "source_ledger": str(LEDGER_REL),
        "source_ledger_sha256": "sha256:" + sha256(ledger_raw),
        "selection": "review + three review_health_* dispositions; complete-conversion-text only",
        "signal_rule": r"(?P<marker>预计|预期|预测|有望|将于|到|至).{0,11}(?P<year>201\d|202[0-6])年; re.S",
        "signal_rule_provenance": "reconstructed_to_match_prior_aggregate_not_original_regex_proof",
        "summary": {
            "health_review_documents": verified,
            "complete_conversion_sections": sections,
            "candidate_documents": len(records),
            "class_counts": dict(sorted(classes.items())),
            "representative_marker_counts": dict(sorted(markers.items())),
            "source_date_null": sum(row["source_date"] is None for row in records),
        },
        "records": records,
    }
    lines = [
        "# 194 份健康报告历史年份表述：逐 ID 复核队列",
        "",
        "- 日期：2026-09-26（Asia/Shanghai）；负责人：PAISHU；`mutation_authority=false`。",
        f"- 冻结输入：r08 台账实算 SHA-256 `{sha256(ledger_raw)}`；559/559 当前正式 MD 真 SHA 与 r08 一致。",
        "- 严格扫描 `## 完整转换文本` 到 `## Evidence and source mapping` 之间的正文；558 份有该区，194 份命中。旧 QA 只留下文字描述和 194 的总数，未保留原表达式；此处采用可复现的 11 字符跨行窗口重建**同数候选**，不冒称旧实现逐 ID 完全相同。",
        "- 每份只选一个代表信号位置；完整机器记录见同名 JSON。`预计/预期/预测/有望/将于` 是显式预测线索，`到/至` 可能只是普通年份范围；跨行连接也可能误配。任何命中都不证明原句是预测，更不证明预测已经实现。",
        "- 处置：全部保持 `review/pending_review`。2010—2026 年的历史目标、预测或范围文字只能按原报告时点阅读；不得改写为现时结果、回填 `source_date` 或刷新 `last_verified_at`。",
        "",
        "## 分型与剩余工作",
        "",
        "| 代表信号类别 | 文档数 | 下一核查 |",
        "| --- | ---: | --- |",
    ]
    descriptions = {
        "explicit_same_line": "逐句确认预测主体、报告时点、目标年份及结果来源。",
        "explicit_cross_line": "先排除跨行拼接，再核原句与目标年份。",
        "range_connector_same_line": "先区分日期范围/历史回顾与预测。",
        "range_connector_cross_line": "优先排除跨行误配与普通时间范围。",
    }
    for name in (
        "explicit_same_line",
        "explicit_cross_line",
        "range_connector_same_line",
        "range_connector_cross_line",
    ):
        lines.append(f"| `{name}` | {classes[name]} | {descriptions[name]} |")
    lines += [
        "",
        "## 逐 ID 定位（代表信号，不是事实判断）",
        "",
        "| `knowledge_id` | 当前 MD SHA-256 | 信号类别 | 行 | 标记/年份 | 命中数 |",
        "| --- | --- | --- | ---: | --- | ---: |",
    ]
    for row in records:
        lines.append(
            f"| `{row['knowledge_id']}` | `{row['current_document_sha256'][7:]}` | "
            f"`{row['signal_class']}` | {row['line']} | "
            f"`{row['marker']}`/{row['year']} | {row['signal_occurrences']} |"
        )
    lines += [
        "",
        "## 使用边界与验收",
        "",
        "逐 ID 的行号可直接定位当前 MD；字节指纹锁定当前版。候选可进一步按显式/范围、同行/跨行分配给人工复审。真实来源日期、图表、结果及权利不由该扫描推定；不能凭相似的新报告覆盖旧来源或直接激活。正式知识、SOURCE、四索引、根 marker、台账、数据库、向量与访问级别均不由此生成器修改。",
        "",
        f"<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-queue source_hash=sha256:{sha256(ledger_raw)} freshness_status=current supersedes=none superseded_by=none -->",
        "",
    ]
    return payload, "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path("."))
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="create outputs, never overwrite")
    mode.add_argument("--check", action="store_true", help="compare existing output bytes")
    args = parser.parse_args()
    payload, markdown = build(args.project_root)
    output_dir = args.project_root / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog"
    content = {
        output_dir / f"{OUTPUT_STEM}.json": (
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        ).encode("utf-8"),
        output_dir / f"{OUTPUT_STEM}.md": markdown.encode("utf-8"),
    }
    for path, expected in content.items():
        if args.write:
            with path.open("xb") as handle:
                handle.write(expected)
        elif path.read_bytes() != expected:
            raise ValueError("output_byte_drift:" + str(path))
    print(
        json.dumps(
            {
                "ok": True,
                "mode": "write" if args.write else "check",
                "candidate_documents": len(payload["records"]),
                "class_counts": payload["summary"]["class_counts"],
                "outputs": {str(path): "sha256:" + sha256(raw) for path, raw in content.items()},
                "mutation_authority": False,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
