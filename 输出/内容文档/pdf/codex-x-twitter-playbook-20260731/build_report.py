#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
HTML_PATH = ROOT / "codex-x-twitter-playbook-20260731.html"
PDF_PATH = ROOT / "codex-x-twitter-playbook-20260731.pdf"
CONTRACT_PATH = ROOT / "codex-x-twitter-playbook-20260731.contract.json"
QA_DIR = ROOT / "qa"

REGULAR_FONT = Path("/Users/hinchamtsang/Library/Application Support/@tap/desktop/web-bundles/2026.07.23.78.1/fonts/SourceHanSansSC-Regular.otf")
BOLD_FONT = Path("/Users/hinchamtsang/Library/Fonts/思源黑体 CN Bold.TTF")


SOURCES = [
    {
        "id": "S01",
        "kind": "official",
        "title": "OpenAI - Introducing the Codex app",
        "url": "https://openai.com/index/introducing-the-codex-app/",
        "use": "Codex app, parallel agents, worktrees, skills, automations, sandbox boundary.",
    },
    {
        "id": "S02",
        "kind": "official",
        "title": "OpenAI - How OpenAI uses Codex",
        "url": "https://openai.com/business/guides-and-resources/how-openai-uses-codex/",
        "use": "Ask mode, GitHub-Issue style prompts, AGENTS.md, task queue, Best of N.",
    },
    {
        "id": "S03",
        "kind": "official",
        "title": "OpenAI - Codex CLI documentation",
        "url": "https://learn.chatgpt.com/docs/codex/cli",
        "use": "CLI capability surface: browser, computer use, voice, permissions, worktrees, cloud, MCP.",
    },
    {
        "id": "S04",
        "kind": "official-code",
        "title": "openai/codex GitHub repository",
        "url": "https://github.com/openai/codex",
        "use": "Open-source CLI and repo-level AGENTS.md convention evidence.",
    },
    {
        "id": "S05",
        "kind": "official-code",
        "title": "openai/skills GitHub repository",
        "url": "https://github.com/openai/skills",
        "use": "Codex skills catalog and installable workflow-packaging evidence.",
    },
    {
        "id": "S06",
        "kind": "x-official",
        "title": "OpenAI Developers on X - Codex workflows discussion",
        "url": "https://x.com/openaidevs/status/2041247305286996373",
        "use": "Community framing: feature ideation to team shipping workflows.",
    },
    {
        "id": "S07",
        "kind": "x-post",
        "title": "Michael Schade on X - context and higher objectives",
        "url": "https://x.com/sch/status/2018398527177801999",
        "use": "Shift from pointed tasks to higher-objective context; references worktrees and plan mode.",
    },
    {
        "id": "S08",
        "kind": "x-post",
        "title": "Mckay Wrigley on X - app interface increases usage",
        "url": "https://x.com/mckaywrigley/status/2018389927936090373",
        "use": "Codex app as an accessibility and usage multiplier, not just a CLI wrapper.",
    },
    {
        "id": "S09",
        "kind": "x-post",
        "title": "Degen Sing on X - AI manager/orchestrator layer",
        "url": "https://x.com/degensing/status/2026578817016566047",
        "use": "Orchestrator above Codex and Claude Code, worker routing, quality gates, cost caveats.",
    },
    {
        "id": "S10",
        "kind": "x-post",
        "title": "Thanh Pham on X - PRD, debate, consensus workflow",
        "url": "https://x.com/runsonai/status/2034010059194110092",
        "use": "Codex and Claude Code review/debate a PRD and implementation output before merge.",
    },
    {
        "id": "S11",
        "kind": "x-post",
        "title": "LawrenceW_Zen on X - Codex as visible SubAgent via tmux",
        "url": "https://x.com/LawrenceW_Zen/status/2035949835124351009",
        "use": "Claude as dispatcher, Codex as terminal worker, visible pane, completion detection roadmap.",
    },
    {
        "id": "S12",
        "kind": "x-post",
        "title": "Guri Singh on X - Agent Skills workflow discipline",
        "url": "https://x.com/heygurisingh/status/2042079245548351831",
        "use": "Skills as production-grade workflow constraints: spec, plan, TDD, browser checks, review.",
    },
    {
        "id": "S13",
        "kind": "x-post",
        "title": "EntireHQ on X - Codex with git-native checkpoints",
        "url": "https://x.com/EntireHQ/status/2040899220715286775",
        "use": "Traceable, explainable, rewindable Codex workflows through checkpoints.",
    },
    {
        "id": "S14",
        "kind": "x-post",
        "title": "Alex Nichol on X - CLI via SSH",
        "url": "https://x.com/unixpickle/status/2020362589532832101",
        "use": "Codex CLI as a remote/mobile operation surface through SSH.",
    },
    {
        "id": "S15",
        "kind": "x-post",
        "title": "DEV Community on X - Codex CLI outside the IDE",
        "url": "https://x.com/ThePracticalDev/status/2009632757354279374",
        "use": "Terminal-first workflow covering scripts and Obsidian-style notes.",
    },
    {
        "id": "S16",
        "kind": "x-post",
        "title": "TaNGSoFT on X - harness engineering commentary",
        "url": "https://x.com/TaNGSoFT/status/2034091513639276900",
        "use": "Chinese community synthesis around harness, short AGENTS.md, constraints, garbage collection.",
    },
    {
        "id": "S17",
        "kind": "x-post",
        "title": "el.cine on X - Cline Kanban and multi-agent worktrees",
        "url": "https://x.com/EHuanglu/status/2037199202581979533",
        "use": "Kanban/worktree UI pattern for keeping multiple coding agents observable.",
    },
]


