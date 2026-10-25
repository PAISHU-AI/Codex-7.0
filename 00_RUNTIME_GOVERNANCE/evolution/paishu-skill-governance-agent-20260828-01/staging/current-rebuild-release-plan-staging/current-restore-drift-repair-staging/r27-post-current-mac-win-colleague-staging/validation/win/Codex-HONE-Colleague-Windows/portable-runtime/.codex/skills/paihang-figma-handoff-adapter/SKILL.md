---
name: paihang-figma-handoff-adapter
description: 在用户指定 Figma 文件/页面并给予本次授权后，将当前获授权的本地页面或 URL 交给 Figma，并核验结果。不会自动登录、创建外部资源或覆盖现有页面。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> Figma Handoff Adapter

## 前置条件

用户必须提供来源页面、目标 Figma 文件/页面、期望结果及本次写入许可。检查页面是否包含秘密、个人信息或无权转交的资产；不使用未知连接器或凭据。

## 执行

先准备可复核的页面版本和命名，再通过已获授权的 Figma 工具发送。执行后只核验目标是否出现正确页面/帧和基本视觉完整性；不自动删除、覆盖、共享、改权限或继续编辑。

## 会话

登录状态由用户管理；会话失效、需要验证码、目标不明确或缺少本次写入许可时停止。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
