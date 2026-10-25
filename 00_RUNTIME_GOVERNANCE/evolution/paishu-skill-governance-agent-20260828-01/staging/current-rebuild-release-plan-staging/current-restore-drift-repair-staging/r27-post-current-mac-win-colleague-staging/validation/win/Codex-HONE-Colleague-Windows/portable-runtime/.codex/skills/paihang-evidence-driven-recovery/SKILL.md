---
name: paihang-evidence-driven-recovery
description: 在重复失败、质量争议或复杂排障时，使用证据优先的高投入恢复协议：扩大验证、比较备选方案、记录停止条件并向用户透明汇报。不可用于施压、无限循环、越权或绕过安全门禁。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> Evidence-driven Recovery

## 触发条件

同一路径已经两次失败、用户明确指出质量不足，或存在复杂但可继续验证的技术问题时使用。首次失败、明确等待外部输入、平台权限不足或用户要求停止时不触发。

## 恢复协议

1. 写清目标、已证伪的假设、现有证据、剩余风险与可用预算。
2. 至少提出两个不同的下一步验证路径，优先只读、可回退和低成本实验。
3. 每次尝试都要更新证据；无法验证时如实标注，而不是宣称成功。
4. 命中成功标准、预算/权限边界或新的用户指令即停止，并给出下一步选择。

## 不可逾越的边界

不得后台循环、自动扩大权限、伪造测试、强迫用户、绕过拒绝、使用辱骂式 PUA 话术，或把“尽力”替代为已完成。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
