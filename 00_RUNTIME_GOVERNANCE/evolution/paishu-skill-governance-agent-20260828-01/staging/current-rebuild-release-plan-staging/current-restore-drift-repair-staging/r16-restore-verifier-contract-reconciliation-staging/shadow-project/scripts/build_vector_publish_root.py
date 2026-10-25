#!/usr/bin/env python3
"""Build the named, status-aware vector-publish root for the default text collection.

The publish root is a derived projection. It keeps one logical Markdown
document per reusable knowledge asset, while staging review/draft assets with
their original governance state so they can be imported without becoming
default-retrievable before approval.
"""

from __future__ import annotations

import json
import hashlib
from datetime import datetime
from pathlib import Path
import shutil

try:
    import yaml  # type: ignore
except ModuleNotFoundError:  # Keep the projection builder runnable on the stock macOS Python.
    yaml = None


ROOT = Path(__file__).resolve().parents[1]
KB_ROOT = ROOT / "knowledge-retrieval"
PUBLISH_ROOT = KB_ROOT / "10_GOVERNANCE/vector-publish"
MANIFEST = KB_ROOT / "10_GOVERNANCE/vector-publish-manifest.yml"
IGNORED_HASH_PARTS = {".DS_Store", "__pycache__", ".git", ".pytest_cache"}
IGNORED_HASH_SUFFIXES = {".pyc", ".pyo", ".swp"}

ASSETS = [
    {
        "source": KB_ROOT / "02_SOP/client-materials-intake",
        "filename": "01_客户素材与资料采集_结构与验收规则.md",
        "title": "客户素材与资料采集：结构与验收规则",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "06_RESEARCH/acquisition-copy-script-framework",
        "filename": "02_获客文案脚本拆解框架_方法论.md",
        "title": "获客文案脚本拆解框架：方法论",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/aigc-visual-production",
        "filename": "03_AIGC视觉生产_工作流与质检.md",
        "title": "AIGC视觉生产：工作流与质检",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-content-engineering-course",
        "filename": "04_AI内容工程化课程_知识地图与执行SOP_待审核.md",
        "title": "AI内容工程化课程：知识地图与执行SOP",
        "kind": "course-kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/paishu-memory",
        "filename": "12_PAISHU记忆_待审核.md",
        "title": "PAISHU记忆（待审核）",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "06_RESEARCH/acquisition-copy-script-complete",
        "filename": "13_获客文案脚本拆解完整方法论_待审核.md",
        "title": "获客文案脚本拆解完整方法论",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "06_RESEARCH/business-essence-three-layer",
        "filename": "14_商业的本质_三层判别体系_待审核.md",
        "title": "商业的本质：三层判别体系",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "06_RESEARCH/lijigang-prompt-system",
        "filename": "15_李继刚提示词系统知识集_待审核.md",
        "title": "李继刚提示词系统知识集",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/explicit-implicit-logic",
        "filename": "16_显式与隐性逻辑系统提示词_待审核.md",
        "title": "显式与隐性逻辑系统提示词",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/writing-skills",
        "filename": "17_写作技能知识库_待审核.md",
        "title": "写作技能知识库",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "06_RESEARCH/first-principles-business",
        "filename": "18_第一性原理的商业知识体系_待审核.md",
        "title": "第一性原理的商业知识体系",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "06_RESEARCH/first-principles-cognition",
        "filename": "19_第一性原理认知知识体系_待审核.md",
        "title": "第一性原理认知知识体系",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "06_RESEARCH/ai-enterprise-decision-cognition",
        "filename": "20_AI时代的企业决策与认知升级_待审核.md",
        "title": "AI时代的企业决策与认知升级",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/self-media-writing-style",
        "filename": "21_自媒体作者写作风格完整知识库_待审核.md",
        "title": "自媒体作者写作风格完整知识库",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-self-media/research-info-collection",
        "filename": "22_AI自媒体_研究_信息搜集.md",
        "title": "AI自媒体：研究：信息搜集",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-self-media/research-viral-content",
        "filename": "23_AI自媒体_研究_拆解爆款内容.md",
        "title": "AI自媒体：研究：拆解爆款内容",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-self-media/creative-script-writing",
        "filename": "24_AI自媒体_创作_剧本或脚本写作.md",
        "title": "AI自媒体：创作：剧本或脚本写作",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-self-media/creative-marketing-text-assets",
        "filename": "25_AI自媒体_创作_创意营销文本与素材.md",
        "title": "AI自媒体：创作：创意营销文本与生成创意营销素材",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-self-media/creative-science-content",
        "filename": "26_AI自媒体_创作_写科普内容.md",
        "title": "AI自媒体：创作：写科普内容",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-self-media/content-distribution",
        "filename": "27_AI自媒体_分发_内容分发.md",
        "title": "AI自媒体：分发：内容分发",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-self-media/aigc-xiaohongshu-prediction",
        "filename": "28_AI自媒体_AIGC运营_小红书内容表现研究框架.md",
        "title": "AI自媒体：AIGC运营：小红书内容表现研究框架",
        "kind": "kb",
    },
    {
        "source": KB_ROOT / "09_RAG_MATERIALS/ai-self-media/sop-wechat-viral-article",
        "filename": "29_AI自媒体_SOP_公众号文章生产流程.md",
        "title": "AI自媒体：SOP：公众号文章生产流程",
        "kind": "kb",
    },
]

