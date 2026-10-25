---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-94-LOCAL-AI-CLI-INSTALL-TROUBLESHOOTING-SOP-LOCAL-AI-CLI-INSTALL-TROUBLESHOOTING-0D361D407B76"
knowledge_id: "KB-94-LOCAL-AI-CLI-INSTALL-TROUBLESHOOTING-SOP-LOCAL-AI-CLI-INSTALL-TROUBLESHOOTING-0D361D407B76"
title: "Local AI CLI Install Troubleshooting SOP"
version: "1.3"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-28"
review_due_at: "2026-09-17"
effective_until: null
tags: ["npm", "CLI安装", "本地排障", "模型下载", "JD-94", "confidential", "待复核"]
supersedes: "10_知识文档_KB/local-ai-cli-install-troubleshooting-0d361d407b76__20260930.md"
superseded_by: null
---

# Local AI CLI Install Troubleshooting SOP

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/94-系统运行质量验证与迁移/local-ai-cli-install-troubleshooting-sop`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

安装排障区分运行时版本、prefix、权限、网络和模型资源；不默认sudo或直接改全局环境。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# Local AI CLI Install Troubleshooting SOP

## 1. 先判断问题层级

- 官方安装方式是否已过期。
- Node/npm 是否由系统包管理器、nvm、Homebrew 或手工安装混用。
- 报错是权限、cache、网络、缺目录、架构不匹配，还是模型下载失败。
- 是否涉及需要登录、API key、token 或付费授权的工具。

## 2. npm 权限排障顺序

1. 读取当前官方安装文档，不使用旧对话命令。
2. 查看 `node -v`、`npm -v`、`npm config get prefix`。
3. 判断全局 prefix 是否落在系统目录。
4. 优先改用用户级 Node 管理方式或官方推荐安装方式。
5. 避免用 `sudo npm install -g` 作为默认修复。
6. cache 报 root 权限时，先确认 cache 路径和所有者，再决定是否修复。

## 3. setup.md / 模型下载排障

- 先确认 setup.md 的项目来源和版本。
- 区分代码安装、模型权重下载、推理依赖和 demo 资源。
- 大文件下载失败先检查磁盘、网络、权限、镜像源和断点续传。
- 不把第三方模型下载进 PAISHU portable runtime。
- 不记录私有下载 token。

## 4. 交付模板

```text
问题层级：
当前环境：
官方文档版本：
最小复现命令：
报错类别：
建议修复：
不建议动作：
验证方式：
```

## 5. 边界

本 SOP 只沉淀排障顺序。实际安装、联网下载、改 npm 全局配置或删除 cache 都需要当前任务授权和平台权限。

## Evidence and source mapping

- Legacy KB: `kb/local-ai-cli-install-troubleshooting.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:42935f9e502c3fa9056e76845fa89ce4f95b076acbbe1e6f65a713930cc74f28 freshness_status=pending_review supersedes=10_知识文档_KB/local-ai-cli-install-troubleshooting-0d361d407b76__20260930.md superseded_by=none -->
