# 不建议直接删的复核清单

审查日期：2026-08-11

用途：这份清单给你亲自查看。它不是脚本，不会执行任何操作。

判断原则：下面这些不是“确认可删”，而是“可能过期、但需要你看完再决定”。其中有些是历史证据、安装来源、记忆提案或治理残留。

## 记忆提案

| 路径 | 体量 | 风险 |
|---|---:|---|
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /memory_staging/post-delivery` | 2.0M，511 个文件 | 这是 closeout 产生的 `mutation_authority=false` 记忆提案，不是 Live/Portable 记忆；删除会丢失待审提案历史 |

建议：如果你只是想清爽，可以先按时间挑旧的看，不建议直接删整个目录。

## 旧队列锁文件

这些看起来像 stale lock，但队列属于治理证据。只建议你逐个确认相关队列没有在跑，再删除单个 `.lock`。

| 路径 | 修改时间 |
|---|---|
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260809-081500-memory-union-audit-successor.json.lock` | 2026-08-09 16:48:37 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260810-010500-g01-memory-union-fresh-audit.json.lock` | 2026-08-10 00:35:55 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260810-041640-fresh-discovery-knowledge-audit-successor.json.lock` | 2026-08-10 05:34:21 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260809-024243-truthfulness-remediate.json.lock` | 2026-08-09 02:43:30 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260809-052700-audit-verdict-successor.json.lock` | 2026-08-09 14:11:55 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260810-191500-g01-agent-parity-audit-successor.json.lock` | 2026-08-10 03:15:23 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260809-041033-memory-vendor-remediate.json.lock` | 2026-08-09 04:10:56 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260807-093000-fde-live-current-remediate.json.lock` | 2026-08-07 09:20:27 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260809-045951-memory-vendor-successor-audit.json.lock` | 2026-08-09 13:01:35 |

## 下载/导入来源

这些是历史导入源或外部 skill 工作区。部分已被 Portable 吸收，部分仍被项目证据引用；建议你打开看后再决定是否保留。

| 路径 | 体量 | 风险 |
|---|---:|---|
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/brand-planning-sop` | 60K | 旧下载 skill 源 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/group-daily-newspaper` | 136K | 旧下载 skill 源 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/group-daily-newspaper-demo` | 1.7M | demo 输出 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-paishu-rebrand` | 31M | 被项目证据引用，不建议直接删 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/guizang-social-card-skill` | 4.2M | 旧外部源，含 `.git` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /downloaded-skills/ima-skills-1.1.8` | 296K | 旧 ZIP/解包源 |

## 外部 skill intake 原始材料

这些属于 2026-08-09 外部 skill intake 的原始材料，体量大，但有审查/许可证/重标记证据价值。

| 路径 | 判断 |
|---|---|
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/raw` | 原始解包源 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/expanded` | 展开后的审查源 |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/source-zips` | 来源 ZIP |

建议：如果你决定清这些，至少保留同目录下的 `SOURCE-MANIFEST.tsv`、`CAPABILITY-MATRIX.md`、`STATIC-RISK-INDEX.tsv`、`RELICENSE-VERIFICATION.md`、`PAISHU-RELABEL-RECEIPT.json`。