EXCLUDED = [
    {
        "path": "02_SOP/client-materials-intake/source/",
        "reason": "保留 DOCX 原始溯源，不作为独立向量文档；内容已进入命名后的客户素材资产。",
    },
    {
        "path": "09_RAG_MATERIALS/ai-content-engineering-course/README.md、metadata.yml、governance.md",
        "reason": "结构说明和治理元数据不作为正文检索；状态通过发布文档 frontmatter 保留。",
    },
    {
        "path": "09_RAG_MATERIALS/ai-content-engineering-course/source/",
        "reason": "原始 JSON/来源说明保留在 canonical source，不直接进入向量库。",
    },
    {
        "path": "**/README.md、metadata.yml、SQLite、生成索引",
        "reason": "结构噪声、元数据或生成物，不建立独立向量文档。",
    },
    {
        "path": "09_RAG_MATERIALS/ai-self-media/source/creative-marketing-assets/",
        "reason": "正文与 creative-marketing-copy 仅标题不同，已保留双源并合并为一个逻辑向量资产。",
    },
    {
        "path": "09_RAG_MATERIALS/ai-self-media/source/**/图片和附件/、*.xlsx、*.txt",
        "reason": "作为对应正文的附件溯源保留，不拆成独立向量文档；避免图片和原始数据噪声召回。",
    },
]

FILENAME_OVERRIDES = {
    "06_RESEARCH/ai-job-efficiency-suite-intake": "88_AI_岗位提效套件摄取研究_待审核.md",
    "06_RESEARCH/business-format-and-value-chain-boundary": "89_业态与产业链边界知识库_待审核.md",
    "06_RESEARCH/business-format-strategy-workbench": "87_公开证据驱动的业态战略工作台_待审核.md",
    "06_RESEARCH/paishu-business-methodology": "30_PAISHU商学方法论_逐段证据级知识库.md",
    "06_RESEARCH/building-second-brain-methodology": "82_打造第二大脑方法论知识资产_待审核.md",
    "06_RESEARCH/zk-skills-methods-20260809": "90_站酷Skills可复用方法库.md",
    "03_PEOPLE/paishu-personal-ip": "31_PAISHU个人IP知识库.md",
    "01_FAQ/ecommerce-operations-faq": "70_电商经营_FAQ.md",
    "02_SOP/ecommerce-operations-playbook": "71_电商运营全链路_Playbook.md",
    "04_PRODUCTS/ecommerce-product-intake-template": "72_电商产品接入模板.md",
    "05_CASES/ecommerce-simulation-case-library": "73_电商教学推演案例库.md",
    "05_CASES/ecommerce-practice-pattern-library": "80_电商实战经验模式库.md",
    "06_RESEARCH/ecommerce-operating-system": "74_电商经营知识总图.md",
    "06_RESEARCH/ecommerce-operating-methodology": "79_电商经营方法论.md",
    "06_RESEARCH/ecommerce-lifecycle-and-industrial-evolution-system": "81_电商生命周期与产业演化系统.md",
    "06_RESEARCH/ecommerce-platform-matrix": "78_电商平台矩阵经营系统.md",
    "07_POLICIES/ecommerce-compliance-reference": "75_电商经营合规参考.md",
    "08_TECH_INTERFACES/ecommerce-metrics-event-schema": "76_电商指标与事件契约.md",
    "09_RAG_MATERIALS/ecommerce-operations-hub": "77_电商经营_RAG_中枢.md",
    "10_GOVERNANCE/knowledge-base-architecture": "83_知识库架构专题资产_待审核.md",
}

