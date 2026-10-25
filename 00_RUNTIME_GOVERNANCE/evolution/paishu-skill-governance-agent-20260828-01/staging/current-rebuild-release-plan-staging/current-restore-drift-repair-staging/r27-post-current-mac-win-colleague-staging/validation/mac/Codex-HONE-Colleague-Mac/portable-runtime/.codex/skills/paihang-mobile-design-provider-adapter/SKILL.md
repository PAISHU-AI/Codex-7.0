---
name: paihang-mobile-design-provider-adapter
description: 对外部移动端设计服务执行最小权限的显式连接与设计 brief 交接。仅在用户明确要求特定服务、目标项目和本次动作时触发；不保存 API 密钥或自动创建远程项目。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> Mobile Design Provider Adapter

## 工作方式

先产出与供应商无关的移动端设计 brief：用户、平台、屏幕清单、状态、设计 token、内容、验收标准。只有用户明确指定某一服务与本次读取/创建/渲染动作时，才可使用已有官方接入。

## 秘密与网络边界

API key 仅由用户的环境或连接器管理；不索取、不显示、不写入 Portable、项目或日志。默认只读；创建项目、提交提示词、渲染、上传图片或下载产物均需当前请求逐项指定。

## 回退

没有可用服务时，继续交付可执行的本地 design brief，而不是伪造远程执行结果。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
