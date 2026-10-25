# 业态知识库与 Skill 验证记录

Read When: 判断本资产是否可以检索、分发或进入后续向量发布时。
Owner: PAISHU Knowledge Steward + Rule Governor.
Update Trigger: 源知识、Skill 内容、分发包或向量投影状态变化。
Validation: 重新运行本页列出的本地检查，并记录新的包哈希和治理 findings。

## 2026-08-05 本地验证

- 知识闭环验证：通过，`ok=true`。
- 元数据完整性：84/84 完整。
- Skill 结构验证：通过。
- Next-Read 导航：6 个 Markdown，5 个链路文档全部从 `SKILL.md` 可达；0 断链、0 孤儿。
- 长度纪律：`SKILL.md` 与 4 个必读 references 全部合规。
- 图谱验证：`N/A — AP-10 exemption`；小型关系稀疏知识采用扁平渐进式引用。
- 分发包：10 个文件，ZIP magic 为 `PK\x03\x04`，`unzip -t` 无错误。
- 分发包 SHA-256：`4b2ca9949454378f4cb1b4cd4b19eeb5296f7cdeca499bb29be6207da85d6d62`。
- 三类检索路径抽测：定义型、对比型、纠错型均能从根索引到达相应受控答案与来源说明。
- 向量服务健康：通过；服务状态 `ok`。

## 未执行的派生发布

知识治理只读审计仍报告 2 个 `KG-SOURCE-HASH-MISMATCH`。它们对应本次补充交叉口径的两个既有源资产：

1. `06_RESEARCH/paishu-business-methodology/`
2. `06_RESEARCH/ecommerce-operating-methodology/`

原因是源知识已经更新，而 `vector-publish` manifest 仍保留更新前的资产树哈希。本次没有运行会整体重建派生发布根的脚本，也没有执行 `paishu-kb ingest`；这两步需进入独立、明确授权的向量发布流程。当前 `.skill` 的本地结构与分发验证不受该派生投影滞后影响，但不能声称向量库已经包含新口径。

<!-- PAISHU_META updated_at=2026-08-05T23:04:36+08:00 last_verified_at=2026-08-05T23:04:36+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
