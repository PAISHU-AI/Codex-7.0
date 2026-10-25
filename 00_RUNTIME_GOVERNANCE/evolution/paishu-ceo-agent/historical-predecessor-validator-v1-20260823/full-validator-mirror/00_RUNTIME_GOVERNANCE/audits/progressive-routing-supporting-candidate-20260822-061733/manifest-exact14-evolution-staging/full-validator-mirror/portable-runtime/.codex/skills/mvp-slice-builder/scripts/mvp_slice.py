#!/usr/bin/env python3
"""Build a safe, normalized MVP slice packet from a local source file."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any
from xml.etree import ElementTree as ET


MAX_SOURCE_BYTES = 5 * 1024 * 1024
MAX_ZIP_ENTRIES = 100
MAX_SELECTED_ENTRIES = 20
MAX_MEMBER_BYTES = 1024 * 1024
MAX_ZIP_TEXT_BYTES = 4 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml"}
CHINESE_RE = re.compile(r"[\u4e00-\u9fff]")
SECRET_PATTERNS = [
    re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|refresh[_-]?token|token|secret|password|authorization)\b\s*[:=]\s*[^\s,;]+"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{12,}"),
    re.compile(r"-----BEGIN [^-]*PRIVATE KEY-----.*?-----END [^-]*PRIVATE KEY-----", re.S),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--mode", choices=["frame", "slice", "build", "red-blue", "refresh"], default="slice")
    parser.add_argument("--format", choices=["json", "md"], default="json")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--force", action="store_true", help="Allow replacing an existing output file.")
    return parser.parse_args()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def redact(text: str) -> tuple[str, int]:
    count = 0
    for pattern in SECRET_PATTERNS:
        text, hits = pattern.subn(lambda match: f"{match.group(1)}=[REDACTED]" if match.lastindex else "[REDACTED]", text)
        count += hits
    return text, count


def redact_mapping(value: Any) -> tuple[Any, int]:
    if isinstance(value, dict):
        output: dict[str, Any] = {}
        count = 0
        for key, item in value.items():
            if re.search(r"(?i)(api[_-]?key|access[_-]?token|refresh[_-]?token|token|secret|password|authorization)", str(key)):
                output[str(key)] = "[REDACTED]"
                count += 1
            else:
                output[str(key)], hits = redact_mapping(item)
                count += hits
        return output, count
    if isinstance(value, list):
        output = []
        count = 0
        for item in value:
            clean, hits = redact_mapping(item)
            output.append(clean)
            count += hits
        return output, count
    if isinstance(value, str):
        return redact(value)
    return value, 0


def safe_member(info: zipfile.ZipInfo) -> None:
    path = PurePosixPath(info.filename)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"unsafe ZIP member path: {info.filename}")
    if info.flag_bits & 0x1:
        raise ValueError(f"encrypted ZIP member is not supported: {info.filename}")
    if info.file_size > MAX_MEMBER_BYTES:
        raise ValueError(f"ZIP member exceeds 1 MiB: {info.filename}")
    if info.file_size and info.compress_size == 0:
        raise ValueError(f"invalid ZIP compression metadata: {info.filename}")
    if info.compress_size and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
        raise ValueError(f"ZIP member compression ratio exceeds 100:1: {info.filename}")


def read_zip_text(path: Path) -> str:
    chunks: list[str] = []
    total = 0
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if len(infos) > MAX_ZIP_ENTRIES:
            raise ValueError(f"ZIP has more than {MAX_ZIP_ENTRIES} entries")
        selected = [
            info for info in infos
            if not info.is_dir() and Path(info.filename).suffix.lower() in TEXT_SUFFIXES
        ]
        for info in selected[:MAX_SELECTED_ENTRIES]:
            safe_member(info)
            total += info.file_size
            if total > MAX_ZIP_TEXT_BYTES:
                raise ValueError("selected ZIP text exceeds 4 MiB")
            content = archive.read(info).decode("utf-8", errors="replace")
            chunks.append(f"# Source member: {info.filename}\n{content}")
    return "\n\n".join(chunks)


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        try:
            info = archive.getinfo("word/document.xml")
        except KeyError as exc:
            raise ValueError("DOCX is missing word/document.xml") from exc
        safe_member(info)
        xml = archive.read(info)
    root = ET.fromstring(xml)
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs = []
    for paragraph in root.findall(".//w:p", namespace):
        text = "".join(node.text or "" for node in paragraph.findall(".//w:t", namespace)).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs)


def read_source(path: Path) -> tuple[str, dict[str, Any], dict[str, Any] | None]:
    if not path.is_file():
        raise ValueError(f"source file does not exist: {path}")
    data = path.read_bytes()
    if len(data) > MAX_SOURCE_BYTES:
        raise ValueError("source file exceeds 5 MiB")
    suffix = path.suffix.lower()
    mapping: dict[str, Any] | None = None
    if suffix == ".docx":
        text = read_docx(path)
        source_type = "docx"
    elif suffix in {".zip", ".skill"}:
        text = read_zip_text(path)
        source_type = suffix.lstrip(".")
    else:
        text = data.decode("utf-8", errors="replace")
        source_type = suffix.lstrip(".") or "text"
    if suffix == ".json":
        loaded = json.loads(text)
        if not isinstance(loaded, dict):
            raise ValueError("JSON source must be an object")
        mapping, redactions = redact_mapping(loaded)
        clean = json.dumps(mapping, ensure_ascii=False)
    else:
        clean, redactions = redact(text)
    source = {
        "name": path.name,
        "sha256": sha256_bytes(data),
        "type": source_type,
        "redactions": redactions,
    }
    return clean, source, mapping


def clean_line(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip(" \t-*#")


def lines(text: str) -> list[str]:
    return [clean_line(line) for line in text.splitlines() if clean_line(line)]


def labeled(source_lines: list[str], labels: list[str]) -> str:
    pattern = re.compile(rf"^(?:{'|'.join(re.escape(label) for label in labels)})\s*[:：-]\s*(.+)$", re.I)
    for line in source_lines:
        match = pattern.match(line)
        if match:
            return match.group(1).strip()
    return ""


def first_matching(source_lines: list[str], keywords: list[str], reject: list[str] | None = None) -> str:
    for line in source_lines:
        lower = line.lower()
        if any(word.lower() in lower for word in keywords) and not any(word.lower() in lower for word in (reject or [])):
            return line
    return ""


def extract_scope(source_lines: list[str]) -> list[str]:
    start = None
    for index, line in enumerate(source_lines):
        if re.match(r"^(m0|now|现在做|本期|第一阶段)\b", line, re.I):
            start = index + 1
            break
    if start is None:
        return []
    scope: list[str] = []
    for line in source_lines[start:]:
        if re.match(r"^(m[1-9]|next|later|下一步|以后|风险|risk)\b", line, re.I):
            break
        if any(marker in line.lower() for marker in ("风险", "risk", "失败", "无法")):
            continue
        scope.append(line)
        if len(scope) == 5:
            break
    return scope


def ensure_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [item.strip() for item in re.split(r"\n|;|；", value) if item.strip()]
    return [str(value).strip()]


def mapping_value(mapping: dict[str, Any], keys: list[str]) -> Any:
    for key in keys:
        if mapping.get(key) not in (None, "", []):
            return mapping[key]
    return None


def detect_risk(text: str, integrations: list[str], mode: str) -> str:
    lower = text.lower()
    r2 = ["customer data", "客户数据", "个人信息", "pii", "payment", "付款", "金额", "审批", "人工确认", "写入 crm", "webhook", "自动发送", "生产", "tenant", "租户"]
    r1 = ["api", "shared demo", "公开", "外部接口", "第三方", "crm", "部署"]
    if mode == "red-blue" or any(marker in lower for marker in r2):
        return "R2"
    if integrations or any(marker in lower for marker in r1):
        return "R1"
    return "R0"


def build_brief(text: str, mapping: dict[str, Any] | None) -> tuple[dict[str, Any], list[str]]:
    source_lines = lines(text)
    zh = bool(CHINESE_RE.search(text))
    data = mapping or {}
    title = mapping_value(data, ["project_name", "name", "title", "项目名"]) or next((line for line in source_lines if len(line) <= 80), "Untitled MVP")
    target = mapping_value(data, ["target_user", "user", "用户", "目标用户"]) or labeled(source_lines, ["目标用户", "用户", "target user", "user"])
    job = mapping_value(data, ["job_to_be_done", "job", "goal", "核心闭环", "目标"]) or labeled(source_lines, ["核心闭环", "目标", "job to be done", "job"])
    trigger = mapping_value(data, ["trigger_or_pain", "pain", "痛点", "触发点"]) or labeled(source_lines, ["痛点", "触发点", "pain", "trigger"])
    metric = mapping_value(data, ["proof_of_value", "success_metric", "metric", "价值证明"]) or labeled(source_lines, ["价值证明", "成功标准", "success metric", "metric"])
    if not metric:
        metric = first_matching(source_lines, ["成功率", "准确率", "转化率", "延迟", "%", "秒"], ["失败", "无法", "风险"])
    risks = ensure_list(mapping_value(data, ["main_risks", "risks", "风险"]))
    if not risks:
        risks = [line for line in source_lines if re.search(r"风险|失败|无法|timeout|duplicate|泄露", line, re.I)][:5]
    now = ensure_list(mapping_value(data, ["build_scope_now", "scope_now", "now"])) or extract_scope(source_lines)
    integrations = ensure_list(mapping_value(data, ["integrations", "integration", "集成"]))
    if not integrations:
        candidates = ["api", "crm", "webhook", "slack", "feishu", "飞书", "企微", "wecom", "notion"]
        integrations = [candidate for candidate in candidates if candidate.lower() in text.lower()]
    assumptions = []
    if not target:
        assumptions.append("目标用户未明确" if zh else "target user was not explicit")
    if not job:
        assumptions.append("待完成的工作未明确" if zh else "job to be done was not explicit")
    if not metric:
        assumptions.append("价值证明指标待定义" if zh else "proof-of-value metric needs definition")
    brief = {
        "project_name": str(title),
        "target_user": str(target or ("待补充" if zh else "not specified")),
        "job_to_be_done": str(job or ("待补充" if zh else "not specified")),
        "trigger_or_pain": str(trigger or ("待补充" if zh else "not specified")),
        "magic_moment": str(mapping_value(data, ["magic_moment", "visible_result"]) or metric or ("待补充" if zh else "not specified")),
        "proof_of_value": str(metric or ("待补充" if zh else "not specified")),
        "delivery_surface": str(mapping_value(data, ["delivery_surface", "surface"]) or ("根据最高风险假设选择" if zh else "to be selected from the riskiest hypothesis")),
        "integrations": integrations,
        "constraints": ensure_list(mapping_value(data, ["constraints", "non_negotiables", "不可妥协"])),
        "main_risks": risks,
    }
    brief["_scope_now"] = now
    return brief, assumptions


def eval_case(case_id: str, scenario: str, expected: str, evidence: str) -> dict[str, str]:
    return {"id": case_id, "scenario": scenario, "expected": expected, "evidence": evidence}


def build_packet(text: str, source: dict[str, Any], mapping: dict[str, Any] | None, mode: str) -> dict[str, Any]:
    brief, assumptions = build_brief(text, mapping)
    zh = bool(CHINESE_RE.search(text))
    now = brief.pop("_scope_now")
    risk_tier = detect_risk(text, brief["integrations"], mode)
    metric = brief["proof_of_value"]
    job = brief["job_to_be_done"]
    risks = brief["main_risks"]
    success = [eval_case("success-001", f"目标用户完成：{job}" if zh else f"Target user completes: {job}", f"可观察结果达到：{metric}" if zh else f"Observable result meets: {metric}", "运行结果或用户可见产物" if zh else "run result or user-observable artifact")]
    failure = [eval_case("failure-001", risks[0] if risks else ("核心动作失败或产生假成功" if zh else "core action fails or produces false success"), "失败可见且有边界，不得宣告成功" if zh else "Failure is visible, bounded, and does not claim success", "错误状态与受保护状态未改变" if zh else "error state and unchanged protected state")]
    edge = [eval_case("edge-001", "输入残缺、重复或格式错误" if zh else "input is partial, duplicated, or malformed", "拒绝、追问或输出有边界，且不产生重复副作用" if zh else "System rejects, asks, or produces bounded output without duplicate effects", "校验结果与副作用次数" if zh else "validation result and side-effect count")]
    protected = (["不得制造假成功", "不得暴露凭证", "不得产生未经批准的外部副作用"] if zh else ["no fabricated success", "no exposed credentials", "no unapproved external side effect"])
    if risk_tier == "R2":
        protected += (["强制鉴权授权", "保持幂等", "具备审计证据", "定义回滚路径"] if zh else ["authorization enforced", "idempotency preserved", "audit evidence present", "rollback path defined"])
    surface = brief["delivery_surface"]
    if surface in {"根据最高风险假设选择", "to be selected from the riskiest hypothesis"}:
        if zh:
            surface = "红蓝对抗矩阵 + 本地桩" if risk_tier == "R2" else "小型交互原型"
        else:
            surface = "red-blue matrix + local stub" if risk_tier == "R2" else "small interactive scaffold"
    packet: dict[str, Any] = {
        "schema_version": "1.0",
        "source": source,
        "mode": mode,
        "risk_tier": risk_tier,
        "brief": brief,
        "assumptions": assumptions,
        "slice": {
            "surface": surface,
            "entry": "一个明确的用户动作或事件" if zh else "one explicit user action or event",
            "core_action": job,
            "visible_result": brief["magic_moment"],
            "not_now": (["平台化", "广泛渠道覆盖", "证据出现前的规模优化"] if zh else ["platformization", "broad channel coverage", "scale optimization before evidence"]),
        },
        "evals": {"success": success, "failure": failure, "edge": edge, "protected_constraints": protected},
        "scope": {
            "now": now or (["实现一条可证明产品假设的端到端路径"] if zh else ["implement one end-to-end path that proves the thesis"]),
            "next": (["首次运行后修复影响最大的失败评测"] if zh else ["fix the highest-impact failed eval after the first run"]),
            "later": (["获得可重复证据后再扩展广度或规模"] if zh else ["expand breadth or scale only after repeatable evidence"]),
            "not_now": (["通用平台抽象", "未经需求证明的多渠道支持"] if zh else ["generic platform abstractions", "unrequested multi-channel support"]),
        },
        "red_blue": None,
        "decision": {
            "status": "待审查" if zh and mode != "build" else ("待实现" if zh else ("ready_for_review" if mode != "build" else "ready_for_implementation")),
            "next_48_hours": (["审查抽取假设", "运行已声明评测", "决定迭代、转向、停止或进入生产交付"] if zh else ["review extracted assumptions", "run the declared evals", "decide iterate, pivot, stop, or production handoff"]),
        },
    }
    if risk_tier == "R2":
        packet["red_blue"] = {
            "attack_paths": risks or (["假成功跨越信任边界"] if zh else ["false success crosses the trust boundary"]),
            "controls": (["鉴权与审批", "幂等键与 trace ID", "审计回执与 ack 分离"] if zh else ["authorization and approval", "idempotency and trace IDs", "audit receipt separate from ack"]),
            "containment": (["不确定时保持状态不前移", "有界重试或人工复核队列", "熔断开关"] if zh else ["hold state on uncertainty", "bounded retry or review queue", "kill switch"]),
            "rollback": (["使用可追溯证据恢复到最近可信状态"] if zh else ["restore last known-good state with traceable evidence"]),
        }
    return packet


def markdown(packet: dict[str, Any]) -> str:
    brief = packet["brief"]
    slice_data = packet["slice"]
    out = [
        f"# {brief['project_name']} - MVP slice",
        "",
        "## One-line thesis",
        f"For {brief['target_user']}, build the smallest path for {brief['job_to_be_done']} and judge it by {brief['proof_of_value']}.",
        "",
        "## Normalized brief",
        f"- Risk tier: {packet['risk_tier']}",
        f"- Trigger/pain: {brief['trigger_or_pain']}",
        f"- Magic moment: {brief['magic_moment']}",
        f"- Surface: {slice_data['surface']}",
        "",
        "## Mainline MVP slice",
        f"- Entry: {slice_data['entry']}",
        f"- Core action: {slice_data['core_action']}",
        f"- Visible result: {slice_data['visible_result']}",
        "",
        "## Eval suite",
    ]
    for group in ("success", "failure", "edge"):
        out.append(f"### {group}")
        out.extend(f"- {case['id']}: {case['scenario']} -> {case['expected']}" for case in packet["evals"][group])
    out += ["", "## Now / next / later / not now"]
    for bucket in ("now", "next", "later", "not_now"):
        out.append(f"### {bucket}")
        out.extend(f"- {item}" for item in packet["scope"][bucket])
    if packet["red_blue"]:
        out += ["", "## Red-blue controls"]
        for key, items in packet["red_blue"].items():
            out.append(f"### {key}")
            out.extend(f"- {item}" for item in items)
    return "\n".join(out).strip() + "\n"


def write_output(path: Path | None, content: str, force: bool) -> None:
    if path is None:
        print(content, end="" if content.endswith("\n") else "\n")
        return
    if path.exists() and not force:
        raise ValueError(f"output exists; pass --force to replace: {path}")
    if not path.parent.exists():
        raise ValueError(f"output parent does not exist: {path.parent}")
    path.write_text(content, encoding="utf-8")


def main() -> int:
    args = parse_args()
    try:
        text, source, mapping = read_source(args.source)
        packet = build_packet(text, source, mapping, args.mode)
        content = json.dumps(packet, ensure_ascii=False, indent=2) + "\n" if args.format == "json" else markdown(packet)
        write_output(args.output, content, args.force)
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
