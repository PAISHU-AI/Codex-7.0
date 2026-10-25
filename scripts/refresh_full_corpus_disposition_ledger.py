#!/usr/bin/env python3
"""Refresh a frozen disposition ledger after an approved review-only version switch.

This deliberately refuses reclassification, access/status changes, source drift,
or any change to a non-target current knowledge record. The old ledger remains
an immutable historical snapshot; output paths must be new.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_global_catalog as catalog_builder
from scripts import validate_markdown_first_knowledge_assets as validator


CATALOG_FILES = (
    "README.md", "ASSET_INDEX.md", "KNOWLEDGE_INDEX.md", "SOURCE_INDEX.md",
    "VERSION_INDEX.md", "TAG_INDEX.md", "REVIEW_QUEUE.md", "catalog.json",
)
ALLOWED_CHANGED_INPUTS = {"KNOWLEDGE_INDEX.md", "VERSION_INDEX.md", "catalog.json"}
ALLOWED_RECORD_FIELDS = {
    "current_document_path", "current_document_sha256", "source_ref", "source_ids",
}
DISPOSITIONS = {
    "active_internal_published", "active_confidential_local", "deprecated",
    "review_health_pdf_missing", "review_health_nonpdf_missing",
    "review_health_pdf_mismatch", "review_other",
}
LEDGER_NAME = re.compile(r"^FULL_CORPUS_DISPOSITION_LEDGER__(?:(r[0-9]{2,})__)?([0-9]{8})\.(json|md)$")
BATCH28_TWO_TARGETS = frozenset({
    "KB-51-AI-MONETIZATION-MINIMUM-LOOP-QUALITY-REPORT-A01796FE0909",
    "KB-51-AI-MONETIZATION-MINIMUM-LOOP-RAG-CARDS-1645C2198F61",
})
BATCH28_OLD_DIGEST = "sha256:592fe97ce45166c592d0e0098a9ce980356a09505f1f6bdf6bc127f0539d2126"
BATCH28_CURRENT_LINEAGE = {
    "KB-51-AI-MONETIZATION-MINIMUM-LOOP-QUALITY-REPORT-A01796FE0909": (
        "50-方法论与交付层/51-方法论与已验证规律/ai-monetization-minimum-loop/"
        "10_知识文档_KB/quality-report-a01796fe0909__20260925.md",
        "sha256:d83c62db03aa18fac0a8b63a03d44afa31485abfe8c459c53cb70b7bb2d2f131",
        "00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml",
    ),
    "KB-51-AI-MONETIZATION-MINIMUM-LOOP-RAG-CARDS-1645C2198F61": (
        "50-方法论与交付层/51-方法论与已验证规律/ai-monetization-minimum-loop/"
        "10_知识文档_KB/rag-cards-1645c2198f61__20260925.md",
        "sha256:27a142a1b8ec56b0089c9696d3c6d2c38701650ac58f52e3ff5426fe1003d320",
        "00_知识源文件_SOURCE/SRC-20260917-001/original-qixin-dongnian.zip",
    ),
}
BATCH31_WAIC_TWO_TARGETS = frozenset({
    "KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-00-INDEX-90DD1B44B31E",
    "KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-02-INDUSTRY-CARDS-3268091D5A83",
})
BATCH31_WAIC_OLD_DIGEST = "sha256:c7f0ff717a53c36f00979e8a09eab19a0828c77c1f5ddbc622c86194308e3a98"
BATCH31_WAIC_PDF_REF = (
    "00_知识源文件_SOURCE/SRC-20260917-001/"
    "2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf"
)
BATCH31_WAIC_PDF_SHA = "sha256:7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025"
BATCH31_WAIC_ASSET = "70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends"
BATCH31_WAIC_LINEAGE = {
    "KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-00-INDEX-90DD1B44B31E": (
        "00-index-90dd1b44b31e__20260917.md",
        "sha256:03d45660dd5d539db1139f1215bca11d7dc5344f465bf162ac4ceef53bc6cbba",
        "00-index-90dd1b44b31e__20260925.md",
        "sha256:e23640bc3129af4a10296d1baab9c8b23bea534340f6acf8f9ce6fbc977c35d9",
    ),
    "KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-02-INDUSTRY-CARDS-3268091D5A83": (
        "02-industry-cards-3268091d5a83__20260917.md",
        "sha256:21e8bdb88fb97a792501084c929e3b475d59b7033b309c484841e208753fe97c",
        "02-industry-cards-3268091d5a83__20260925.md",
        "sha256:9d32c30dcdb01dfe8b82a3889204aa3df3a62c95aeff60917268eb3e1bd2e279",
    ),
}
OTHER2_TARGETS = frozenset({
    "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73",
    "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A",
})
OTHER2_OLD_DIGEST = "sha256:5dc76fbcc4f6678836aff1014c2727aab98b8a70dcc99fcad84cec3b00da704a"
OTHER2_ASSET = "60-AI能力层/61-提示词资产/aigc-video-prompt-templates"
OTHER2_MANIFEST = "10_GOVERNANCE/global-markdown-first-catalog/REVIEW658_OTHER2_REVISION_PRESTATE__20260929.json"
OTHER2_MANIFEST_SHA = "sha256:5d9005427e1b03b364c0b353a4e97891c81324da65bcccb0236986b7b5c9367e"
OTHER2_LINEAGE = {
    "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73": (
        "ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260928.md",
        "sha256:31fde40f8b19bf14abbe023d63f760289baacd4b782b66e0303919e3494e76e2",
        "ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260929.md",
        "sha256:50873a1acff7f9a921318237ddc068b32d6ae3dcd1145ab912c393434459a87d",
        "00_知识源文件_SOURCE/SRC-20260917-001/ai-short-drama-comic-premium-video-prompt-template.docx",
    ),
    "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A": (
        "ecommerce-ai-video-prompt-template-d28f81edec4a__20260925.md",
        "sha256:e7223f29df3a1d522789af292139198615f34c298be7c6a843c83e3adc7fd73c",
        "ecommerce-ai-video-prompt-template-d28f81edec4a__20260929.md",
        "sha256:f3cb83693b67b87564c817571fc253d9c4baa950e621702314c8df7e45e8f028",
        "00_知识源文件_SOURCE/SRC-20260917-001/ecommerce-ai-video-prompt-template.docx",
    ),
}
BATCH34_TARGET = "KB-51-AI-ENTERPRISE-DECISION-COGNITION-DOC-AA38AB8352F4"
BATCH34_OLD_DIGEST = "sha256:40870b78195f535446010f7961206198490ad273f7794e8daed03438306ad30a"
BATCH34_ASSET = "50-方法论与交付层/51-方法论与已验证规律/ai-enterprise-decision-cognition"
BATCH34_SOURCE_REF = "00_知识源文件_SOURCE/SRC-20260917-001/AI时代的企业决策与认知升级.MD"
BATCH34_SOURCE_SHA = "sha256:0b6d03b6b33acb8157e00bcc38cd56fca9d77d0ce34ec7d9762e37174d2ae29d"
BATCH34_SOURCE_INDEX_SHA = "sha256:f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e"
BATCH34_OLD_NAME = "AI时代的企业决策与认知升级-aa38ab8352f4__20260917.md"
BATCH34_NEW_NAME = "AI时代的企业决策与认知升级-aa38ab8352f4__20260925.md"
BATCH34_OLD_SHA = "sha256:f2d9eda41250782fb5f1d405ab53083cca2569c18418be81404f61d132e35c43"
BATCH34_NEW_SHA = "sha256:d011014bc6057c8042a20087cb9902aaa59dbea4247f7a7e298c86175c154f9e"
READING_PROTOCOL_TARGET = "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17"
READING_PROTOCOL_OLD_DIGEST = "sha256:d63df0fe086e5588e12ee0d0b7ca0789f3794c82346c995f27a02de8eefc04f9"
READING_PROTOCOL_ASSET = "90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture"
READING_PROTOCOL_OLD = READING_PROTOCOL_ASSET + "/10_知识文档_KB/02-ai-reading-protocol-38eac8dabd17__20260917.md"
READING_PROTOCOL_NEW = READING_PROTOCOL_ASSET + "/10_知识文档_KB/02-ai-reading-protocol-38eac8dabd17__20260928.md"
READING_PROTOCOL_OLD_SHA = "sha256:5c3ca015a00a3ea6a84ca9761c0291329e79f6c7083538b3f5f6e20de8b0c2ab"
READING_PROTOCOL_NEW_SHA = "sha256:a1538eb94224ca454324e15a2aa1f577ec5dc11fad2c61c3b30767a45cda492b"
READING_PROTOCOL_ADDITIONS = ("SRC-20260924-001-01", "SRC-20260924-001-02")
READING_PROTOCOL_REF = "00_知识源文件_SOURCE/SRC-20260924-001/markdown-first-knowledge-ingestion-standard.md"
BATCH37_THREE_TARGETS = frozenset({
    "KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D",
    "KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E",
    "KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B",
})
BATCH37_OLD_DIGEST = "sha256:8b3163bbbd29d44aac693f34fd4156e421a2bec959ae3ecc74f21c059284a450"
BATCH37_ASSET = "60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus"
BATCH37_LINEAGE = {
    "KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D": (
        "分发：内容分发-9f64cd1f077d__20260917.md",
        "sha256:c47f30178dac96ec7b13b8987dc36df1f71fbd5adeac2a08d9f7543895eabd6c",
        "分发：内容分发-9f64cd1f077d__20260925.md",
        "sha256:51b4c6ea8cb59854f3e1dad92bfcb96097dbfba5671ff10cc102c93b43b8b791",
        ("SRC-20260917-001-0040",),
    ),
    "KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E": (
        "创作：创意营销文本与生成创意营销素材-c9cf0bec811e__20260917.md",
        "sha256:8eb8c05539e445f3bf84d7ffdd136efa93710baad0310b7bbc00d6bc04888a3d",
        "创作：创意营销文本与生成创意营销素材-c9cf0bec811e__20260925.md",
        "sha256:8bd9d5c8f1e57a269f67700cf6bf6bd63d47c5cab900035e51f65721e2b54c5a",
        ("SRC-20260917-001-0042", "SRC-20260917-001-0044"),
    ),
    "KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B": (
        "创作：写科普内容-613d9e05083b__20260917.md",
        "sha256:fc6f3953addd546d2997838dcc4a7e8ed4668b1addb38139502aa12b9a732409",
        "创作：写科普内容-613d9e05083b__20260925.md",
        "sha256:1239fe860b3684f83242ac7aacec7582eb0cd44511cbd35eb96c64c9517ac5d5",
        ("SRC-20260917-001-0041",),
    ),
}
BATCH37_ARCHIVE_SHA = {
    "SRC-20260917-001-0040": "sha256:1c79aec3e826cd6da9c68021e088fa373dbf5b62bc41775338834ba659da9e19",
    "SRC-20260917-001-0041": "sha256:6149fd289c2ed4adc1b3af9478b95e1d9e44bb1471f786f757476adc6ea3612e",
    "SRC-20260917-001-0042": "sha256:71005d8f92ff7398668dac348520be64331d2d42d8e41c55768eede2005e19e5",
    "SRC-20260917-001-0044": "sha256:cf7ae7bba6bbc6b4ee592d0b9cf3d5c5ea5c66413192f54581f5108ffc46c49b",
}
BATCH38_FIVE_TARGETS = frozenset({
    "KB-65-AIGC-XIAOHONGSHU-PREDICTION-AIGC-E83D3A3ABE7A",
    "KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5",
    "KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872",
    "KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F",
    "KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45",
})
BATCH38_OLD_DIGEST = "sha256:e330ad8a83e9dc233b1c0c55d32c03f75284da97f0ab527b99225a95dad61143"
BATCH38_LINEAGE = {
    "KB-65-AIGC-XIAOHONGSHU-PREDICTION-AIGC-E83D3A3ABE7A": (
        "AIGC运营：小红书内容表现研究框架-e83d3a3abe7a", "ad7e682f570cf7dfeb7e78ec0b3dd9ea307be511177b3e6fa814d61510974c1b",
        "6c01472c04f58353e1f8ce3a6045337134c94c4d5b9a99155e468c67fd27aee3", "SRC-20260917-001-0038", None),
    "KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5": (
        "创作：剧本或脚本写作-a799ef7d0ca5", "999ada73231e3debdd57cee695377aabe59321d2d789129c81735ee58309676e",
        "0c47279c29a0ffbcbe43cc0212adacddb377bc9e5af785a720ca50026b1d21f8", "SRC-20260917-001-0043", None),
    "KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872": (
        "研究：信息搜集-8bf98d51c872", "cd1236869d3a7990a9de3ecd05f08994b71e3c0ab477c4c287c7dc87134fc46a",
        "91bffae568d7fec4ff8735a23970c53e01a19123e9483863376aeaaabf5ef3b2", "SRC-20260917-001-0045",
        "00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-self-media/source/research-info-collection/研究：信息搜集.md"),
    "KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F": (
        "研究：拆解爆款内容-0f3358502b2f", "d49d66f2d88a293e5421ef3680d5c481e21c64750f9b0e575666e46c6a85a71d",
        "e57dc494e5165d3f20c0e43ed61341ea246096fe031a1f147a97e4a2a62575db", "SRC-20260917-001-0046",
        "00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-self-media/source/research-viral-content/研究：拆解爆款内容.md"),
    "KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45": (
        "SOP：公众号文章生产流程-a8f7d4690b45", "e99f6d9622ee18692a356ff772a1e238d83624a5aa1645e006b00c064e152518",
        "b74597a56889fb5ea0eadac9b3a367d52e052835806a2a0a1f91d772efef4c6a", "SRC-20260917-001-0039", None),
}
BATCH38_ARCHIVE_SHA = {
    "SRC-20260917-001-0038": "sha256:1b093ed84aca0afaa0f6492bfeb1b4ba818fc79665df738402bcc2a6667f9718",
    "SRC-20260917-001-0039": "sha256:71fef3c868fadc9cd666f3722f18917f55574253c9973709e59c35c464210a64",
    "SRC-20260917-001-0043": "sha256:fb6369e7f43936875c698b77e28b51c0e6bd4aa1989a1aa86777adf63844f22c",
    "SRC-20260917-001-0045": "sha256:4ea2ec21a19d20924893aba5846d213278e8ee0c3e555b31062edfd1ff719631",
    "SRC-20260917-001-0046": "sha256:a404ed2f9f09a7d2e296800ae3a492717ddff61fe9ee222f00992be6a2c825af",
}


class RefreshError(ValueError):
    """A frozen evidence or scope gate failed."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RefreshError(message)