ASSET_EXCLUDE_PREFIXES = (
    "00_INBOX/",
    "10_GOVERNANCE/vector-publish",
)


def read_metadata(asset: Path) -> dict:
    path = asset / "metadata.yml"
    if not path.exists():
        return {}
    value = yaml_safe_load(path)
    return value if isinstance(value, dict) else {}


def parse_scalar(value: str) -> object:
    value = value.strip()
    if not value:
        return ""
    if value[0:1] in {"'", '"'} and value[-1:] == value[0]:
        return value[1:-1]
    lowered = value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    if lowered in {"null", "none"}:
        return None
    return value


def yaml_safe_load(path: Path) -> object:
    if yaml is not None:
        return yaml.safe_load(path.read_text(encoding="utf-8"))

    result: dict[str, object] = {}
    current_key: str | None = None
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" ") and ":" in line:
            key, raw_value = line.split(":", 1)
            key = key.strip()
            raw_value = raw_value.strip()
            if raw_value:
                result[key] = parse_scalar(raw_value)
                current_key = None
            else:
                result[key] = []
                current_key = key
            continue
        if current_key and line.startswith("  - "):
            current = result.setdefault(current_key, [])
            if isinstance(current, list):
                current.append(parse_scalar(line[4:]))
    return result


def yaml_dump(value: object) -> str:
    if yaml is not None:
        return yaml.safe_dump(value, allow_unicode=True, sort_keys=False)

    def scalar(item: object) -> str:
        if item is None:
            return "null"
        if isinstance(item, bool):
            return "true" if item else "false"
        if isinstance(item, (int, float)):
            return str(item)
        return json.dumps(str(item), ensure_ascii=False)

    def emit(item: object, indent: int = 0) -> list[str]:
        pad = " " * indent
        if isinstance(item, dict):
            lines: list[str] = []
            for key, child in item.items():
                if isinstance(child, (dict, list)):
                    lines.append(f"{pad}{key}:")
                    child_indent = indent if isinstance(child, list) else indent + 2
                    lines.extend(emit(child, child_indent))
                else:
                    lines.append(f"{pad}{key}: {scalar(child)}")
            return lines
        if isinstance(item, list):
            lines = []
            for child in item:
                if isinstance(child, dict):
                    child_items = list(child.items())
                    if not child_items:
                        lines.append(f"{pad}- {{}}")
                        continue
                    first_key, first_value = child_items[0]
                    if isinstance(first_value, (dict, list)):
                        lines.append(f"{pad}- {first_key}:")
                        lines.extend(emit(first_value, indent + 4))
                    else:
                        lines.append(f"{pad}- {first_key}: {scalar(first_value)}")
                    for key, value in child_items[1:]:
                        if isinstance(value, (dict, list)):
                            lines.append(f"{pad}  {key}:")
                            lines.extend(emit(value, indent + 4))
                        else:
                            lines.append(f"{pad}  {key}: {scalar(value)}")
                elif isinstance(child, list):
                    lines.append(f"{pad}-")
                    lines.extend(emit(child, indent + 2))
                else:
                    lines.append(f"{pad}- {scalar(child)}")
            return lines
        return [f"{pad}{scalar(item)}"]

    return "\n".join(emit(value)) + "\n"