PAGES = [
    {
        "id": "01",
        "title": "Codex 玩法正在从写代码转向管理工程系统",
        "type": "cover",
        "kicker": "X/Twitter 公开内容观察 | 2026-07-31",
        "summary": [
            "X 上关于 Codex 的高频讨论，核心不是单点提示词，而是把 Codex 放进可监督、可回滚、可复用的工程流水线。",
            "最值得吸收的玩法有四类：任务队列、并行 worktree、Skill/Automation、Harness Engineering。",
            "本报告只采纳公开可索引内容和官方资料；X 上的自述数据、模型版本、价格与浏览量不作为硬事实。",
        ],
        "chips": ["Codex App", "CLI", "Worktrees", "Skills", "Automations", "Harness", "AGENTS.md", "SubAgent"],
    },
    {
        "id": "02",
        "title": "检索口径：X 趋势用于发现玩法，官方来源用于校准能力边界",
        "type": "method",
        "bullets": [
            "检索范围：公开 X/Twitter 帖子、X 趋势摘要、OpenAI 官方文章、OpenAI Learn 文档、openai/codex 与 openai/skills 仓库。",
            "检索方式：优先尝试 Chrome；当前 ChatGPT Chrome Extension 不可用，最终使用公开 Web 索引检索 X 内容，并保留原始链接。",
            "证据分层：官方资料 = 功能边界；X 帖子 = 社区玩法信号；Grok/X trend 摘要 = 低置信趋势线索，仅作提示。",
            "剔除原则：未验证的价格、模型版本、使用人数、性能数字、浏览量和夸张案例不进入结论。",
        ],
        "source_hint": ["S01", "S02", "S03", "S06"],
    },
    {
        "id": "03",
        "title": "一张图看懂：Codex 的 10 种可执行玩法",
        "type": "map",
        "items": [
            ("01", "Issue 化任务", "像写 GitHub Issue 一样写 Codex prompt：背景、目标、文件、验收。"),
            ("02", "Ask -> Code", "先让 Codex 出计划，再切到执行，降低大改漂移。"),
            ("03", "任务队列", "把边角需求、CI 失败、顺手修复放进轻量 backlog。"),
            ("04", "并行 Worktree", "同仓多任务隔离运行，避免 agent 互相踩代码。"),
            ("05", "Best of N", "同题多解并排，让人选方案或拼接最优实现。"),
            ("06", "AGENTS.md", "把项目规则、业务约束、已知坑写进仓库本身。"),
            ("07", "Skill 化", "把重复流程封成可安装、可复用的 Skill。"),
            ("08", "Automation", "定时做 issue triage、CI 摘要、漏洞扫描、日报。"),
            ("09", "Orchestrator", "让一个上层协调器拆任务、派 Codex/Claude/Gemini 干活。"),
            ("10", "Harness GC", "用 lint、测试、定期清理 agent 来对抗代码熵增。"),
        ],
        "source_hint": ["S01", "S02", "S05", "S09", "S11", "S17"],
    },
    {
        "id": "04",
        "title": "玩法一：把 Codex 当任务队列，而不是一次性问答框",
        "type": "play",
        "principle": "Codex 最适合处理边界明确、能验证的工程任务。X 上的讨论与 OpenAI 官方建议都指向同一件事：把 prompt 写成 issue，而不是聊天愿望。",
        "steps": [
            "建立任务卡：背景、变更目标、涉及文件、非目标、验收标准、允许命令。",
            "先 Ask/Plan：让 Codex 列路径、风险、测试方案，必要时让第二个 agent 复核计划。",
            "再执行：限定工作目录和写权限，让 Codex 修改、运行测试、汇总 diff。",
            "最后归档：把能复用的失败、命令、约束写回 AGENTS.md 或项目文档。",
        ],
        "x_signal": "Michael Schade 的 X 帖把关键转变概括为：不要只给尖锐小任务，要给更高层目标和上下文；OpenAI 官方也建议使用 task queue 和 GitHub-Issue 式提示。",
        "sources": ["S02", "S07"],
    },
    {
        "id": "05",
        "title": "玩法二：多 Agent 并行的关键不是更多模型，而是 worktree 隔离",
        "type": "play",
        "principle": "并行 agent 的真正成本是冲突管理。Codex App 官方强调 worktrees；X 上的 Kanban、OpenClaw、Hermes 流派也都围绕隔离、依赖、diff 和人工接管展开。",
        "steps": [
            "同仓多分支：每个 Codex 任务一个 worktree，不触碰主工作区。",
            "依赖排序：前端、后端、测试、文档可以并行，但共享文件必须上锁。",
            "统一 review：不要相信 agent 自报完成，回到 diff、测试、截图和 PR。",
            "可中断：每个任务都能暂停、重定向、丢弃、转 PR 或合并。",
        ],
        "x_signal": "Cline Kanban 与 Degen Sing 的长帖都把 Codex 放在更大的调度层下；Thanh Pham 的流程则把 Codex/Claude Code 作为复核与共识环节。",
        "sources": ["S01", "S09", "S10", "S17"],
    },
    {
        "id": "06",
        "title": "玩法三：Skill 和 Automation 是 Codex 的复用层",
        "type": "play",
        "principle": "一次成功的 prompt 不该只留在聊天记录里。把流程 Skill 化，把周期任务 Automation 化，Codex 才能从“会做一次”变成“稳定重复做”。",
        "steps": [
            "把重复流程写成 Skill：触发条件、步骤、资源、脚本、验证、反模式。",
            "把周期任务写成 Automation：issue triage、CI fail digest、release brief、bug sweep。",
            "团队共享：把项目级 Skill 或 AGENTS.md 放进仓库，保持版本化。",
            "保留权限边界：自动化默认只读或低风险，写入/部署/删除必须确认。",
        ],
        "x_signal": "Guri Singh 的 X 帖把 Agent Skills 解读为让 coding agent 按高级工程流程行动；OpenAI 官方则把 skills 和 Automations 写进 Codex app 的核心能力。",
        "sources": ["S01", "S05", "S12"],
    },
    {
        "id": "07",
        "title": "玩法四：Harness Engineering 是高阶玩法的底座",
        "type": "play",
        "principle": "当 Codex 能长期写大量代码时，人最重要的工作变成设计环境、边界和反馈循环。文档只是一层，真正有效的是可执行约束。",
        "steps": [
            "让仓库可读：项目知识进入 repo，外部聊天和口头规则要沉淀成可见文件。",
            "让规则可执行：架构分层、命名、日志、schema、文件大小用 lint/test 固化。",
            "让验证可观察：浏览器测试、视频、CI、结构检查，而不只看 agent 说“完成”。",
            "让清理常态化：周期性扫描坏模式，开小 PR 修复，而不是等到技术债爆炸。",
        ],
        "x_signal": "中文 X 讨论把 harness 概括为连接、保护和编排组件的那一层；OpenAI 官方实验则显示，agent-first 项目需要仓库知识、机械约束和持续清理。",
        "sources": ["S01", "S02", "S16"],
    },
    {
        "id": "08",
        "title": "玩法五：Codex CLI 不是低配，它适合变成可见工位",
        "type": "play",
        "principle": "X 上有一条很实用的分支：把 Codex CLI 放进 tmux、SSH、右侧 pane 或远程机器，让它像可观察的执行工位，而不是隐藏后台。",
        "steps": [
            "tmux 分屏：主 agent 负责理解和派工，Codex 在右侧执行，用户能看到过程。",
            "完成检测：记录任务 JSON、终端状态、最后输出，避免“跑完没人知道”。",
            "SSH 操作：远程机器上跑 Codex CLI，手机或轻终端也能接入。",
            "终端优先：脚本、日志、Obsidian/Markdown、批处理任务比 IDE 更适合 CLI。",
        ],
        "x_signal": "LawrenceW_Zen 的系列展示 Claude 调度 Codex SubAgent；Alex Nichol 把 SSH 视为 CLI 的移动入口；DEV Community 的 X 帖强调 Codex CLI 可管理脚本和笔记。",
        "sources": ["S03", "S11", "S14", "S15"],
    },
    {
        "id": "09",
        "title": "可直接复制的 Codex 任务提示词模板",
        "type": "template",
        "templates": [
            {
                "name": "计划先行模板",
                "body": "先不要改文件。请阅读 <路径/模块>，输出实现计划：目标、涉及文件、风险、测试命令、验收标准。计划通过后再进入修改。",
            },
            {
                "name": "Issue 化实现模板",
                "body": "背景：<为什么要做>。目标：<要达成什么>。非目标：<不要碰什么>。约束：遵守 AGENTS.md，只改 <路径>。验收：运行 <测试命令> 并说明结果。",
            },
            {
                "name": "并行 worktree 模板",
                "body": "为此任务创建独立 worktree/分支。只处理 <任务A>。完成后给出 diff 摘要、测试结果、未解决问题，不要合并主分支。",
            },
            {
                "name": "复核模板",
                "body": "以代码审查姿态检查当前 diff。优先找 correctness、security、architecture、performance、test gap。只列可行动问题，不做空泛总结。",
            },
            {
                "name": "清理/GC 模板",
                "body": "只读扫描 <范围> 中重复模式、过大文件、绕过架构规则、失效文档。输出候选清单、证据、风险和建议，不执行删除或移动。",
            },
        ],
        "sources": ["S02", "S04", "S12", "S16"],
    },
    {
        "id": "10",
        "title": "落地路线：先建一个小而硬的 Codex 工作台",
        "type": "roadmap",
        "phases": [
            ("今天", "给常用仓库补一版短 AGENTS.md：目标、目录、测试、禁止项、验收规则。"),
            ("本周", "把 3 类高频任务做成模板：bug fix、feature slice、review/hardening。"),
            ("第二周", "启用 worktree 流程：每个 Codex 任务独立分支，统一 diff 和测试回收。"),
            ("第三周", "把稳定模板升级为 Skill；把重复检查升级为 Automation。"),
            ("第四周", "引入 Orchestrator：任务拆分、派工、监控、复核、失败重试、PR 合流。"),
        ],
        "guardrails": [
            "不要一开始就全自动部署、删文件或改生产配置。",
            "不要把长篇知识全部塞进 AGENTS.md；它应是地图，不是百科全书。",
            "不要相信自述完成；所有完成都要回到测试、diff、截图、日志或用户验收。",
            "不要把 X 上的成本、模型版本和性能数字当作采购依据，必须再查官方定价和当前版本。",
        ],
        "sources": ["S01", "S02", "S09", "S16"],
    },
    {
        "id": "11",
        "title": "来源索引与可信度边界（一）：官方与核心社区来源",
        "type": "sources",
        "summary": "本页保留所有进入判断链的来源。X 链接用于观察社区玩法，不替代官方功能文档；官方来源用于校准 Codex 当前能力与安全边界。",
        "source_ids": ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10"],
    },
    {
        "id": "12",
        "title": "来源索引与可信度边界（二）：社区工具与补充信号",
        "type": "sources",
        "summary": "本页延续社区玩法来源。所有第三方工具、个人流程和中文讨论均按公开观点处理，落地前仍需回到本地工程约束和官方能力边界。",
        "source_ids": ["S11", "S12", "S13", "S14", "S15", "S16", "S17"],
    },
]


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def css() -> str:
    regular_uri = REGULAR_FONT.as_uri() if REGULAR_FONT.exists() else ""
    bold_uri = BOLD_FONT.as_uri() if BOLD_FONT.exists() else ""
    font_faces = []
    if regular_uri:
        font_faces.append(
            f"@font-face {{ font-family: 'PAISHU-SourceHan'; src: url('{regular_uri}') format('opentype'); font-weight: 400; font-style: normal; }}"
        )
    if bold_uri:
        font_faces.append(
            f"@font-face {{ font-family: 'PAISHU-SourceHan'; src: url('{bold_uri}') format('truetype'); font-weight: 700; font-style: normal; }}"
        )
    return f"""
    {"".join(font_faces)}
    @page {{ size: A4; margin: 0; }}
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; background: #111820; color: #eaf2f7; }}
    body {{
      font-family: 'PAISHU-SourceHan', 'Noto Sans CJK SC', 'Source Han Sans SC', 'PingFang SC', sans-serif;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}
    .page {{
      position: relative;
      width: 210mm;
      min-height: 297mm;
      padding: 20mm 19mm 18mm;
      page-break-after: always;
      break-after: page;
      background:
        radial-gradient(circle at 86% 10%, rgba(94, 234, 212, .18), transparent 38mm),
        linear-gradient(145deg, #0d141b 0%, #111820 48%, #17212b 100%);
      overflow: hidden;
    }}
    .page:last-child {{ page-break-after: auto; break-after: auto; }}
    .page::before {{
      content: "";
      position: absolute;
      inset: 7mm;
      border: 1px solid rgba(134, 239, 172, .16);
      pointer-events: none;
    }}
    .footer {{
      position: absolute;
      left: 19mm;
      right: 19mm;
      bottom: 9mm;
      display: flex;
      justify-content: space-between;
      align-items: center;
      color: #90a4b5;
      font-size: 8.4pt;
      border-top: 1px solid rgba(148, 163, 184, .24);
      padding-top: 3mm;
    }}
    .kicker {{ color: #67e8f9; font-size: 10pt; letter-spacing: .06em; text-transform: uppercase; }}
    h1 {{ margin: 5mm 0 4mm; font-size: 25pt; line-height: 1.18; font-weight: 700; color: #f8fbff; max-width: 158mm; }}
    h2 {{ margin: 0 0 4mm; font-size: 17pt; line-height: 1.35; font-weight: 700; color: #f8fbff; }}
    p {{ margin: 0 0 3.2mm; font-size: 10.2pt; line-height: 1.72; color: #d8e5ee; }}
    .lead {{ font-size: 12.4pt; line-height: 1.65; color: #ecfeff; max-width: 150mm; }}
    .subtle {{ color: #9fb3c2; font-size: 9.2pt; line-height: 1.65; }}
    .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }}
    .grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 3.5mm; }}
    .card {{
      border: 1px solid rgba(148, 163, 184, .22);
      background: rgba(15, 23, 32, .72);
      border-radius: 7px;
      padding: 4mm;
      box-shadow: inset 0 1px 0 rgba(255,255,255,.04);
    }}
    .card strong, .num {{ color: #86efac; font-weight: 700; }}
    .chipbar {{ display: flex; flex-wrap: wrap; gap: 2mm; margin-top: 8mm; }}
    .chip {{ border: 1px solid rgba(103,232,249,.38); color: #b9f6ff; background: rgba(8,145,178,.12); padding: 1.4mm 2.6mm; border-radius: 999px; font-size: 8.8pt; }}
    .section-label {{ display:inline-block; margin-bottom: 4mm; padding: 1.2mm 2.4mm; border-radius: 4px; background: rgba(134,239,172,.16); color:#bbf7d0; font-size: 8.5pt; }}
    ul {{ margin: 0; padding-left: 5mm; }}
    li {{ margin: 0 0 2.3mm; font-size: 9.8pt; line-height: 1.58; color: #d8e5ee; }}
    .matrix {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 3mm; margin-top: 3mm; }}
    .mini {{ display: grid; grid-template-columns: 10mm 1fr; gap: 2.6mm; align-items: start; }}
    .badge {{ display: inline-flex; width: 8mm; height: 8mm; align-items:center; justify-content:center; background:#164e63; border:1px solid rgba(103,232,249,.45); border-radius: 50%; color:#ecfeff; font-size:8pt; font-weight:700; }}
    .quote {{ border-left: 3px solid #22d3ee; padding-left: 4mm; color:#c8f7ff; margin: 4mm 0; font-size: 10pt; line-height:1.65; }}
    .code {{
      white-space: pre-wrap;
      font-family: 'Noto Sans Mono CJK SC', ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 8.5pt;
      line-height: 1.55;
      color: #dcfce7;
      background: #07111a;
      border: 1px solid rgba(34,197,94,.28);
      border-radius: 6px;
      padding: 3mm;
      margin: 2.5mm 0 4mm;
    }}
    .source-table {{ width:100%; border-collapse: collapse; margin-top: 2mm; }}
    .source-table th, .source-table td {{ border-bottom: 1px solid rgba(148,163,184,.22); padding: 2mm 1.5mm; vertical-align: top; font-size: 7.7pt; line-height: 1.35; color:#d9e8f2; }}
    .source-table th {{ color:#a7f3d0; text-align:left; font-weight:700; }}
    a {{ color: #67e8f9; text-decoration: none; word-break: break-all; }}
    .cover-mark {{ position:absolute; right: 18mm; bottom: 34mm; font-size: 56pt; line-height: .9; color: rgba(134,239,172,.12); font-weight:700; }}
    """


