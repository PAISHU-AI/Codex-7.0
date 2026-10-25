#!/usr/bin/env python3
"""Bind the frozen health KB receipt, QA evidence, and final delivery manifest."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
KB = PROJECT / "knowledge-retrieval/06_RESEARCH/health-industry-reports-2026"
OUT = PROJECT / "输出/内容文档/大健康投资包_权威来源标准化终版_v4"
FILES = {
    "investor_html": OUT / "大健康业态投资人方案_权威来源标准化终版_v4.html",
    "investor_pdf": OUT / "大健康业态投资人方案_权威来源标准化终版_v4.pdf",
    "long_mind_map": OUT / "大健康业态_竖版超长思维导图_权威来源标准化终版_v4.html",
    "panorama_mind_map": OUT / "大健康数据资产_全景思维导图_权威来源标准化终版_v3.html",
    "evidence_ledger": OUT / "evidence-ledger.md",
    "semantic_architecture_audit": OUT / "语义与架构审查.md",
    "content_evidence_audit": OUT / "content-evidence-audit.json",
    "visual_design_contract": OUT / "document-visual-design-contract.json",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    missing = [str(path) for path in FILES.values() if not path.is_file()]
    if missing:
        raise SystemExit(f"missing delivery files: {missing}")
    attribution = json.loads((KB / "source/source-attribution-audit.json").read_text(encoding="utf-8"))
    landing = json.loads((KB / "source/knowledge-landing-validation.json").read_text(encoding="utf-8"))
    conversion = json.loads((KB / "source/conversion-summary.json").read_text(encoding="utf-8"))
    browser = json.loads((OUT / "qa/browser-qa.json").read_text(encoding="utf-8"))
    evidence = json.loads((OUT / "content-evidence-audit.json").read_text(encoding="utf-8"))
    contract = json.loads((OUT / "document-visual-design-contract.json").read_text(encoding="utf-8"))
    if not browser.get("pass") or evidence.get("release_decision") != "pass":
        raise SystemExit("release gate failed: browser QA or content evidence audit is not pass")
    if not attribution.get("formal_local_landing") or attribution.get("record_count") != 559:
        raise SystemExit("release gate failed: frozen 559-document local landing receipt missing")
    if landing.get("status") != "pass":
        raise SystemExit("release gate failed: knowledge landing validation is not pass")

    status_counts = conversion.get("status_counts", {})
    receipt = f"""# 大健康产业行业报告知识库｜落盘与来源登记说明

> 冻结日期：2026-08-09｜状态：正式本地落盘 / `review`｜用途：本地研究与知识检索。

## 落盘结果

- 原始资料台账：{conversion.get('source_files')} 条；唯一可读 Markdown：{attribution['record_count']} 份。
- 四类分布：保健 {attribution['bucket_counts'].get('保健', 0)}、功能性食品饮料 {attribution['bucket_counts'].get('功能性食品饮料', 0)}、康养 {attribution['bucket_counts'].get('康养', 0)}、养老 {attribution['bucket_counts'].get('养老', 0)}。
- 转换状态：`{json.dumps(status_counts, ensure_ascii=False, sort_keys=True)}`。失败条目保留在转换台账，不伪造正文。
- 4 个失败原件均已绑定同题可读版本，知识主题覆盖完整；该映射不宣称字节、版次或法律上的等同，详见 `source/failed-source-coverage-map.md`。
- 文档形态：PDF {landing['pdf_reports']} 份、其他格式 {landing['non_pdf_reports']} 份；PDF 共 {landing['pdf_pages']:,} 页，其中 {landing['ocr_pages']:,} 页完成图片 OCR，识别文字 {landing['ocr_characters']:,} 字符。
- 559/559 文档均有唯一来源路径、来源 SHA-256、稳定 ID、访问级别、状态、复核日期与来源引用。

## 来源登记

- 每份 Markdown 已写入发布机构候选、共同发布方、机构类型、原始发布平台候选、来源 URL、二次分发平台、发布年份/日期、证据位置与置信度。
- 用户确认本批资料来自其认可的权威来源集合，并授权正式写入本地知识库。
- 发布机构待逐页复核：{attribution['unknown_institution_count']} 份；发布平台待逐页复核：{attribution['unknown_platform_count']} 份；发布年份待逐页复核：{attribution['unknown_publication_year_count']} 份（多个年份候选 {attribution['ambiguous_publication_year_candidates_count']} 份、无年份证据 {attribution['no_publication_year_evidence_count']} 份）。缺失项明确写作“待核验”，不以推测填充。
- 逐文档登记：`source/source-attribution-register.csv`；机构与平台汇总：`source/source-institution-platform-index.md`；结构化审计：`source/source-attribution-audit.json`。