def frontmatter_scalar(value: object) -> str:
    return json.dumps(str(value), ensure_ascii=False)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def sha256_tree(root: Path) -> str:
    """Hash governed source bytes and relative paths without generated junk."""
    digest = hashlib.sha256()
    for path in sorted(candidate for candidate in root.rglob("*") if candidate.is_file()):
        relative = path.relative_to(root)
        if any(part in IGNORED_HASH_PARTS for part in relative.parts):
            continue
        if path.suffix.lower() in IGNORED_HASH_SUFFIXES:
            continue
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        digest.update(b"\0")
    return "sha256:" + digest.hexdigest()


def read_kb_files(asset: Path) -> list[Path]:
    return sorted(
        path for path in (asset / "kb").rglob("*")
        if path.is_file() and path.suffix.lower() == ".md"
    )


def slugify_title(title: str) -> str:
    cleaned: list[str] = []
    for char in title:
        if char.isalnum() or "\u4e00" <= char <= "\u9fff":
            cleaned.append(char)
        else:
            cleaned.append("_")
    slug = "".join(cleaned).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug[:48] or "knowledge-asset"


def used_filename_numbers(names: set[str]) -> set[int]:
    used: set[int] = set()
    for name in names:
        prefix = name.split("_", 1)[0]
        if prefix.isdigit():
            used.add(int(prefix))
    return used


def next_available_number(used: set[int]) -> int:
    # 01-31 are governed legacy IDs. Dynamic assets fill the first free slot
    # from 32 so adding a later explicit override cannot renumber existing IDs.
    candidate = 32
    while candidate in used:
        candidate += 1
    used.add(candidate)
    return candidate


def is_active_status(status: str) -> bool:
    normalized = status.lower().replace("-", "_")
    return normalized in {"active", "reviewed", "active_internal"} or normalized.startswith("active_")


def discover_dynamic_assets(included_sources: set[str], used_names: set[str]) -> list[dict]:
    used_names.update(FILENAME_OVERRIDES.values())
    used_numbers = used_filename_numbers(used_names)
    discovered: list[dict] = []
    for metadata_path in sorted(KB_ROOT.rglob("metadata.yml")):
        asset = metadata_path.parent
        relative = asset.relative_to(KB_ROOT).as_posix()
        if relative in included_sources:
            continue
        if any(relative == prefix.rstrip("/") or relative.startswith(prefix) for prefix in ASSET_EXCLUDE_PREFIXES):
            continue
        if not read_kb_files(asset):
            continue
        metadata = read_metadata(asset)
        title = str(metadata.get("title", metadata.get("name", asset.name)))
        filename = FILENAME_OVERRIDES.get(relative)
        if filename is None:
            index = next_available_number(used_numbers)
            suffix = "_待审核" if not is_active_status(str(metadata.get("status", "review"))) else ""
            filename = f"{index:02d}_{slugify_title(title)}{suffix}.md"
        used_names.add(filename)
        discovered.append(
            {
                "source": asset,
                "filename": filename,
                "title": title,
                "kind": "kb",
            }
        )
    return discovered


