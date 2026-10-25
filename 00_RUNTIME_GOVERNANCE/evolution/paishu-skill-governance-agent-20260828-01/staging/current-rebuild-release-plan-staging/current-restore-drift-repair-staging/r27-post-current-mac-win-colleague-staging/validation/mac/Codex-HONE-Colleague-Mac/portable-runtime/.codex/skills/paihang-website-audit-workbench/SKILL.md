---
name: paihang-website-audit-workbench
description: 对用户拥有或获授权的网站执行有边界的可访问性、SEO、性能、安全、内容和交互审计，并输出可验证的修复优先级与复核计划。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> Website Audit Workbench

## 启动条件

只对用户拥有、负责或明确获授权审计的 URL、代码库或本地页面工作。先确认目标、环境和允许的访问方式；默认只读，不运行第三方扫描器、不安装 CLI、不尝试登录。

## 审计框架

按影响与证据分为：可访问性、页面体验与性能、技术 SEO、内容与信息架构、交互状态、基础安全暴露。每条发现需有复现条件、证据、风险、建议修复、验证方法；不能把缺失动态证据写成已验证事实。

## 闭环

修复工作与审计分离：先输出排序后的修复计划，再由实现 Owner 改动，最后复核同一证据点。不得自动改站、部署、提交表单、删除资源或访问未授权页面。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
