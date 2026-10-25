#!/usr/bin/env python3
"""Create exact 12-document historical/hold review candidates from r15."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_review_revision_batch as batch
from scripts import refresh_full_corpus_disposition_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator

BASE = "10_GOVERNANCE/global-markdown-first-catalog/"
LEDGER = BASE + "FULL_CORPUS_DISPOSITION_LEDGER__r15__20260928.json"
LEDGER_SHA = "sha256:92ff7e6267fcb94aa42c58520d7d1422fa4fbf8f897c10cde424138a455ff5b9"
EVIDENCE = BASE + "HEALTH_559_EVIDENCE_COVERAGE__r23__20260927.json"
EVIDENCE_SHA = "sha256:91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed"
SELECTION = BASE + "HEALTH_R24_SHORT12_SELECTION__20260928.json"
SELECTION_SHA = "sha256:184d19c3ac8c3fbfdf6d925f2c9126f0106633caff4558b8978e873216cdf910"
MANIFEST = BASE + "HEALTH_R24_SHORT12_REVISION_PRESTATE__20260928.json"
DATE = "2026-09-28"

# type, source-bounded material description, locator, unresolved boundary
CARDS = {
    "07B86EEF724B": (
        "historical",
        "现存转写的报告页显示 2017.10.19；方正证券当时讨论西王食品玉米油与保健品业务。这是 2017 年证券研究判断，不是 2026 年公司经营事实或投资建议。",
        "登记转写第 95、138–142 行；原 PDF 当前缺失，报告日期未由原件重核。",
        "原 PDF 同版、分析预测兑现情况与转载引用权未核；不保留联系方式、评级或目标价。"),
    "146A899D6EF0": (
        "no_retain_content",
        "当前单页图片转写不能提炼可靠知识命题；题名只作寻找原图的书目线索。",
        "登记转写第 56–60 行为不连贯 OCR；报告或图片正文同版未证。",
        "原 JPG 与图像再用权待核；不得由题名补造报告结论。"),
    "27DB3D59413F": (
        "no_retain_content",
        "当前单页图片转写不足以支持养老储蓄或企业年金事实。",
        "登记转写第 56–94 行大部不可辨；孤立词句没有可核上下文。",
        "原图、出处、日期与权利待核；不得据此计算养老金额或作财务建议。"),
    "4800F5066BDD": (
        "no_retain_content",
        "当前单页图片转写仅见零散收益数字，不能形成基金收益知识。",
        "登记转写第 56–66 行缺基金名、完整统计期与分母。",
        "原图和数据口径待核；不得保留收益率为可比较或可预测结论。"),
    "5247ADCB112B": (
        "historical",
        "本地转写援引 2021 年全国居民人均预期寿命 78.2 岁，仅作为带年份的历史统计引述。不能由该平均数直接推出个体存活概率或养老金回本；文内退休年龄预测也不能用于当前决策。",
        "登记转写第 65–74 行；课程发文日期未证，统计年份不等于来源日期。",
        "当前退休制度、个体寿命和养老金方案需另查一方现行材料；本卡不是医疗、法律或财务建议。"),
    "74179EC5503C": (
        "historical",
        "现存转写的报告页显示 2017.10.19；方正证券当时讨论西王食品玉米油与保健品业务。这是 2017 年证券研究判断，不是 2026 年公司经营事实或投资建议。",
        "登记转写第 95、138–142 行；原 PDF 当前缺失，报告日期未由原件重核。",
        "与另一登记条目疑似重复转写，但历史原 PDF 指纹不同，同版关系未知；转载引用权未核，不保留联系方式、评级或目标价。"),
    "9BAF3CE7CFCD": (
        "no_retain_content",
        "当前单页图片转写仅保留昵称、时间与乱码，不能支持题名中的养老命题。",
        "登记转写第 56–59 行；标题并非正文证据。",
        "原图、发布者、日期及截图权利待核；不得据此回答养老或房产问题。"),
    "C5E4690847F9": (
        "historical",
        "本地课程转述 2019 年前后某平台医疗保健消费增长观察；其中同比增长 75% 仅是未取得同版一方材料的历史引述，不代表 2026 年市场表现。",
        "登记转写第 68–70 行；2019Q1 是所述统计期，不是已核课程发布日期。",
        "平台原始数据、样本口径与转载权未证；不得把 75% 当作当前事实或增长预测。"),
    "C8818CEF4F2A": (
        "no_retain_content",
        "当前图片 OCR 无法形成有关中国三支柱养老体系的可靠命题。",
        "登记转写第 56–61 行主要为无法辨认的字符。",
        "原图、发布者、日期与权利待核；不能以题名替代政策来源。"),
    "CFE7CCEF31FE": (
        "historical",
        "本地截图标示 2017.07–2018.06 的调研区间，并指向一份跨境健康消费趋势材料。它只能证明截图的历史主题，不能证明截图与公开报告同版。",
        "登记转写第 69–71 行；调研区间不是已核发布日期。",
        "榜单名次 OCR 不可信，图表及商用复用权未核；不得把历史偏好当作当前消费者偏好。"),
    "E6BAAA9C4630": (
        "historical",
        "本地课程援引国家统计局养老产业统计分类（2020）的养老产业范围，可作为核对官方分类的检索线索。课程对 2022 年市场规模的预测不是 2026 年实绩。",
        "登记转写第 61、63、73 行；课程发文日期未知，官方分类与课程全文不是同一来源。",
        "课程中的 9073 结构、机构数、市场规模与外资项目数尚未逐项核证；外发权未证。"),
    "FDED17DE62CB": (
        "historical",
        "未标明刊期的课程讨论社区居家养老的服务成本、支付方与政府采购等经营问题。这些是讨论主题，不证明社区养老普遍不盈利，也不构成现行经营建议。",
        "登记转写第 72–78 行及后续论述；所引德勤报告同版未证。",
        "访谈、商业模式、补贴与长护险规则有地域和时间差异；课程及第三方引文外用权未证。"),
}


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def transform(old_text: str, meta: dict[str, str], old_rel: str,
              source_id: str, source_sha: str, card: tuple[str, str, str, str]) -> bytes:
    kid = meta["knowledge_id"]
    require(meta["id"] == kid and meta["version"] == "1.0"
            and meta["status"] == "review"
            and meta["freshness_status"] == "pending_review"
            and meta["access_tier"] == "internal"
            and meta["owner"] == "PAISHU"
            and meta["last_verified_at"] == "null"
            and validator.split_values(meta["source_ids"]) == [source_id],
            "old_metadata_drift:" + kid)
    require(old_text.startswith("---\n") and old_text.count("\n---\n") >= 1,
            "frontmatter_missing:" + kid)
    front = old_text.split("\n---\n", 1)[0] + "\n---\n"
    for field, value in (("version", "1.1"), ("generated_at", DATE),
                         ("updated_at", DATE), ("supersedes", old_rel)):
        front, count = re.subn(rf"^{field}: .*$", f'{field}: "{value}"',
                               front, count=1, flags=re.MULTILINE)
        require(count == 1, "frontmatter_field_drift:" + kid + ":" + field)
    kind, knowledge, locator, gaps = card
    require(kind in {"historical", "no_retain_content"}, "card_kind_drift:" + kid)
    scope = ("历史材料摘要；只记录登记转写可定位的信息，不宣称整文或现时适用性已核验。"
             if kind == "historical" else
             "无可可靠抽取的知识命题；保留书目线索和登记证据，等待原图或原件复核。")
    body = (
        f"# {meta['title']}\n\n"
        "## Applicable scope\n\n"
        f"- {scope}\n"
        "- 当前正式状态仍为 review/pending_review/internal；last_verified_at=null。\n\n"
        "## Core knowledge\n\n"
        f"- {knowledge}\n\n"
        "## Evidence and source mapping\n\n"
        f"- 登记来源：{source_id}；当前 SOURCE 真 SHA-256：{source_sha}。\n"
        f"- 本地定位：{locator}\n"
        "- 原始 PDF/JPG/DOCX 的旧指纹只作历史记录；原件缺失时不称其已在本轮重算。\n\n"
        "## Conflicts, uncertainty, and missing information\n\n"
        f"- {gaps}\n"
        "- 本次仅核登记转写与代表命题；整文权利、隐私和 2026 年适用性未获通过。\n\n"
        "## Usage boundary\n\n"
        "- 仅供本地授权复核，不进入活动检索、Provider、向量或对外发布。\n\n"
        "## Review record\n\n"
        "- 2026-09-28 完成来源定位与有限内容整理；不刷新知识有效性核验日期。\n\n"
        "<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=null "
        "authority_scope=project-knowledge source_hash=" + source_sha +
        " freshness_status=pending_review supersedes=" + old_rel +
        " superseded_by=none -->\n"
    )
    return (front + "\n" + body).encode("utf-8")


def prepare(root: Path, apply: bool) -> dict:
    require(datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat() == DATE,
            "business_date_changed")
    for rel, expected in ((LEDGER, LEDGER_SHA), (EVIDENCE, EVIDENCE_SHA),
                          (SELECTION, SELECTION_SHA)):
        require(ledger.sha256(batch.regular(root / rel)) == expected,
                "frozen_input_drift:" + rel)
    prior = {row["knowledge_id"]: row for row in json.loads(
        batch.regular(root / LEDGER))["records"]}
    health = json.loads(batch.regular(root / EVIDENCE))
    previous = {row["knowledge_id"]: row for row in health["records"]}
    excluded = set(health["next_selection_baseline"]["exclude_bounded_audit_ids"])
    ids = json.loads(batch.regular(root / SELECTION))["knowledge_ids"]
    require(len(ids) == len(set(ids)) == len(CARDS) == 12
            and {kid.rsplit("-", 1)[-1] for kid in ids} == set(CARDS),
            "selected_id_set_drift")
    current = {row["knowledge_id"]: row for row in json.loads(
        batch.regular(root / batch.GLOBAL / "catalog.json"))["documents"]}
    require(len(current) == len(prior) == 763, "catalog_scope_drift")
    output: dict[str, bytes] = {}
    items = []
    source_paths: set[str] = set()
    assets: set[str] = set()
    for kid in ids:
        doc, record = current[kid], prior[kid]
        asset, old_full = doc["asset_path"], doc["document_path"]
        old_bytes = batch.regular(root / old_full)
        require(record["current_document_path"] == old_full
                and record["current_document_sha256"] == ledger.sha256(old_bytes)
                and record["status"] == doc["status"] == "review"
                and record["access_tier"] == doc["access_tier"] == "internal"
                and record["freshness_status"] == "pending_review"
                and record["published_external_id"] is None
                and previous[kid]["checks"]["representative_claim_checked"] is None
                and kid not in excluded,
                "selected_current_drift:" + kid)
        old_rel = Path(old_full).relative_to(asset).as_posix()
        meta = validator.parse_frontmatter(root / old_full)
        require(validator.split_values(meta["source_ids"]) == doc["source_ids"]
                and meta["source_ref"] == doc["source_ref"]
                and len(doc["source_ids"]) == 1,
                "source_lineage_drift:" + kid)
        sid = doc["source_ids"][0]
        rows = batch.table_rows(root / asset / validator.GOVERNANCE_DIR /
                                "SOURCE_INDEX.md", "SOURCE_INDEX.md")
        sr = batch.one(rows, source_id=sid)
        source_full = asset + "/" + sr["relative_path"]
        source_bytes = batch.regular(root / source_full)
        require(sr["access_tier"] == "internal"
                and sr["sha256"] == ledger.sha256(source_bytes)
                and kid in validator.split_values(sr["linked_knowledge_ids"])
                and previous[kid]["source_links"][0]["id"] == sid
                and previous[kid]["source_links"][0]["sha256"] ==
                ledger.sha256(source_bytes).removeprefix("sha256:"),
                "source_byte_drift:" + kid)
        source_paths.add(source_full)
        old_name = Path(old_rel).name
        require(old_name.endswith("__20260917.md"),
                "old_filename_drift:" + kid)
        new_rel = validator.KNOWLEDGE_DIR + "/" + old_name.replace(
            "__20260917.md", "__20260928.md")
        new_full = asset + "/" + new_rel
        require(not (root / new_full).exists(), "new_filename_occupied:" + kid)
        output[new_full] = transform(
            old_bytes.decode("utf-8"), meta, old_rel, sid, sr["sha256"],
            CARDS[kid.rsplit("-", 1)[-1]])
        items.append({"knowledge_id": kid, "asset_path": asset,
                      "old_file": old_rel, "new_file": new_rel})
        assets.add(asset)
    required = {batch.MARKER, *(batch.GLOBAL + "/" + name for name in batch.OUTPUTS)}
    required.update(source_paths)
    for asset in assets:
        required.update(asset + "/" + validator.GOVERNANCE_DIR + "/" + name
                        for name in batch.INDEXES)
    for item in items:
        required.add(item["asset_path"] + "/" + item["old_file"])
        required.add(item["asset_path"] + "/" + item["new_file"])
    hashes = {}
    for rel in sorted(required):
        data = output[rel] if rel in output else batch.regular(batch.ensure_parents(root, rel))
        hashes[rel] = "sha256:" + batch.sha(data)
    manifest = {"schema_version": batch.SCHEMA, "business_date": DATE,
                "items": items, "sha256": hashes}
    payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    result = {"ok": True, "mode": "apply" if apply else "dry_run",
              "selected": len(items), "historical_cards": 7,
              "no_retain_content_cards": 5, "unique_sources": len(source_paths),
              "manifest_sha256": ledger.sha256(payload)}
    if not apply:
        return result
    created: list[Path] = []
    try:
        for rel, data in sorted(output.items()):
            target = root / rel
            with target.open("xb") as stream:
                created.append(target)
                stream.write(data)
        target = root / MANIFEST
        with target.open("xb") as stream:
            created.append(target)
            stream.write(payload)
    except Exception:
        for target in reversed(created):
            target.unlink(missing_ok=True)
        raise
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.root.resolve(), args.apply),
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