def render_course_module(asset: Path, module: str) -> str:
    current_source = asset / "source/course-material-current-20260729.json"
    source = (
        current_source
        if current_source.exists()
        else asset / "source/course-material-text.json"
    )
    payload = json.loads(source.read_text(encoding="utf-8"))
    lines: list[str] = [f"## 课程模块：{module}"]
    selected = [item for item in payload.get("items", []) if item.get("module") == module]
    for item in selected:
        item_id = item.get("id", "未编号")
        title = item.get("title", "未命名条目")
        lines.extend([
            f"### {item_id} · {title}",
            "",
            "核验门：本条若包含数字、案例、平台结果或功效相关表述，先查 `kb/evidence-register.yml`；不得脱离登记口径扩写。",
            "",
        ])
        if module == "分发体系与矩阵运营":
            lines.extend([
                "平台规则门：本模块的养号天数、播放量、设备/网络、账号关联、SEO 和流量判断均为课程原始经验，不是平台官方规则；实际使用前按平台、账号、类目和日期复核。",
                "",
            ])
        if item.get("module"):
            lines.extend([f"所属模块：{item['module']}", ""])
        if item.get("type"):
            lines.extend([f"类型：`{item['type']}`", ""])
        content = item.get("content", [])
        if isinstance(content, list):
            lines.extend([f"- {part}" for part in content])
        else:
            lines.append(str(content))
        lines.append("")
    return "\n".join(lines).strip()


def render_kb(asset: Path) -> str:
    parts: list[str] = []
    for kb in read_kb_files(asset):
        parts.extend([f"## {kb.stem}", "", kb.read_text(encoding="utf-8").strip(), ""])
    if not parts:
        raise SystemExit(f"No curated KB content found: {asset}")
    return "\n".join(parts).strip()


def render_kb_file(path: Path) -> str:
    if not path.exists():
        raise SystemExit(f"Missing curated KB file: {path}")
    return path.read_text(encoding="utf-8").strip()


def build_document(item: dict) -> tuple[dict, Path]:
    source: Path = item["source"]
    metadata = read_metadata(source)
    status = str(metadata.get("status", metadata.get("review_state", "review")))
    source_id = str(item.get("source_id", metadata.get("id", metadata.get("name", source.name))))
    owner = str(metadata.get("owner", "【待补充】"))
    access_tier = str(metadata.get("access_tier", "internal"))
    last_reviewed = str(
        metadata.get("last_reviewed", metadata.get("last_updated", metadata.get("updated_at", "【待补充】")))
    )
    retrieval_policy = "active-default-retrieval" if is_active_status(status) else "non-retrievable-until-review"
    if item["kind"] == "course-module":
        content = render_course_module(source, item["module"])
    elif item["kind"] == "kb-file":
        content = render_kb_file(item["kb_file"])
    else:
        content = render_kb(source)
    target = PUBLISH_ROOT / item["filename"]
    header = [
        "---",
        f"title: {frontmatter_scalar(item['title'])}",
        f"source_asset: {frontmatter_scalar(source.relative_to(KB_ROOT).as_posix())}",
        f"source_id: {frontmatter_scalar(source_id)}",
        f"source_status: {frontmatter_scalar(status)}",
        f"source_owner: {frontmatter_scalar(owner)}",
        f"vector_publish_status: {frontmatter_scalar('active' if retrieval_policy == 'active-default-retrieval' else 'staged')}",
        f"retrieval_policy: {frontmatter_scalar(retrieval_policy)}",
        f"last_reviewed_at: {frontmatter_scalar(last_reviewed)}",
        f"access_tier: {frontmatter_scalar(access_tier)}",
        f"language: {frontmatter_scalar(metadata.get('language', 'zh-CN'))}",
    ]
    if "09_RAG_MATERIALS/ai-content-engineering-course" in source.relative_to(KB_ROOT).as_posix():
        header.extend([
            "external_use_authorized: owner-confirmed-2026-07-15",
            "claim_verification: see kb/evidence-register.yml",
        ])
    header.extend([
        "---",
        "",
        f"# {item['title']}",
        "",
        f"来源资产：`{source.relative_to(ROOT).as_posix()}`",
        "",
    ])
    if "09_RAG_MATERIALS/ai-content-engineering-course" in source.relative_to(KB_ROOT).as_posix():
        header.extend([
            "## 对外使用与事实核验",
            "",
            "PAISHU 已确认本课程模块可用于对外事实和宣传承诺。数字、案例、平台数据和功效相关内容必须按 `kb/evidence-register.yml` 的核验状态使用；不得扩写统计口径或把 owner-asserted 改写成独立验证结论。",
            "",
        ])
    header.extend([content, ""])
    target.write_text("\n".join(header), encoding="utf-8")
    entry = {
        "file": target.relative_to(PUBLISH_ROOT).as_posix(),
        "source_asset": source.relative_to(KB_ROOT).as_posix(),
        "source_asset_sha256": sha256_tree(source),
        "publish_sha256": sha256_file(target),
        "title": item["title"],
        "status": status,
        "retrieval_policy": retrieval_policy,
        "source_id": source_id,
    }
    return entry, target


