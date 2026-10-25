# 站酷 Skills 可复用方法库治理说明

## Read When

当要更新、引用、投影、对外分享或尝试把本资产中的方法转化为新能力时读取。

## Owner

PAISHU CDO + Knowledge Base Architect + Rule Governor。

## Update Trigger

原始 ZIP 哈希变化、来源权利结论变化、方法被证伪、风险标记变化，或需要把某一方法重写为 PAISHU-owned 能力。

## Validation

核对 88 条来源的归档/文本哈希，重跑结构化解析报告、`python3 scripts/audit_knowledge_governance.py`，并在向量投影后完成源可回溯检索抽查。

## Authority

- `knowledge-retrieval/` 中的本资产是本次重述方法的权威源；向量服务只是可重建的派生检索层。
- 外部 ZIP 是参考来源，不是 PAISHU runtime、Portable、Live 或 Current 的权威。
- 本资产不授予安装、脚本执行、远程发布、下载、登录、浏览器交互、账号访问、人格模仿、品牌使用或第三方素材使用权限。

## 允许的用法

- 以方法卡辅助任务拆解、研究、审查、计划和质量检查。
- 把已确认适配 PAISHU 的机制写成新的、独立的 PAISHU-owned 文档或能力候选。
- 在现有本地知识资产存在覆盖时，用本资产补充来源和差异，而不是覆写已有知识。

## 禁止的用法

- 将方法卡当作原始 Skill、直接安装包或可执行脚本。
- 复制来源中的第三方品牌、个人风格、素材、私人身份、登录命令、Token/密码样例、自动发布与下载流程。
- 将未核验的平台规则、效果数字、新闻、SEO 结论或电商承诺表述为 PAISHU 已验证事实。
- 将 `pua` 的羞辱、强迫或无限坚持逻辑，或 `colleague-skill` 的人格/关系模拟内容引入任何 PAISHU 工作流。

## 生命周期

1. 当来源 ZIP 的 SHA-256 变化时，先重新生成 intake 清单并比较差异。
2. 新/变更来源先进入 `00_INBOX`；结构异常、许可证不明、脚本复杂或外部动作显著的来源保持 `review` 或 `hold`。
3. 仅把安全重述方法写入 `kb/`；原始实现仍留在外部来源路径。
4. 需要 runtime 采用时，另行做授权、许可证、重叠、生命周期、Portable-first 和验证审查。

## 待审核

- 【待审核】88 个来源均带同一份 PAISHU 专有许可证；如需复制、分发、安装、公开传播或商业化，必须另行提供和核验相应授权，不能由本方法库推定。
- 【待审核】带脚本/CLI/浏览器/发布/下载能力的来源是否存在供应链或权限风险。
- 【待审核】17 个外部动作或敏感模式来源是否有可被当前 PAISHU 机制安全替代的独立方法核。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->