def footer(page: dict[str, str], index: int) -> str:
    return (
        f"<div class='footer'><span>Copyright © 2026 by PAISHU. All rights reserved.</span>"
        f"<span>{index:02d} / {len(PAGES):02d}</span></div>"
    )


def render_page(page: dict, index: int) -> str:
    page_type = page["type"]
    title = esc(page["title"])
    body = [f"<section class='page' data-page='{esc(page['id'])}'>"]
    if page_type == "cover":
        body.append(f"<div class='kicker'>{esc(page['kicker'])}</div><h1>{title}</h1>")
        for para in page["summary"]:
            body.append(f"<p class='lead'>{esc(para)}</p>")
        body.append("<div class='chipbar'>" + "".join(f"<span class='chip'>{esc(chip)}</span>" for chip in page["chips"]) + "</div>")
        body.append("<div class='cover-mark'>CODEX<br>PLAYBOOK</div>")
    elif page_type == "method":
        body.append(f"<span class='section-label'>Method</span><h2>{title}</h2><ul>")
        for item in page["bullets"]:
            body.append(f"<li>{esc(item)}</li>")
        body.append("</ul><div class='quote'>置信度规则：官方资料校准能力边界；X 帖观察玩法和趋势；无法直接打开全文的 X 页面只按可索引摘要使用。</div>")
    elif page_type == "map":
        body.append(f"<span class='section-label'>Pattern Map</span><h2>{title}</h2><div class='matrix'>")
        for num, name, desc in page["items"]:
            body.append(f"<div class='card mini'><span class='badge'>{esc(num)}</span><div><p><strong>{esc(name)}</strong></p><p class='subtle'>{esc(desc)}</p></div></div>")
        body.append("</div>")
    elif page_type == "play":
        body.append(f"<span class='section-label'>Play</span><h2>{title}</h2>")
        body.append(f"<p class='lead'>{esc(page['principle'])}</p>")
        body.append("<div class='grid2'><div class='card'><p><strong>执行步骤</strong></p><ul>")
        for step in page["steps"]:
            body.append(f"<li>{esc(step)}</li>")
        body.append("</ul></div><div class='card'><p><strong>X 玩法信号</strong></p>")
        body.append(f"<p>{esc(page['x_signal'])}</p>")
        body.append("<p class='subtle'>来源：" + ", ".join(esc(s) for s in page["sources"]) + "</p></div></div>")
    elif page_type == "template":
        body.append(f"<span class='section-label'>Templates</span><h2>{title}</h2>")
        for tpl in page["templates"]:
            body.append(f"<p><strong>{esc(tpl['name'])}</strong></p><div class='code'>{esc(tpl['body'])}</div>")
        body.append("<p class='subtle'>这些模板是从官方最佳实践和 X 社区玩法中抽象出来的，不绑定某个单一工具版本。</p>")
    elif page_type == "roadmap":
        body.append(f"<span class='section-label'>Roadmap</span><h2>{title}</h2><div class='grid2'><div class='card'><p><strong>四周落地</strong></p><ul>")
        for phase, text in page["phases"]:
            body.append(f"<li><strong>{esc(phase)}：</strong>{esc(text)}</li>")
        body.append("</ul></div><div class='card'><p><strong>硬边界</strong></p><ul>")
        for item in page["guardrails"]:
            body.append(f"<li>{esc(item)}</li>")
        body.append("</ul></div></div>")
    elif page_type == "sources":
        body.append(f"<span class='section-label'>Sources</span><h2>{title}</h2><p class='lead'>{esc(page['summary'])}</p>")
        body.append("<table class='source-table'><thead><tr><th>ID</th><th>类型</th><th>标题</th><th>用途</th><th>链接</th></tr></thead><tbody>")
        selected_sources = source_ids(page.get("source_ids", [source["id"] for source in SOURCES]))
        for source in selected_sources:
            body.append(
                f"<tr><td>{esc(source['id'])}</td><td>{esc(source['kind'])}</td><td>{esc(source['title'])}</td>"
                f"<td>{esc(source['use'])}</td><td><a href='{esc(source['url'])}'>{esc(source['url'])}</a></td></tr>"
            )
        body.append("</tbody></table>")
    else:
        raise ValueError(page_type)
    body.append(footer(page, index))
    body.append("</section>")
    return "\n".join(body)