def require_allowed_ids(allowed_ids: set[str]) -> None:
    require(len(allowed_ids) in {1, 2, 3, 5}, "target_count_required")
    if len(allowed_ids) == 2:
        require(allowed_ids in (BATCH28_TWO_TARGETS, BATCH31_WAIC_TWO_TARGETS,
                                OTHER2_TARGETS),
                "two_target_scope")
    if len(allowed_ids) == 3:
        require(allowed_ids == BATCH37_THREE_TARGETS, "three_target_scope")
    if len(allowed_ids) == 5:
        require(allowed_ids == BATCH38_FIVE_TARGETS, "five_target_scope")


def is_batch34_frozen_transition(old_revision: int, new_revision: int,
                                 allowed_ids: set[str]) -> bool:
    """The exact source-date lineage gate belongs only to its r05 -> r06 migration."""
    return allowed_ids == {BATCH34_TARGET} and (old_revision, new_revision) == (5, 6)


def checked_allowed_ids(raw_ids: list[str]) -> set[str]:
    require(all(isinstance(kid, str) and kid for kid in raw_ids), "invalid_allowed_id")
    require(len(raw_ids) == len(set(raw_ids)), "duplicate_allowed_id")
    allowed_ids = set(raw_ids)
    require_allowed_ids(allowed_ids)
    return allowed_ids


def sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def pretty(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def checked_path(root: Path, relative: str) -> Path:
    path = root / relative
    require(path.resolve().is_relative_to(root.resolve()), "path_outside_project:" + relative)
    require(path.is_file() and not path.is_symlink(), "input_missing_or_symlink:" + relative)
    return path


def verify_old_digest(ledger: dict) -> None:
    require(ledger.get("schema_version") == "paishu/full-corpus-disposition-ledger-v1", "old_schema")
    declared = ledger.get("ledger_digest")
    body = {key: value for key, value in ledger.items() if key != "ledger_digest"}
    require(declared == sha256(canonical(body)), "old_digest_tamper")


def ledger_version(path: Path, extension: str) -> tuple[int, str]:
    match = LEDGER_NAME.fullmatch(path.name)
    require(match is not None and match.group(3) == extension, "ledger_filename:" + path.name)
    token, business_date = match.group(1), match.group(2)
    if token is None:
        return 1, business_date
    revision = int(token[1:])
    require(revision >= 2 and token == f"r{revision:02d}", "ledger_revision_format:" + path.name)
    return revision, business_date


def verify_version_transition(old_json: Path, old_md: Path, output_json: Path,
                              output_md: Path, generated_at: datetime) -> tuple[int, int, str]:
    old_revision, old_date = ledger_version(old_json, "json")
    require(ledger_version(old_md, "md") == (old_revision, old_date), "old_ledger_pair_mismatch")
    new_revision, new_date = ledger_version(output_json, "json")
    require(ledger_version(output_md, "md") == (new_revision, new_date), "new_ledger_pair_mismatch")
    require(new_revision == old_revision + 1, "ledger_revision_skip")
    require(new_date == old_date == generated_at.astimezone(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d"),
            "ledger_business_date_mismatch")
    return old_revision, new_revision, new_date


def verify_source_inputs(ledger: dict, project_root: Path,
                         allowed_ids: set[str] | None = None) -> dict[str, str]:
    declared = ledger.get("source_inputs_sha256")
    require(isinstance(declared, dict) and len(declared) == 7, "old_input_set")
    actual: dict[str, str] = {}
    changed: list[str] = []
    for relative, expected in declared.items():
        require(isinstance(relative, str) and isinstance(expected, str), "old_input_type")
        actual[relative] = sha256(checked_path(project_root, relative).read_bytes())
        if actual[relative] != expected:
            changed.append(Path(relative).name)
    expected = ALLOWED_CHANGED_INPUTS
    if allowed_ids == {BATCH34_TARGET} and ledger.get("ledger_digest") == BATCH34_OLD_DIGEST:
        expected = ALLOWED_CHANGED_INPUTS | {"SOURCE_INDEX.md"}
        source_path = "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md"
        require(actual.get(source_path) == BATCH34_SOURCE_INDEX_SHA, "batch34_source_index_drift")
    require(set(changed) == expected, "input_drift:" + ",".join(changed))
    return actual


def verify_current_catalog(knowledge_root: Path, business_date: str) -> dict:
    catalog_dir = knowledge_root / "10_GOVERNANCE/global-markdown-first-catalog"
    records = catalog_builder.build_records(knowledge_root, business_date)
    with tempfile.TemporaryDirectory(prefix="paishu-ledger-check-") as temporary:
        staged = Path(temporary)
        catalog_builder.write_catalog(staged, records)
        for name in CATALOG_FILES:
            require((staged / name).read_bytes() == (catalog_dir / name).read_bytes(),
                    "current_catalog_mismatch:" + name)
    return json.loads((catalog_dir / "catalog.json").read_text(encoding="utf-8"))


def verify_batch28_exact_lineage(old: dict, catalog: dict, knowledge_root: Path) -> None:
    require(old["ledger_digest"] == BATCH28_OLD_DIGEST, "two_target_old_digest_drift")
    current = unique_by_id(catalog["documents"], "current")
    for kid, (relative, expected_sha, source_ref) in BATCH28_CURRENT_LINEAGE.items():
        row = current.get(kid)
        require(row is not None and row["document_path"] == relative
                and row["source_ref"] == source_ref, "two_target_lineage_drift:" + kid)
        path = checked_path(knowledge_root, relative)
        require(sha256(path.read_bytes()) == expected_sha, "two_target_content_drift:" + kid)


def verify_batch31_waic_exact_lineage(old: dict, catalog: dict, knowledge_root: Path) -> None:
    require(old["ledger_digest"] == BATCH31_WAIC_OLD_DIGEST, "waic_old_digest_drift")
    before = unique_by_id(old["records"], "old")
    current = unique_by_id(catalog["documents"], "current")
    pdf = checked_path(knowledge_root, BATCH31_WAIC_ASSET + "/" + BATCH31_WAIC_PDF_REF)
    require(sha256(pdf.read_bytes()) == BATCH31_WAIC_PDF_SHA, "waic_pdf_content_drift")
    for kid, (old_name, old_sha, new_name, new_sha) in BATCH31_WAIC_LINEAGE.items():
        old_relative = BATCH31_WAIC_ASSET + "/10_知识文档_KB/" + old_name
        new_relative = BATCH31_WAIC_ASSET + "/10_知识文档_KB/" + new_name
        prior, row = before.get(kid), current.get(kid)
        require(prior is not None and prior["current_document_path"] == old_relative
                and prior["current_document_sha256"] == old_sha
                and prior["source_ref"] == BATCH31_WAIC_PDF_REF,
                "waic_old_lineage_drift:" + kid)
        require(row is not None and row["document_path"] == new_relative
                and row["source_ref"] == BATCH31_WAIC_PDF_REF,
                "waic_current_lineage_drift:" + kid)
        require(sha256(checked_path(knowledge_root, old_relative).read_bytes()) == old_sha,
                "waic_old_content_drift:" + kid)
        require(sha256(checked_path(knowledge_root, new_relative).read_bytes()) == new_sha,
                "waic_current_content_drift:" + kid)


def verify_other2_exact_lineage(old: dict, catalog: dict, knowledge_root: Path) -> None:
    require(old["ledger_digest"] == OTHER2_OLD_DIGEST, "other2_old_digest_drift")
    manifest_path = checked_path(knowledge_root, OTHER2_MANIFEST)
    require(sha256(manifest_path.read_bytes()) == OTHER2_MANIFEST_SHA,
            "other2_manifest_drift")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(manifest.get("schema_version") == "paishu/markdown-review-revision-batch-v1"
            and manifest.get("business_date") == "2026-09-29"
            and len(manifest.get("items", [])) == 2,
            "other2_manifest_scope")
    items = {row["knowledge_id"]: row for row in manifest["items"]}
    require(set(items) == OTHER2_TARGETS, "other2_manifest_ids")
    before = unique_by_id(old["records"], "old")
    current = unique_by_id(catalog["documents"], "current")
    for kid, (old_name, old_sha, new_name, new_sha, source_ref) in OTHER2_LINEAGE.items():
        old_relative = OTHER2_ASSET + "/10_知识文档_KB/" + old_name
        new_relative = OTHER2_ASSET + "/10_知识文档_KB/" + new_name
        item = items[kid]
        require(item == {"knowledge_id": kid, "asset_path": OTHER2_ASSET,
                         "old_file": "10_知识文档_KB/" + old_name,
                         "new_file": "10_知识文档_KB/" + new_name},
                "other2_manifest_item_drift:" + kid)
        prior, row = before.get(kid), current.get(kid)
        require(prior is not None and prior["current_document_path"] == old_relative
                and prior["current_document_sha256"] == old_sha
                and prior["source_ref"] == source_ref,
                "other2_old_lineage_drift:" + kid)
        require(row is not None and row["document_path"] == new_relative
                and row["source_ref"] == source_ref,
                "other2_current_lineage_drift:" + kid)
        for relative, expected in ((old_relative, old_sha), (new_relative, new_sha)):
            require(manifest["sha256"].get(relative) == expected
                    and sha256(checked_path(knowledge_root, relative).read_bytes()) == expected,
                    "other2_document_content_drift:" + kid)


def verify_batch34_exact_lineage(old: dict, catalog: dict, knowledge_root: Path) -> None:
    require(old["ledger_digest"] == BATCH34_OLD_DIGEST, "batch34_old_digest_drift")
    before = unique_by_id(old["records"], "old").get(BATCH34_TARGET)
    current = unique_by_id(catalog["documents"], "current").get(BATCH34_TARGET)
    old_relative = BATCH34_ASSET + "/10_知识文档_KB/" + BATCH34_OLD_NAME
    new_relative = BATCH34_ASSET + "/10_知识文档_KB/" + BATCH34_NEW_NAME
    require(before is not None and before["current_document_path"] == old_relative
            and before["current_document_sha256"] == BATCH34_OLD_SHA
            and before["source_ref"] == BATCH34_SOURCE_REF,
            "batch34_old_lineage_drift")
    require(current is not None and current["document_path"] == new_relative
            and current["source_ref"] == BATCH34_SOURCE_REF
            and current["source_date"] == "2025-10-30"
            and current["status"] == "review"
            and current["freshness_status"] == "pending_review"
            and current["access_tier"] == "internal"
            and current["last_verified_at"] == "null",
            "batch34_current_lineage_drift")
    require(sha256(checked_path(knowledge_root, old_relative).read_bytes()) == BATCH34_OLD_SHA,
            "batch34_old_content_drift")
    require(sha256(checked_path(knowledge_root, new_relative).read_bytes()) == BATCH34_NEW_SHA,
            "batch34_current_content_drift")


def verify_reading_protocol_exact_lineage(old: dict, catalog: dict, knowledge_root: Path) -> None:
    require(old["ledger_digest"] == READING_PROTOCOL_OLD_DIGEST,
            "reading_protocol_old_digest_drift")
    before = unique_by_id(old["records"], "old").get(READING_PROTOCOL_TARGET)
    current = unique_by_id(catalog["documents"], "current").get(READING_PROTOCOL_TARGET)
    require(before is not None and before["current_document_path"] == READING_PROTOCOL_OLD
            and before["current_document_sha256"] == READING_PROTOCOL_OLD_SHA
            and before["source_ids"] == ["SRC-20260917-001-01"],
            "reading_protocol_old_lineage_drift")
    require(current is not None and current["document_path"] == READING_PROTOCOL_NEW
            and current["source_ids"] == before["source_ids"] + list(READING_PROTOCOL_ADDITIONS)
            and current["source_ref"] == READING_PROTOCOL_REF
            and current["owner"] == "PAISHU" and current["status"] == "review"
            and current["access_tier"] == "internal"
            and current["freshness_status"] == "pending_review"
            and current["last_verified_at"] == "null",
            "reading_protocol_current_lineage_drift")
    require(sha256(checked_path(knowledge_root, READING_PROTOCOL_OLD).read_bytes()) ==
            READING_PROTOCOL_OLD_SHA, "reading_protocol_old_content_drift")
    require(sha256(checked_path(knowledge_root, READING_PROTOCOL_NEW).read_bytes()) ==
            READING_PROTOCOL_NEW_SHA, "reading_protocol_current_content_drift")
    source_path = checked_path(knowledge_root, BATCH34_ASSET + "/" + BATCH34_SOURCE_REF)
    require(sha256(source_path.read_bytes()) == BATCH34_SOURCE_SHA,
            "batch34_source_content_drift")
    source_key = BATCH34_ASSET + "#SRC-20260917-001-01"
    source = next((row for row in catalog["sources"]
                   if row["global_source_key"] == source_key), None)
    require(source is not None and source["relative_path"] == BATCH34_SOURCE_REF
            and source["sha256"] == BATCH34_SOURCE_SHA
            and source["source_date"] == "2025-10-30"
            and source["access_tier"] == "internal", "batch34_source_row_drift")


def verify_batch37_exact_lineage(old: dict, catalog: dict, knowledge_root: Path) -> None:
    require(old["ledger_digest"] == BATCH37_OLD_DIGEST, "batch37_old_digest_drift")
    before = unique_by_id(old["records"], "old")
    current = unique_by_id(catalog["documents"], "current")
    asset = knowledge_root / BATCH37_ASSET
    index_path = checked_path(asset, "20_治理索引_GOVERNANCE/SOURCE_INDEX.md")
    index_rows = validator.parse_markdown_table(index_path, validator.INDEX_COLUMNS["SOURCE_INDEX.md"])
    source_rows = {validator.clean_cell(row["source_id"]): row for row in index_rows}
    catalog_sources = {(row["asset_path"], row["source_id"]): row
                       for row in catalog["sources"]}
    for kid, (old_name, old_sha, new_name, new_sha, additions) in BATCH37_LINEAGE.items():
        old_relative = BATCH37_ASSET + "/10_知识文档_KB/" + old_name
        new_relative = BATCH37_ASSET + "/10_知识文档_KB/" + new_name
        prior, row = before.get(kid), current.get(kid)
        require(prior is not None and prior["current_document_path"] == old_relative
                and prior["current_document_sha256"] == old_sha
                and prior["disposition"] == "review_other"
                and prior["published_external_id"] is None,
                "batch37_old_lineage_drift:" + kid)
        require(row is not None and row["document_path"] == new_relative
                and row["source_ref"] == prior["source_ref"]
                and row["source_ids"] == prior["source_ids"] + list(additions)
                and row["status"] == "review"
                and row["freshness_status"] == "pending_review"
                and row["access_tier"] == "internal"
                and row["source_date"] == "null"
                and row["last_verified_at"] == "null",
                "batch37_current_lineage_drift:" + kid)
        require(sha256(checked_path(knowledge_root, old_relative).read_bytes()) == old_sha,
                "batch37_old_content_drift:" + kid)
        require(sha256(checked_path(knowledge_root, new_relative).read_bytes()) == new_sha,
                "batch37_current_content_drift:" + kid)
        for source_id in additions:
            source = source_rows.get(source_id)
            registered = catalog_sources.get((BATCH37_ASSET, source_id))
            require(source is not None and registered is not None
                    and validator.clean_cell(source["linked_knowledge_ids"]) == kid
                    and registered["sha256"] == BATCH37_ARCHIVE_SHA[source_id]
                    and registered["relative_path"].lower().endswith(".zip")
                    and registered["access_tier"] == "internal"
                    and registered["source_date"] == "null",
                    "batch37_archive_index_drift:" + source_id)
            path = checked_path(asset, registered["relative_path"])
            require(sha256(path.read_bytes()) == BATCH37_ARCHIVE_SHA[source_id],
                    "batch37_archive_content_drift:" + source_id)


def verify_batch38_exact_lineage(old: dict, catalog: dict, knowledge_root: Path) -> None:
    require(old["ledger_digest"] == BATCH38_OLD_DIGEST, "batch38_old_digest_drift")
    before = unique_by_id(old["records"], "old")
    current = unique_by_id(catalog["documents"], "current")
    asset = knowledge_root / BATCH37_ASSET
    index_path = checked_path(asset, "20_治理索引_GOVERNANCE/SOURCE_INDEX.md")
    index_rows = validator.parse_markdown_table(index_path, validator.INDEX_COLUMNS["SOURCE_INDEX.md"])
    source_rows = {validator.clean_cell(row["source_id"]): row for row in index_rows}
    catalog_sources = {(row["asset_path"], row["source_id"]): row for row in catalog["sources"]}
    for kid, (name, old_sha, new_sha, zip_id, new_ref) in BATCH38_LINEAGE.items():
        old_relative = BATCH37_ASSET + "/10_知识文档_KB/" + name + "__20260917.md"
        new_relative = BATCH37_ASSET + "/10_知识文档_KB/" + name + "__20260925.md"
        prior, row = before.get(kid), current.get(kid)
        require(prior is not None and prior["current_document_path"] == old_relative
                and prior["current_document_sha256"] == "sha256:" + old_sha
                and prior["disposition"] == "review_other"
                and prior["published_external_id"] is None,
                "batch38_old_lineage_drift:" + kid)
        require(row is not None and row["document_path"] == new_relative
                and row["source_ref"] == (new_ref or prior["source_ref"])
                and row["source_ids"] == prior["source_ids"] + [zip_id]
                and row["status"] == "review"
                and row["freshness_status"] == "pending_review"
                and row["access_tier"] == "internal"
                and row["source_date"] == "null"
                and row["last_verified_at"] == "null",
                "batch38_current_lineage_drift:" + kid)
        require(sha256(checked_path(knowledge_root, old_relative).read_bytes()) == "sha256:" + old_sha,
                "batch38_old_content_drift:" + kid)
        require(sha256(checked_path(knowledge_root, new_relative).read_bytes()) == "sha256:" + new_sha,
                "batch38_current_content_drift:" + kid)
        source = source_rows.get(zip_id)
        registered = catalog_sources.get((BATCH37_ASSET, zip_id))
        require(source is not None and registered is not None
                and validator.clean_cell(source["linked_knowledge_ids"]) == kid
                and registered["sha256"] == BATCH38_ARCHIVE_SHA[zip_id]
                and registered["relative_path"].lower().endswith(".zip")
                and registered["access_tier"] == "internal"
                and registered["source_date"] == "null",
                "batch38_archive_index_drift:" + zip_id)
        require(sha256(checked_path(asset, registered["relative_path"]).read_bytes()) ==
                BATCH38_ARCHIVE_SHA[zip_id], "batch38_archive_content_drift:" + zip_id)


def unique_by_id(rows: list[dict], label: str) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for row in rows:
        kid = row.get("knowledge_id")
        require(isinstance(kid, str) and kid and kid not in result, "duplicate_or_missing_id:" + label)
        result[kid] = row
    return result


def target_flags(document: dict, path: Path, knowledge_root: Path) -> dict[str, bool]:
    body = path.read_text(encoding="utf-8")
    insert = any(marker in body for marker in validator.THIRD_PARTY_INSERT_MARKERS)
    source = knowledge_root / document["asset_path"] / document["source_ref"]
    require(source.is_file() and not source.is_symlink(), "target_source_ref_missing")
    declared_tier = validator.declared_source_access_tier(source)
    mismatch = bool(declared_tier and declared_tier != document["access_tier"])
    return {"third_party_insert": insert, "source_access_mismatch": mismatch}


def reconcile_records(old_records: list[dict], documents: list[dict], knowledge_root: Path,
                      allowed_ids: set[str], sources: list[dict], expected_count: int = 763) -> tuple[list[dict], list[str]]:
    require_allowed_ids(allowed_ids)
    old_by_id = unique_by_id(old_records, "old")
    current_by_id = unique_by_id(documents, "current")
    require(len(old_by_id) == len(current_by_id) == expected_count, "current_id_count")
    require(old_by_id.keys() == current_by_id.keys(), "id_set_changed")
    require(allowed_ids and allowed_ids <= old_by_id.keys(), "allowed_id_missing")
    source_keys = {(row["asset_path"], row["source_id"]): row for row in sources}
    result: list[dict] = []
    changed_ids: list[str] = []
    for old in old_records:
        kid = old["knowledge_id"]
        current = current_by_id[kid]
        require(old["disposition"] in DISPOSITIONS, "unknown_disposition:" + kid)
        for field in ("status", "access_tier", "freshness_status"):
            require(old[field] == current[field], "governance_drift:" + kid + ":" + field)
        if len(allowed_ids) == 2 and kid in allowed_ids:
            require(old["disposition"] == "review_other"
                    and current.get("owner") == "PAISHU"
                    and current["status"] == "review"
                    and current["freshness_status"] == "pending_review"
                    and current["access_tier"] == "internal"
                    and current.get("last_verified_at") == "null"
                    and current.get("source_date") == "null",
                    "two_target_governance_drift:" + kid)
        if allowed_ids == {BATCH34_TARGET} and kid == BATCH34_TARGET:
            require(old["disposition"] == "review_other"
                    and current.get("owner") == "PAISHU"
                    and current["status"] == "review"
                    and current["freshness_status"] == "pending_review"
                    and current["access_tier"] == "internal"
                    and current.get("last_verified_at") == "null"
                    and current.get("source_date") == "2025-10-30",
                    "batch34_governance_drift:" + kid)
        if allowed_ids in (BATCH37_THREE_TARGETS, BATCH38_FIVE_TARGETS) and kid in allowed_ids:
            require(old["disposition"] == "review_other"
                    and current.get("owner") == "PAISHU"
                    and current["status"] == "review"
                    and current["freshness_status"] == "pending_review"
                    and current["access_tier"] == "internal"
                    and current.get("source_date") == "null"
                    and current.get("last_verified_at") == "null",
                    "workflow_governance_drift:" + kid)
        require(old["published_external_id"] is None or kid not in allowed_ids,
                "published_target_forbidden:" + kid)
        relative = current["document_path"]
        path = checked_path(knowledge_root, relative)
        updated = deepcopy(old)
        updated.update({
            "current_document_path": relative,
            "current_document_sha256": sha256(path.read_bytes()),
            "source_ref": current["source_ref"],
            "source_ids": current["source_ids"],
        })
        for source_id in updated["source_ids"]:
            require((current["asset_path"], source_id) in source_keys,
                    "source_id_unregistered:" + kid + ":" + source_id)
        if kid in allowed_ids:
            expected_ids = old["source_ids"]
            if (allowed_ids == {READING_PROTOCOL_TARGET} and
                    old["current_document_path"] == READING_PROTOCOL_OLD):
                expected_ids = expected_ids + list(READING_PROTOCOL_ADDITIONS)
            if allowed_ids == BATCH37_THREE_TARGETS:
                expected_ids = expected_ids + list(BATCH37_LINEAGE[kid][4])
            if allowed_ids == BATCH38_FIVE_TARGETS:
                expected_ids = expected_ids + [BATCH38_LINEAGE[kid][3]]
            require(updated["source_ids"] == expected_ids, "target_source_ids_changed:" + kid)
            registered_paths = {source_keys[(current["asset_path"], sid)]["relative_path"]
                                for sid in updated["source_ids"]}
            require(updated["source_ref"] in registered_paths,
                    "target_source_ref_not_registered:" + kid)
            if allowed_ids == BATCH31_WAIC_TWO_TARGETS:
                require(updated["source_ref"] == old["source_ref"],
                        "waic_source_ref_drift:" + kid)
            if allowed_ids == {BATCH34_TARGET}:
                require(updated["source_ref"] == old["source_ref"],
                        "batch34_source_ref_drift:" + kid)
            if allowed_ids == BATCH37_THREE_TARGETS:
                require(updated["source_ref"] == old["source_ref"],
                        "batch37_source_ref_drift:" + kid)
            if allowed_ids == BATCH38_FIVE_TARGETS:
                require(updated["source_ref"] == (BATCH38_LINEAGE[kid][4] or old["source_ref"]),
                        "batch38_source_ref_drift:" + kid)
        registered_pdf = any(source_keys[(current["asset_path"], sid)]["relative_path"].lower().endswith(".pdf")
                             for sid in updated["source_ids"])
        require(old["current_registered_pdf"] == registered_pdf, "pdf_source_scope_drift:" + kid)
        if kid in allowed_ids:
            require(old["phase7_historical_disposition"] is None, "phase7_requires_separate_review:" + kid)
            require(old["flags"] == target_flags(current, path, knowledge_root), "target_risk_flag_drift:" + kid)
        differing = {field for field in old if old[field] != updated[field]}
        require(not differing - ALLOWED_RECORD_FIELDS, "record_field_drift:" + kid)
        if differing:
            require(kid in allowed_ids, "non_target_record_drift:" + kid)
            changed_ids.append(kid)
        result.append(updated)
    require(set(changed_ids) == allowed_ids, "target_change_set_mismatch")
    changed_ids.sort(key=lambda kid: kid.encode("utf-8"))
    return result, changed_ids


def verify_summary(old_summary: dict, records: list[dict], manifest: dict) -> None:
    counts = Counter(row["disposition"] for row in records)
    flags = Counter(flag for row in records for flag, yes in row["flags"].items() if yes)
    by_category = {category: {flag: sum(bool(row["flags"][flag]) for row in records
                                     if row["disposition"] == category)
                              for flag in ("source_access_mismatch", "third_party_insert")}
                   for category in DISPOSITIONS}
    require(dict(counts) == old_summary["category_counts"], "category_count_drift")
    require(dict(flags) == old_summary["cross_flags"], "risk_summary_drift")
    require(by_category == old_summary["flags_by_category"], "risk_by_category_drift")
    require(len(records) == old_summary["current_knowledge_ids"] == 763, "summary_id_count")
    published = {row["knowledge_id"]: row["external_id"] for row in manifest["documents"]}
    require(len(published) == manifest["document_count"] == 80, "publish_manifest_count")
    require(all(row["published_external_id"] == published.get(row["knowledge_id"])
                for row in records), "published_identity_drift")
    require(old_summary["published_internal"] == 80 and old_summary["active_confidential_local"] == 13,
            "published_summary_drift")


def build_two_target_markdown(old_path: Path, output_json: Path, old_revision: int,
                              new_revision: int, business_date: str, old: dict, new: dict,
                              changed_ids: list[str], json_bytes: bytes,
                              generated_at: str) -> bytes:
    before = unique_by_id(old["records"], "old")
    after = unique_by_id(new["records"], "new")
    sorted_ids = sorted(changed_ids, key=lambda kid: kid.encode("utf-8"))
    require_allowed_ids(set(sorted_ids))
    old_label = f"__{business_date}" if old_revision == 1 else f"__r{old_revision:02d}__{business_date}"
    categories = new["summary"]["category_counts"]
    active = categories["active_internal_published"] + categories["active_confidential_local"]
    review = sum(count for name, count in categories.items() if name.startswith("review_"))
    lines = [
        f"# PAISHU 全库 763 个当前知识 ID 的处置台账 r{new_revision:02d}",
        "",
        f"- 生成时间：{generated_at}；负责人：PAISHU。",
        f"- 前版：`{old_path.name}`，旧 ledger digest `{old['ledger_digest']}`；原件保留，不原地覆盖。",
        f"- 新 JSON：`{output_json.name}`；文件 SHA-256 `{sha256(json_bytes)}`；规范摘要 `{new['ledger_digest']}`。",
        "- 生成方式：已登记 SOURCE、资产四索引与正式 Markdown 通过当前全局目录确定性重编译；只允许计划内两份 review 知识的当前血缘字段变化，无 LLM 填值、无网络写入。",
        "",
        "## 本次受控变化",
        "",
        "- 仅以下 2 个 ID 的当前版本血缘发生变化；两者仍为 `review/pending_review/internal`，其余 761 条当前记录逐字段不变。",
        "",
        "| knowledge_id | 旧路径 | 旧 SHA-256 | 旧主要来源 | 新路径 | 新 SHA-256 | 新主要来源 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for kid in sorted_ids:
        prior, current = before[kid], after[kid]
        lines.append("| " + " | ".join((kid, prior["current_document_path"],
            prior["current_document_sha256"], prior["source_ref"],
            current["current_document_path"], current["current_document_sha256"],
            current["source_ref"])) + " |")
    lines += [
        "",
        f"- 763 个唯一 ID、{active} active / {review} review / {categories['deprecated']} deprecated、"
        f"{new['summary']['published_internal']} 份 internal 已发布、"
        f"{new['summary']['active_confidential_local']} 份 confidential 本地保留、"
        f"{categories['review_other']} 个 `review_other` 均未重分类；"
        f"风险标记 {new['summary']['cross_flags']['third_party_insert']}/"
        f"{new['summary']['cross_flags']['source_access_mismatch']} 不变。",
        "",
        "## 用途与限制",
        "",
        f"本 r{new_revision:02d} 为当前路径/来源的派生导航快照；旧 `{old_label}` 台账仅作历史前态，"
        "不可再用其中两目标的文件路径或 SHA 启动写入。每个后续批次仍须独立复算当时文件、SOURCE 与索引。"
        "两 ID 均未因刷新台账而激活、向量化或取得对外使用权、收入与案例证明。",
        "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} last_verified_at={generated_at} authority_scope=project-governance-derived-ledger source_hash={sha256(json_bytes)} freshness_status=current supersedes={old_path.name} superseded_by=none -->",
        "",
    ]
    return "\n".join(lines).encode("utf-8")


def build_markdown(old_path: Path, output_json: Path, old_revision: int, new_revision: int,
                   business_date: str, old: dict, new: dict, changed_ids: list[str],
                   json_bytes: bytes, generated_at: str) -> bytes:
    require(len(changed_ids) == len(set(changed_ids)), "duplicate_changed_id")
    require_allowed_ids(set(changed_ids))
    if set(changed_ids) == BATCH38_FIVE_TARGETS and old_revision == 7 and new_revision == 8:
        before = unique_by_id(old["records"], "old")
        after = unique_by_id(new["records"], "new")
        lines = [
            "# PAISHU 全库 763 个当前知识 ID 的处置台账 r08", "",
            f"- 生成时间：{generated_at}；负责人：PAISHU。",
            f"- 前版：`{old_path.name}`；旧 ledger digest `{old['ledger_digest']}`；原件保留，不原地覆盖。",
            f"- 新 JSON：`{output_json.name}`；文件 SHA-256 `{sha256(json_bytes)}`；规范摘要 `{new['ledger_digest']}`。",
            "- 生成方式：从当前四索引、正式 Markdown 与全局目录确定性重编译；仅允许五份 review 工作流的当前路径、SHA、ZIP 来源及两处主引用修正。", "",
            "## 本次受控变化", "",
            "| knowledge_id | 旧 SHA-256 | 新 SHA-256 | 新增 ZIP source_id | 主来源修正 |",
            "| --- | --- | --- | --- | --- |",
        ]
        for kid in sorted(changed_ids, key=lambda value: value.encode("utf-8")):
            prior, current = before[kid], after[kid]
            zip_id = BATCH38_LINEAGE[kid][3]
            ref_change = "无" if prior["source_ref"] == current["source_ref"] else "已登记原 MD"
            lines.append(f"| {kid} | {prior['current_document_sha256']} | "
                         f"{current['current_document_sha256']} | {zip_id} | {ref_change} |")
        lines += [
            "", "五份仍为 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`；"
            "其余 758 个当前 ID 逐字段不变，853 个 SOURCE 对象、93 active / 658 review / 12 deprecated、"
            "80 份 internal 已发布、13 份 confidential 本地保留及既有风险计数不变。", "",
            "## 用途与限制", "",
            "r08 仅是来源血缘和当前路径的派生导航；r07 只作历史前态。ZIP 字节一致不能证明"
            "作者、再用权利、平台当前适用性或对外发布资格；五项不得因本次刷新而激活、向量化或送 Provider。", "",
            f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} last_verified_at={generated_at} authority_scope=project-governance-derived-ledger source_hash={sha256(json_bytes)} freshness_status=current supersedes={old_path.name} superseded_by=none -->", "",
        ]
        return "\n".join(lines).encode("utf-8")
    if set(changed_ids) == BATCH37_THREE_TARGETS and old_revision == 6 and new_revision == 7:
        before = unique_by_id(old["records"], "old")
        after = unique_by_id(new["records"], "new")
        lines = [
            "# PAISHU 全库 763 个当前知识 ID 的处置台账 r07", "",
            f"- 生成时间：{generated_at}；负责人：PAISHU。",
            f"- 前版：`{old_path.name}`，旧 ledger digest `{old['ledger_digest']}`；原件保留，不原地覆盖。",
            f"- 新 JSON：`{output_json.name}`；文件 SHA-256 `{sha256(json_bytes)}`；规范摘要 `{new['ledger_digest']}`。",
            "- 生成方式：按当前四索引和正式 Markdown 确定性重编译；只允许三份 review 工作流的当前版本路径、SHA 与已登记 ZIP 来源 ID 增量。", "",
            "## 本次受控变化", "",
            "| knowledge_id | 旧 SHA-256 | 新 SHA-256 | 新增 ZIP source_id |",
            "| --- | --- | --- | --- |",
        ]
        for kid in sorted(changed_ids, key=lambda value: value.encode("utf-8")):
            prior, current = before[kid], after[kid]
            additions = ", ".join(BATCH37_LINEAGE[kid][4])
            lines.append(f"| {kid} | {prior['current_document_sha256']} | "
                         f"{current['current_document_sha256']} | {additions} |")
        lines += [
            "",
            "三份仍为 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`；"
            "其余 760 个当前 ID 逐字段不变，853 个来源对象、93 active / 658 review / 12 deprecated、"
            "80 份 internal 已发布、13 份 confidential 本地保留、99 个 review_other 与既有风险计数不变。", "",
            "## 用途与限制", "",
            "r07 是来源血缘和当前路径的派生导航；r06 仅作历史前态。ZIP 成员字节一致不证明"
            "原作者、素材/肖像权、医学正确性、平台现时规则或外部 Provider 处理权利。"
            "三项不得因台账刷新而激活、向量化或用于未经核验的对外内容。后续批次继续重算真字节及四索引。", "",
            f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} last_verified_at={generated_at} authority_scope=project-governance-derived-ledger source_hash={sha256(json_bytes)} freshness_status=current supersedes={old_path.name} superseded_by=none -->", "",
        ]
        return "\n".join(lines).encode("utf-8")
    if changed_ids == [BATCH34_TARGET] and old_revision == 5 and new_revision == 6:
        before = unique_by_id(old["records"], "old")[BATCH34_TARGET]
        after = unique_by_id(new["records"], "new")[BATCH34_TARGET]
        lines = [
            "# PAISHU 全库 763 个当前知识 ID 的处置台账 r06", "",
            f"- 生成时间：{generated_at}；负责人：PAISHU。",
            f"- 前版：`{old_path.name}`，旧 ledger digest `{old['ledger_digest']}`；原件保留，不原地覆盖。",
            f"- 新 JSON：`{output_json.name}`；文件 SHA-256 `{sha256(json_bytes)}`；规范摘要 `{new['ledger_digest']}`。",
            "- 生成方式：从现时四索引、正式 Markdown 与目录确定性重编译；仅一份待复核知识的当前路径/指纹和对应已登记 SOURCE 日期元数据改变。", "",
            "## 本次受控变化", "",
            f"- 唯一变化 ID：`{BATCH34_TARGET}`；旧路径 `{before['current_document_path']}`，旧 SHA `{before['current_document_sha256']}`。",
            f"- 新路径 `{after['current_document_path']}`，新 SHA `{after['current_document_sha256']}`；同一 source_ref `{after['source_ref']}`，原件明示日期 `2025-10-30` 已在知识与 SOURCE_INDEX 补录。",
            "- 其他 762 条当前记录逐字段不变；763 个唯一 ID、93 active / 658 review / 12 deprecated、80 份 internal 已发布、13 份 confidential 本地保留、99 个 review_other 均未重分类；风险标记 74/1 不变。", "",
            "## 用途与限制", "",
            "r06 是路径/来源的派生导航快照，r05 只作历史前态。该 ID 仍为 `review/pending_review/internal`、`last_verified_at=null`；补录原件日期不等于全文事实、适用性或权利核验，不得据此激活、送 Provider 或写向量。后续批次须重算当时真字节和索引。", "",
            f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} last_verified_at={generated_at} authority_scope=project-governance-derived-ledger source_hash={sha256(json_bytes)} freshness_status=current supersedes={old_path.name} superseded_by=none -->", "",
        ]
        return "\n".join(lines).encode("utf-8")
    if len(changed_ids) == 2:
        return build_two_target_markdown(old_path, output_json, old_revision, new_revision,
                                         business_date, old, new, changed_ids, json_bytes,
                                         generated_at)
    kid = changed_ids[0]
    before = unique_by_id(old["records"], "old")[kid]
    after = unique_by_id(new["records"], "new")[kid]
    old_label = f"__{business_date}" if old_revision == 1 else f"__r{old_revision:02d}__{business_date}"
    lines = [
        f"# PAISHU 全库 763 个当前知识 ID 的处置台账 r{new_revision:02d}",
        "",
        f"- 生成时间：{generated_at}；负责人：PAISHU。",
        f"- 前版：`{old_path.name}`，旧 ledger digest `{old['ledger_digest']}`；原件保留，不原地覆盖。",
        f"- 新 JSON：`{output_json.name}`；文件 SHA-256 `{sha256(json_bytes)}`；规范摘要 `{new['ledger_digest']}`。",
        "- 生成方式：已登记 SOURCE、资产四索引与正式 Markdown 通过当前全局目录确定性重编译；只允许指定 review ID 的当前版本血缘字段变化，无 LLM 填值、无网络写入。",
        "",
        "## 本次受控变化",
        "",
        f"- 唯一变化 ID：`{kid}`；状态 `{after['status']}`、密级 `{after['access_tier']}`、分类 `{after['disposition']}` 与前版相同；其余 762 条当前记录不变。",
        f"- 旧路径：`{before['current_document_path']}`；旧 SHA：`{before['current_document_sha256']}`；旧主要来源：`{before['source_ref']}`。",
        f"- 新路径：`{after['current_document_path']}`；新 SHA：`{after['current_document_sha256']}`；新主要来源：`{after['source_ref']}`。",
        "- 763 个唯一 ID、93 active / 658 review / 12 deprecated、80 份 internal 已发布、13 份 confidential 本地保留、99 个 `review_other` 均未重分类；风险标记 74/1 不变。",
        "",
        "## 用途与限制",
        "",
        f"本 r{new_revision:02d} 为当前路径/来源的派生导航快照；旧 `{old_label}` 台账仅作历史前态，不可再用其中的目标文件路径或 SHA 启动写入。每个后续批次仍须独立复算当时文件、SOURCE 与索引。该 ID 仍为待复核，不得因刷新台账而激活、向量化或外发客户材料。",
        "",
        f"<!-- PAISHU_META created_at={generated_at} updated_at={generated_at} last_verified_at={generated_at} authority_scope=project-governance-derived-ledger source_hash={sha256(json_bytes)} freshness_status=current supersedes={old_path.name} superseded_by=none -->",
        "",
    ]
    return "\n".join(lines).encode("utf-8")