## 权利与敏感性边界

- `local_knowledge_use`：用户已授权。
- 商业转载、外部分发与数据资产交易权：未据本次授权自动推定。
- `restricted`：{attribution['restricted_count']} 份；其中会议签到类材料禁止进入默认向量检索，并应在人工脱敏/分级后另行决定。
- 当前知识状态为 `review`；这是正式本地落盘状态，不等于逐页人工复核完成或会计资产确认。

## 检索投影说明

本次完成文件级知识库落盘，没有调用会把 559 份报告合并为一个逻辑文档的通用向量构建器。只有保留文档级稳定 ID、来源回指、访问级别与受限文档排除能力的投影链路，才可后续启用默认检索。
"""
    (OUT / "知识库落盘与来源登记说明.md").write_text(receipt, encoding="utf-8")

    readme = """# 大健康投资人标准化终版交付包

## 建议阅读顺序

1. 先打开 16:9 HTML 方案进行现场讲解；直接发送时使用同名 PDF。
2. 再打开竖版超长思维导图，从根命题沿 7 条主枝纵向展开。
3. 最后打开全景思维导图，以“受约束数据资产候选”为圆心查看上下游、治理、AI、结果与价值关系。

## 三项交付

- `大健康业态投资人方案_权威来源标准化终版_v4.html` / `.pdf`
- `大健康业态_竖版超长思维导图_权威来源标准化终版_v4.html`
- `大健康数据资产_全景思维导图_权威来源标准化终版_v3.html`

证据账本、语义与架构审查、知识库落盘说明及机器可读 QA/Manifest 同目录提供。
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")

    roles = {
        "investor_html": "16:9 interactive design source",
        "investor_pdf": "12-page direct-send investor PDF",
        "long_mind_map": "1440x14400 rooted long-form mind map",
        "panorama_mind_map": "5760x1920 radial panorama mind map",
        "evidence_ledger": "official/public evidence ledger",
        "semantic_architecture_audit": "semantic and architecture correction record",
        "content_evidence_audit": "machine-readable claim evidence audit",
        "visual_design_contract": "machine-readable visual and carrier contract",
    }
    artifacts = []
    for key, path in FILES.items():
        artifacts.append({
            "id": key,
            "path": str(path),
            "filename": path.name,
            "role": roles[key],
            "size_bytes": path.stat().st_size,
            "sha256": sha256(path),
        })
    manifest = {
        "schema_version": "paishu-health-investor-release/v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "release_status": "pass",
        "delivery_shape": "three deliverables / four sendable files",
        "artifacts": artifacts,
        "knowledge_receipt": {
            "root": str(KB),
            "formal_local_landing": True,
            "report_records": 559,
            "bucket_counts": attribution["bucket_counts"],
            "restricted_count": attribution["restricted_count"],
            "pdf_reports": landing["pdf_reports"],
            "non_pdf_reports": landing["non_pdf_reports"],
            "pdf_pages": landing["pdf_pages"],
            "ocr_pages": landing["ocr_pages"],
            "ocr_characters": landing["ocr_characters"],
            "failed_sources_with_readable_counterparts": landing["failed_sources_with_readable_counterparts"],
            "failed_source_topic_coverage_complete": landing["failed_source_topic_coverage_complete"],
            "attribution_register_sha256": attribution["register_sha256"],
            "conversion_manifest_sha256": attribution["freeze"]["manifest_sha256"],
            "conversion_summary_sha256": attribution["freeze"]["conversion_summary_sha256"],
        },
        "qa": {
            "browser_pass": browser["pass"],
            "deck_slide_count": browser["deck"]["slide_count"],
            "deck_1920x1080": browser["deck"]["all_1920x1080"],
            "deck_overflow_free": browser["deck"]["overflow_free"],
            "long_map": browser["long_map"],
            "panorama": browser["panorama"],
            "evidence_release_decision": evidence["release_decision"],
            "design_contract_release_validation": {
                "html_all_pages_checked": contract["carrier_qa"]["html"]["all_pages_checked"],
                "html_overflow_free": contract["carrier_qa"]["html"]["overflow_free"],
                "pdf_all_pages_checked": contract["carrier_qa"]["pdf"]["all_pages_checked"],
                "pdf_page_count": contract["carrier_qa"]["pdf"]["page_count"],
                "pdf_aspect_ratio": contract["carrier_qa"]["pdf"]["aspect_ratio"],
                "hard_failure_count": len(contract.get("hard_failures", [])),
            },
        },
    }
    (OUT / "release-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "ok": True,
        "release_manifest": str(OUT / "release-manifest.json"),
        "knowledge_receipt": str(OUT / "知识库落盘与来源登记说明.md"),
        "artifact_count": len(artifacts),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
