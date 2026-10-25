---
name: paihang-wechat-draft-publishing-adapter
description: 在用户完成一次交互式公众号登录后，将明确提供的内容整理并保存到公众号草稿箱，或对用户已授权资源执行下载。仅限草稿和下载，不公开发布、群发、删除或修改账号设置。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> WeChat Draft Publishing Adapter

## 会话与凭据

首次登录由用户在本机浏览器亲自扫码、输入验证码并完成平台确认。之后仅复用同一主机受控浏览器会话；不读取、打印、复制或写入 Cookie、令牌、二维码、账号资料到 Portable、项目、日志或交付包。会话失效即停止并请求用户重新登录。

## 每次执行的前置条件

用户需明确给出本次内容来源、标题/封面/正文或下载 URL、目标动作（创建草稿或下载）及目标公众号。先预览可见内容和外链处理，再执行；只允许保存为草稿。公开发布、群发、删除草稿、账号设置、权限变更和后台定时均禁止。

## 结果回执

记录不含凭据的草稿标题、时间、目标账号的用户可见名称和成功/失败状态。下载只针对用户拥有或明确获权的资源，并保存到用户指定的本地目录；不规避平台限制或风控。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