def write_new_pair(json_path: Path, json_bytes: bytes, md_path: Path, md_bytes: bytes,
                   injector=None) -> None:
    """Create exactly two new files; remove only files opened by this call on failure."""
    created: list[Path] = []
    try:
        for path, data in ((json_path, json_bytes), (md_path, md_bytes)):
            stream = path.open("xb")
            created.append(path)
            with stream:
                if injector is None:
                    stream.write(data)
                else:
                    injector(path, stream, data)
    except Exception:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise


def refresh(project_root: Path, old_json: Path, old_md: Path, output_json: Path,
            output_md: Path, generated_at: str, allowed_ids: set[str], apply: bool,
            verify_existing: bool = False) -> dict:
    project_root = project_root.resolve()
    knowledge_root = project_root / "knowledge-retrieval"
    require(knowledge_root.is_dir(), "knowledge_root_missing")
    moment = datetime.fromisoformat(generated_at)
    require(moment.tzinfo is not None and moment.utcoffset() is not None, "generated_at_timezone_required")
    old_revision, new_revision, business_date = verify_version_transition(
        old_json, old_md, output_json, output_md, moment)
    require_allowed_ids(allowed_ids)
    require(not (apply and verify_existing), "apply_verify_conflict")
    if verify_existing:
        require(output_json.is_file() and output_md.is_file()
                and not output_json.is_symlink() and not output_md.is_symlink(), "existing_output_missing")
    elif apply:
        require(not output_json.exists() and not output_md.exists(), "output_exists")
    require(output_json.parent == output_md.parent == old_json.parent == old_md.parent,
            "output_scope_mismatch")
    old = json.loads(old_json.read_text(encoding="utf-8"))
    verify_old_digest(old)
    require(old["ledger_digest"] in old_md.read_text(encoding="utf-8"), "old_md_digest_mismatch")
    actual_inputs = verify_source_inputs(old, project_root, allowed_ids)
    catalog = verify_current_catalog(knowledge_root, moment.date().isoformat())
    require(catalog["document_count"] == 763 and catalog["source_count"] == 853,
            "catalog_scope_count")
    if len(allowed_ids) == 2:
        if allowed_ids == BATCH28_TWO_TARGETS:
            verify_batch28_exact_lineage(old, catalog, knowledge_root)
        elif allowed_ids == BATCH31_WAIC_TWO_TARGETS:
            verify_batch31_waic_exact_lineage(old, catalog, knowledge_root)
        else:
            verify_other2_exact_lineage(old, catalog, knowledge_root)
    elif is_batch34_frozen_transition(old_revision, new_revision, allowed_ids):
        verify_batch34_exact_lineage(old, catalog, knowledge_root)
    elif allowed_ids == BATCH37_THREE_TARGETS:
        verify_batch37_exact_lineage(old, catalog, knowledge_root)
    elif allowed_ids == BATCH38_FIVE_TARGETS:
        verify_batch38_exact_lineage(old, catalog, knowledge_root)
    elif (old_revision, new_revision, allowed_ids) == (
            10, 11, {READING_PROTOCOL_TARGET}):
        verify_reading_protocol_exact_lineage(old, catalog, knowledge_root)
    records, changed_ids = reconcile_records(old["records"], catalog["documents"],
                                             knowledge_root, allowed_ids, catalog["sources"])
    manifest = json.loads((knowledge_root / "10_GOVERNANCE/vector-publish-current-manifest.json").read_text())
    verify_summary(old["summary"], records, manifest)
    new = deepcopy(old)
    new["records"] = records
    new["generated_at"] = generated_at
    new["source_inputs_sha256"] = actual_inputs
    new.pop("ledger_digest")
    new["ledger_digest"] = sha256(canonical(new))
    json_bytes = pretty(new)
    md_bytes = build_markdown(old_json, output_json, old_revision, new_revision,
                              business_date, old, new, changed_ids, json_bytes, generated_at)
    if verify_existing:
        require(output_json.read_bytes() == json_bytes, "existing_json_drift")
        require(output_md.read_bytes() == md_bytes, "existing_md_drift")
    result = {"ok": True, "mode": "apply" if apply else "verify_existing" if verify_existing else "dry_run", "current_ids": len(records),
              "changed_ids": changed_ids, "rejected_records": 0, "fallback_count": 0,
              "old_digest": old["ledger_digest"], "new_digest": new["ledger_digest"],
              "json_sha256": sha256(json_bytes), "md_sha256": sha256(md_bytes),
              "mutation_authority": apply}
    if apply:
        write_new_pair(output_json, json_bytes, output_md, md_bytes)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--old-json", type=Path, required=True)
    parser.add_argument("--old-md", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    parser.add_argument("--generated-at", required=True)
    parser.add_argument("--allowed-knowledge-id", action="append", required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--verify-existing", action="store_true")
    args = parser.parse_args()
    try:
        allowed_ids = checked_allowed_ids(args.allowed_knowledge_id)
        result = refresh(args.project_root, args.old_json, args.old_md, args.output_json,
                         args.output_md, args.generated_at, allowed_ids,
                         args.apply, args.verify_existing)
    except (RefreshError, catalog_builder.CatalogError, OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc), "mutation_authority": False}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
