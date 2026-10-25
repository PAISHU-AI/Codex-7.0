# 新规则 / 新偏好 / 新长记忆的相关旧资产全局审查门禁

Status: Active
Evidence Level: E1
Created At: 2026-08-12T12:02:09+08:00
Authority Scope: platform-memory-extension
Freshness Status: current

## Preference

以后每次生成新的 durable rule、新用户偏好或新长记忆前，必须自动做一次 related-old-artifact global review。

审查范围包括与新内容相关的旧证据、旧规则、旧用户偏好、旧长记忆、profile 条目、user-skills、项目规则和可读的长记忆索引 / note / rollout 摘要。找到相关旧资产后，当前可治理规则和偏好要替换或更新；历史 raw memory、rollout 摘要和历史证据不原地改写，而是用 supersede note 或 invalidation record 覆盖。

如果没有找到任何相关旧资产，终止本次 durable-write 任务，报告“未找到相关旧证据 / 旧规则 / 旧用户偏好 / 旧长记忆”，不要静默创建新的 durable rule、用户偏好或长记忆。

## Implementation

该偏好已写入 Canonical Portable 的：

- `portable-runtime/.codex/skills/yonghu-preferences/references/profile.md` as `AUTO-010`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/global-memory-capture-style.md`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/memory-reliability-style.md`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/automation-boundary-style.md`

Live user-skills mirror should stay byte-aligned with these Portable files after approved sync.

<!-- PAISHU_META updated_at=2026-08-12T12:02+08:00 last_verified_at=2026-08-12T12:02+08:00 authority_scope=platform-memory-extension source_hash=unknown freshness_status=current supersedes=none -->
