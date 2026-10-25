---
name: paihang-feishu-workbench
description: 以最小权限处理飞书文档、消息和协作任务的显式适配器。仅在用户明确指定飞书目标、动作和授权方式时触发；不自动登录、发送、创建或修改远程内容。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> Feishu Workbench

## 最小权限协议

先确认目标 workspace、资源链接/ID、动作、数据范围和用户拥有的权限。优先使用已有且获授权的官方连接器；不安装 CLI、不索取 token、不将 token 写入文件，也不扫描未知群组、文档或通讯录。

## 支持的工作单元

可在明确要求下准备文档内容、表格字段、消息草稿、任务更新或只读检索计划。真正的远程读取、创建、发送、上传、删除或权限变更必须逐次由用户明确指定，并在执行后返回最小回执。

## 边界

不后台同步、不自动 @ 人、不绕过审批或验证码、不假定登录状态有效。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
