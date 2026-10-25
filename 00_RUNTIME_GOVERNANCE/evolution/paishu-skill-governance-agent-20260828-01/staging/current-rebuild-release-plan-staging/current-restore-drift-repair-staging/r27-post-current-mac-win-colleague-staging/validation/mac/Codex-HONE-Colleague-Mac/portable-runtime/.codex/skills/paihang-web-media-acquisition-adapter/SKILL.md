---
name: paihang-web-media-acquisition-adapter
description: 对用户拥有或明确获授权的 URL 执行本地媒体下载、音频提取、字幕获取和格式选择的显式适配器。不会绕过平台限制、DRM、登录、版权或访问控制。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> Web Media Acquisition Adapter

## 前置条件

每次必须提供 URL、权利/授权说明、所需媒介类型、质量、字幕/音频要求和保存目录。确认本机已有合法可用工具；不自行安装下载器、浏览器扩展或绕过登录/DRM。

## 执行与回执

只在用户明确要求后执行一次性下载，输出文件名、格式、时长、保存位置和失败原因。下载来源、文件和元数据不得写入 Portable 或自动同步到任何平台。

## 禁止项

不得抓取私人资源、绕过访问限制、批量采集、后台轮询或假定“公开 URL”即代表可再分发。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
