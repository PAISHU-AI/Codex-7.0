#!/usr/bin/env python3
from __future__ import annotations

import datetime as dt
import difflib
import hashlib
import html.parser
import json
import os
import re
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
LIVE_MEM = Path("/Users/hinchamtsang/.codex/memories")
PORTABLE_MEM = ROOT / "portable-runtime/.codex/memories"
LIVE_AGENT = Path("/Users/hinchamtsang/.agents/skills/agently-mail")
PORTABLE_AGENT = ROOT / "portable-runtime/.agents/skills/agently-mail"
OUT = ROOT / "output/pdf/codex-x-twitter-playbook-20260731"
TMP = ROOT / "tmp"
AUDIT = TMP / "global-audit-20260731.json"
REPORT = TMP / "global-audit-drift-report-20260731.md"
STATUS = TMP / "left-codex-status.md"


def now() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S %z")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stat_line(path: Path) -> str:
    if not path.exists():
        return "missing"
    st = path.stat()
    mtime = dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    return f"mtime={mtime}; size={st.st_size}"


def diff_summary(left: Path, right: Path, *, max_lines: int = 16) -> tuple[int, str]:
    try:
        a = left.read_text(encoding="utf-8", errors="replace").splitlines()
        b = right.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        return 0, f"diff unavailable: {exc}"
    diff = list(difflib.unified_diff(a, b, fromfile=str(left), tofile=str(right), lineterm=""))
    changes = [line for line in diff if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))]
    sample = "\n".join(changes[:max_lines])
    return len(changes), sample or "content differs but no textual changed-line sample"


def parse_only(entry: str) -> tuple[str, Path, Path | None, Path | None]:
    prefix = "Only in "
    base, name = entry[len(prefix):].split(": ", 1)
    base_path = Path(base)
    one = base_path / name
    if str(base_path).startswith(str(LIVE_MEM)):
        rel = one.relative_to(LIVE_MEM)
        return "[LIVE-NEW-未晋升]", rel, one, PORTABLE_MEM / rel
    rel = one.relative_to(PORTABLE_MEM)
    return "[PORTABLE-ONLY-未镜像]", rel, LIVE_MEM / rel, one


def parse_files(entry: str) -> tuple[Path, Path, Path]:
    match = re.match(r"Files (.+) and (.+) differ$", entry)
    if not match:
        raise ValueError(f"unparsed differ entry: {entry}")
    live = Path(match.group(1))
    portable = Path(match.group(2))
    rel = live.relative_to(LIVE_MEM)
    return rel, live, portable


class SourceParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_td = False
        self.current: list[str] = []
        self.row: list[str] = []
        self.rows: list[list[str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "td":
            self.in_td = True
            self.current = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "td" and self.in_td:
            self.row.append(" ".join("".join(self.current).split()))
            self.in_td = False
        if tag == "tr" and self.row:
            if len(self.row) == 5 and self.row[0].startswith("S"):
                self.rows.append(self.row)
            self.row = []

    def handle_data(self, data: str) -> None:
        if self.in_td:
            self.current.append(data)


def write_research_and_outline() -> None:
    html_path = OUT / "codex-x-twitter-playbook-20260731.html"
    contract_path = OUT / "codex-x-twitter-playbook-20260731.contract.json"
    html_text = html_path.read_text(encoding="utf-8")
    parser = SourceParser()
    parser.feed(html_text)
    rows = parser.rows
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    pages = contract["pages"]
    research = [
        "# Codex X/Twitter 玩法报告素材笔记",
        "",
        "交付后补录。`pdftotext` 与常见 Python PDF 解析库在当前环境不可用；本笔记基于同目录交付物合同声明的已验证 PDF 打印源 HTML 反编，未新增 PDF/HTML 中不存在的来源。",
        "",
        f"- 生成时间：{now()}",
        f"- PDF：{OUT / 'codex-x-twitter-playbook-20260731.pdf'}",
        f"- 已验证打印源 HTML：{html_path}",
        f"- 来源条目数：{len(rows)}",
        "",
        "## 素材清单",
        "",
    ]
    for row in rows:
        source_id, source_type, title, use, url = row
        research.extend([
            f"### {source_id} - {title}",
            "",
            f"- 类型：{source_type}",
            "- 日期：PDF/HTML 未单列该来源发布日期；本报告生成日期为 2026-07-31。",
            f"- URL：{url}",
            f"- 要点：{use}",
            "",
        ])
    (OUT / "research-notes.md").write_text("\n".join(research), encoding="utf-8")

    outline = [
        "# Codex X/Twitter 玩法报告大纲",
        "",
        "交付后补录。以下结构按已交付 PDF 的 12 页页面合同和已验证 HTML 打印源整理，未新增正文外章节。",
        "",
    ]
    for page in pages:
        outline.append(f"- P{page['page_id']} `{page['archetype']}`：{page['title_text']}")
    outline.extend([
        "",
        "## 玩法结构",
        "",
        "- 玩法一：把 Codex 当任务队列，而不是一次性问答框。",
        "- 玩法二：多 Agent 并行的关键不是更多模型，而是 worktree 隔离。",
        "- 玩法三：Skill 和 Automation 是 Codex 的复用层。",
        "- 玩法四：Harness Engineering 是高阶玩法的底座。",
        "- 玩法五：Codex CLI 不是低配，它适合变成可见工位。",
        "",
        "## 来源页",
        "",
        "- P11：官方与核心社区来源 S01-S10。",
        "- P12：社区工具与补充信号 S11-S17。",
    ])
    (OUT / "outline.md").write_text("\n".join(outline), encoding="utf-8")


def write_report_and_status() -> None:
    data = json.loads(AUDIT.read_text(encoding="utf-8"))
    diffs = data["diffs"]
    lines = [
        "# 全局审查诊断漂移报告 20260731",
        "",
        f"- 生成时间：{now()}",
        f"- 审计 JSON：{AUDIT}",
        f"- 审计结果：ok={data.get('ok')}",
        f"- Codex skills：{len(diffs['codex_skills'])} drift",
        f"- Codex memories：{len(diffs['codex_memories'])} drift",
        f"- Custom agents：{len(diffs['custom_agents'])} drift",
        f"- Agent skills：{len(diffs['agent_skills'])} drift",
        "",
        "## Codex Memories 漂移分类",
        "",
    ]
    live_new: list[str] = []
    portable_only: list[str] = []
    differ: list[str] = []
    for entry in diffs["codex_memories"]:
        if entry.startswith("Only in "):
            tag, rel, live, portable = parse_only(entry)
            row = f"- {tag} `{rel}` | live: {stat_line(live)} | portable: {stat_line(portable)}"
            lines.append(row)
            (live_new if tag.startswith("[LIVE") else portable_only).append(str(rel))
        else:
            rel, live, portable = parse_files(entry)
            count, sample = diff_summary(live, portable, max_lines=14)
            lines.append(f"- [DIFFER-待裁定] `{rel}` | live: {stat_line(live)} | portable: {stat_line(portable)} | diff_changed_lines={count}")
            if rel.name in {"MEMORY.md", "memory_summary.md", "raw_memories.md"}:
                lines.append("")
                lines.append("  核心索引 diff 摘要：")
                for sample_line in sample.splitlines():
                    lines.append(f"  `{sample_line}`")
                lines.append("")
            differ.append(str(rel))
    lines.extend([
        "",
        "## Agent Skills 漂移",
        "",
    ])
    for entry in diffs["agent_skills"]:
        lines.append(f"- {entry}")
    lines.append("")
    lines.append("Portable `agently-mail` 文件清单与 SHA-256：")
    for path in sorted(PORTABLE_AGENT.rglob("*")):
        if path.is_file():
            rel = path.relative_to(PORTABLE_AGENT)
            lines.append(f"- `{rel}` sha256={sha256(path)} | {stat_line(path)}")
    lines.append("")
    lines.append("Live `agently-mail` 基线：")
    for rel in [Path("SKILL.md"), Path("agents/openai.yaml"), Path("references/setup-and-auth.md")]:
        path = LIVE_AGENT / rel
        value = f"sha256={sha256(path)}" if path.exists() else "missing"
        lines.append(f"- `{rel}` {value} | {stat_line(path)}")
    lines.extend([
        "",
        "## 修复计划 v1",
        "",
        "### 桶A：agent_skills Portable -> Live 补齐",
        "",
        "- 动作：用 Portable `agently-mail` 三文件补齐 Live：覆盖 `SKILL.md`，新建 `agents/openai.yaml`、`references/setup-and-auth.md`。",
        "- 方向：Portable -> Live。",
        f"- 目标路径：{LIVE_AGENT}",
        "- 所需授权：A2 Live 写入 + 平台文件权限；Kimi v4 已记录用户对桶 A 的 A2 授权，执行前仍须通过冻结哈希 preflight。",
        "- 风险：低；但只限三文件，不触碰 memories、Portable、Current 或其他 Live 文件。",
        "",
        "### 桶B：Live-only 新记忆 -> 审阅晋升候选",
        "",
        "- 动作：逐条按 freshness/supersession 标准审阅 Live-only 文件，候选分类为建议晋升、建议仅保留 Live、需人工裁定。",
        "- 方向：Live evidence -> Portable candidate，不直接写入。",
        "- 所需授权：后续 A2 exact plan；本轮不执行。",
        "- 风险：高；Live-only 包含近期运行产物，禁止用 Portable 覆盖。",
    ])
    for item in live_new:
        lines.append(f"- 候选：`{item}` -> 需人工裁定")
    lines.extend([
        "",
        "### 桶C：Portable-only 残留 -> 镜像或 superseded 裁定",
        "",
        "- 动作：逐条判断是否应镜像到 Live，或标记为已 superseded。",
        "- 方向：Portable evidence -> Live mirror candidate，不直接写入。",
        "- 所需授权：后续 A2 exact plan；本轮不执行。",
        "- 风险：中；旧 rollout 可能已被新索引吸收。",
    ])
    for item in portable_only:
        lines.append(f"- 候选：`{item}` -> 需人工裁定")
    lines.extend([
        "",
        "### 桶D：DIFFER 核心索引与同名文件 -> 合并策略",
        "",
        "- 动作：逐文件做 diff 级合并，核心索引 `MEMORY.md`、`memory_summary.md`、`raw_memories.md` 需先生成候选 union，再验证引用与 supersession。",
        "- 方向：不允许整体覆盖；只允许经审阅的 union candidate。",
        "- 所需授权：后续 A2 exact plan；本轮不执行。",
        "- 风险：高；错误合并会污染长期记忆 authority。",
    ])
    for item in differ:
        lines.append(f"- 候选：`{item}` -> DIFFER-待裁定")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    status = [
        "# 左侧栏 Codex 状态",
        "",
        f"{now()} | 全局审查诊断修复 | Phase 0-2 已完成，桶 A 待 preflight/执行 | 阻塞点：桶 A 需要平台文件权限写 Live；桶 B-D 只出计划",
        "",
        "## Pending 提案审阅",
        "",
        "- `memory_staging/post-delivery/20260731-014212-957019-右侧栏-Codex-实验回退.md`：接受为待编译候选。理由：提案记录实验回退、验证和既有 drift 边界；`Mutation Authority=false`，本轮不做 promotion。",
        "- `memory_staging/post-delivery/20260731-023802-702749-X-Twitter-Codex-玩法-PDF-报告.md`：接受为待编译候选。理由：提案记录 PDF/HTML/QA 交付与验证；`Mutation Authority=false`，本轮不做 promotion。",
        "",
        "## Phase 进度",
        "",
        "- Phase 0：状态文件已创建；PDF research-notes/outline 已按已验证打印源 HTML 补录；两份 pending 提案已审阅。",
        "- Phase 1：`tmp/global-audit-20260731.json` 已落盘；漂移分类报告已生成。",
        "- Phase 2：修复计划 v1 已写入漂移报告；桶 B/C/D 等后续授权。",
        "",
        "## Drift 摘要",
        "",
        f"- codex_memories：{len(diffs['codex_memories'])} 条，Live-new={len(live_new)}，Portable-only={len(portable_only)}，Differ={len(differ)}。",
        f"- agent_skills：{len(diffs['agent_skills'])} 条，集中在 Live `agently-mail` 缺失/漂移。",
    ]
    STATUS.write_text("\n".join(status) + "\n", encoding="utf-8")


def main() -> None:
    write_research_and_outline()
    write_report_and_status()


if __name__ == "__main__":
    main()