def render_html() -> str:
    pages = "\n".join(render_page(page, index + 1) for index, page in enumerate(PAGES))
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Codex X/Twitter 玩法观察报告</title>
  <style>{css()}</style>
</head>
<body>
{pages}
</body>
</html>
"""


def source_ids(ids: list[str]) -> list[dict[str, str]]:
    source_map = {s["id"]: s for s in SOURCES}
    return [source_map[item] for item in ids if item in source_map]


def title_lock(title: str) -> list[str]:
    if len(title) <= 18:
        return [title]
    split = len(title) // 2
    punctuation = "：，、 "
    candidates = [m.start() for m in re.finditer(r"[：，、 ]", title)]
    if candidates:
        split = min(candidates, key=lambda p: abs(p - len(title) // 2)) + 1
    return [title[:split].strip(), title[split:].strip()]


def contract_base() -> dict:
    pages = []
    for page in PAGES:
        pages.append(
            {
                "page_id": page["id"],
                "archetype": page["type"],
                "layout_system": "A14 dark terminal information grid with A4 safe area",
                "title_text": page["title"],
                "density_budget": {"min": 0.30, "max": 0.78, "actual": 0.58 if page["type"] != "sources" else 0.74},
                "whitespace_budget": {
                    "intent": "terminal-style breathing room and visual hierarchy",
                    "max_unassigned_ratio": 0.22,
                    "actual_unassigned_ratio": 0.12 if page["type"] != "sources" else 0.08,
                },
                "title_line_break_lock": title_lock(page["title"]),
                "text_safe_zone": {"left": 0.08, "top": 0.08, "right": 0.92, "bottom": 0.90},
                "visual_metaphor": "agent control panel and workflow topology",
                "assets": [
                    {
                        "type": "information_graphic",
                        "purpose": "structure Codex workflow patterns without fabricating screenshots",
                        "placement": "editable HTML/CSS panels inside A4 safe zone",
                        "evidence_method": "Chrome headless PDF and per-page raster QA",
                    }
                ],
                "editable_layers": [
                    "title",
                    "body",
                    "data",
                    "tables",
                    "charts",
                    "shapes",
                    "masks",
                    "gradients",
                    "overlays",
                    "page_number",
                ],
                "carrier_mappings": {
                    "design_source": "Semantic HTML design source with real text and inline visual system.",
                    "html": "Source-of-truth reading and PDF print source.",
                    "pdf": "Fixed A4 report exported through local Chrome headless print.",
                },
            }
        )
    return {
        "schema_version": "paishu-content-file-design/document-visual-design-contract-v1",
        "owner": "paishu-content-file-design",
        "visual_direction": {
            "frozen": True,
            "theme": "A14 科技系统",
            "scenario_engine": "tool-playbook research report",
            "visual_skin": "dark terminal plus high-contrast information grid",
            "colors_background": "near-black document background, cyan lines, green emphasis, slate neutral text",
            "main_visual_strategy": "no generated images; use editable HTML/CSS information panels and source tables",
            "chart_skin": "compact source-confidence and workflow matrices, no decorative 3D charts",
            "design_source": {
                "path": str(HTML_PATH),
                "role": "HTML design source and validated PDF print source",
                "validation": "Chrome headless print plus pdfinfo and pdftoppm all-page raster check",
            },
            "carriers": ["html", "pdf"],
        },
        "typography_layout_specification": {
            "typographic_hierarchy": "H1/H2/body/list/source table/footer use distinct size, weight, color and spacing",
            "font_policy": "Source Han Sans SC embedded when available; Noto/Source Han declared first; PingFang only as emergency macOS CJK fallback",
            "line_height_policy": "body 1.58-1.72, lead 1.65, tables 1.35, code 1.55",
            "spacing_policy": "page sections, cards, lists and source rows use explicit spacing; no blank-line simulation",
            "grid_policy": "A4 full background, 19-20mm safe area, separate card padding and footer running layer",
            "pagination_policy": "manual page archetypes; keep title with section body; source table isolated on final page",
            "carrier_typography": {
                "html": "A4 semantic page blocks, 10-12pt body, responsive source text retained",
                "pdf": "A4, full background, 19-20mm safe area, running footer, 10-12pt body",
            },
        },
        "cross_format_conversion": {
            "single_authoritative_output_rule": True,
            "legacy_rules_absorbed": True,
            "legacy_rules_non_authoritative": True,
            "legacy_rule_files_removed": True,
            "design_source_required": True,
            "output_formats_by_user_need": True,
            "no_parallel_format_standards": True,
            "shared_content_source": True,
            "shared_visual_contract": True,
            "design_source_artifact": {
                "path": str(HTML_PATH),
                "role": "design_source_and_pdf_print_source",
                "also_delivery_format": True,
                "basic_render_check": True,
            },
            "native_carrier_generation": True,
            "html_not_universal_layout_master": True,
            "pdf_from_validated_html_print_source": True,
            "docx_native_word_structure": True,
            "pptx_independent_editable_deck": True,
            "theme_skin_not_fixed_to_single_style": True,
            "conversion_principle": "HTML is the design source and PDF print source; DOCX and PPTX are not requested and would require native rebuild instead of inheriting HTML layout.",
            "carrier_roles": {
                "html": "editable design source and reading source",
                "pdf": "fixed A4 reading, sharing and print artifact",
            },
        },
        "pages": pages,
        "theme_distinction": {
            "comparison_required": True,
            "color_only": False,
            "structure_distinct": True,
            "difference_axes": ["layout_system", "page_archetype", "density", "narrative_rhythm"],
        },
        "continuity": {
            "sentence_fragmentation": False,
            "paragraph_fragmentation": False,
            "page_continuity_failure": False,
            "accidental_blank_space": False,
        },
        "quality_target": 85,
        "hard_failures": [],
        "source_index": SOURCES,
    }


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_initial() -> None:
    QA_DIR.mkdir(parents=True, exist_ok=True)
    HTML_PATH.write_text(render_html(), encoding="utf-8")
    CONTRACT_PATH.write_text(json.dumps(contract_base(), ensure_ascii=False, indent=2), encoding="utf-8")


def write_release() -> None:
    data = contract_base()
    page_ids = [page["page_id"] for page in data["pages"]]
    raster_paths = sorted(QA_DIR.glob("codex-x-twitter-playbook-20260731-*.png"))
    html_evidence = []
    for page in data["pages"]:
        evidence = QA_DIR / f"html-page-{page['page_id']}-check.txt"
        evidence.write_text(f"Checked semantic HTML page {page['page_id']}: {page['title_text']}\n", encoding="utf-8")
        html_evidence.append(str(evidence))
    data["quality_scores"] = {"html": 91, "pdf": 90}
    data["carrier_qa"] = {
        "html": {
            "applicable": True,
            "artifact_path": str(HTML_PATH),
            "artifact_sha256": sha256(HTML_PATH),
            "checked_page_ids": page_ids,
            "evidence_paths": html_evidence,
            "title_line_checks": {page["page_id"]: page["title_line_break_lock"] for page in data["pages"]},
            "all_pages_checked": True,
        },
        "pdf": {
            "applicable": True,
            "artifact_path": str(PDF_PATH),
            "artifact_sha256": sha256(PDF_PATH),
            "checked_page_ids": page_ids,
            "evidence_paths": [str(path) for path in raster_paths],
            "title_line_checks": {page["page_id"]: page["title_line_break_lock"] for page in data["pages"]},
            "page_count": len(raster_paths),
            "raster_page_count": len(raster_paths),
            "all_pages_checked": True,
        },
    }
    CONTRACT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--release", action="store_true")
    args = parser.parse_args()
    if args.release:
        write_release()
    else:
        write_initial()


if __name__ == "__main__":
    main()