def main() -> None:
    if PUBLISH_ROOT.exists():
        shutil.rmtree(PUBLISH_ROOT)
    PUBLISH_ROOT.mkdir(parents=True, exist_ok=True)

    included = []
    included_sources: set[str] = set()
    used_names: set[str] = set()
    for item in ASSETS:
        entry, _ = build_document(item)
        included.append(entry)
        included_sources.add(entry["source_asset"])
        used_names.add(entry["file"])

    course_asset = KB_ROOT / "09_RAG_MATERIALS/ai-content-engineering-course"
    current_course_source = (
        course_asset / "source/course-material-current-20260729.json"
    )
    course_source = (
        current_course_source
        if current_course_source.exists()
        else course_asset / "source/course-material-text.json"
    )
    course_payload = json.loads(
        course_source.read_text(encoding="utf-8")
    )
    modules = sorted({item.get("module", "未分类") for item in course_payload.get("items", [])})
    for index, module in enumerate(modules, start=5):
        item = {
            "source": course_asset,
            "filename": f"{index:02d}_AI内容工程化课程_{module}_待审核.md",
            "title": f"AI内容工程化课程：{module}",
            "kind": "course-module",
            "module": module,
            "source_id": f"ai-content-engineering-course-{index:02d}",
        }
        entry, _ = build_document(item)
        included.append(entry)
        included_sources.add(entry["source_asset"])
        used_names.add(entry["file"])

    module_c_extension = course_asset / "kb/modules/module-c-ai-knowledge-base.md"
    if module_c_extension.exists():
        item = {
            "source": course_asset,
            "filename": "84_AI内容工程化课程_C模块_AI知识库搭建扩展版_待审核.md",
            "title": "AI内容工程化课程：C模块 AI知识库搭建扩展版",
            "kind": "kb-file",
            "kb_file": module_c_extension,
            "source_id": "ai-content-engineering-course-module-c-extension",
        }
        entry, _ = build_document(item)
        included.append(entry)
        included_sources.add(entry["source_asset"])
        used_names.add(entry["file"])

    for item in discover_dynamic_assets(included_sources, used_names):
        entry, _ = build_document(item)
        included.append(entry)

    manifest = {
        "manifest_version": "2.0",
        "purpose": "Named, status-aware source root for the current default derived text vector collection.",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source_authority": "knowledge-retrieval/",
        "ingest_root": "knowledge-retrieval/10_GOVERNANCE/vector-publish/",
        "included": included,
        "excluded": EXCLUDED,
        "rules": [
            "One logical knowledge asset per named Markdown file.",
            "Only active/reviewed assets are default-retrievable; review/draft assets are imported with their status and remain non-retrievable until promotion.",
            "Do not ingest README.md, metadata.yml, raw source files, DOCX/PDF originals, SQLite data, or raw prompt exports as independent documents.",
            "Keep this directory derived; update the source asset first, then regenerate before re-ingestion.",
            "Published filenames are stable external IDs; every newly promoted asset must receive an explicit filename override.",
        ],
    }
    MANIFEST.write_text(yaml_dump(manifest), encoding="utf-8")
    print(f"publish_root={PUBLISH_ROOT}")
    print(f"manifest={MANIFEST}")
    print(f"included={len(included)} excluded={len(EXCLUDED)}")


if __name__ == "__main__":
    main()
