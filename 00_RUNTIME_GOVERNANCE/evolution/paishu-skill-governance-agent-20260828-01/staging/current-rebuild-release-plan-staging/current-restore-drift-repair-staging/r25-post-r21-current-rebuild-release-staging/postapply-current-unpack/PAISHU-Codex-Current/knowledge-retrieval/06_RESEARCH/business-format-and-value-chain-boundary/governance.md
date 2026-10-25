# 业态知识资产治理

Read When: 修改业态定义、处理与产业链术语冲突、编译或发布本资产时。
Owner: PAISHU Knowledge Steward + Rule Governor.
Update Trigger: 源定义、冲突裁决、Skill 包、投影状态或复核结论变化。
Validation: 源哈希、定义一致性、导航检查、长度检查、包完整性和投影授权状态。

## 1. 权威与状态

- 用户原始定义 `USER-BF-20260805-001` 是本资产当前语义来源。
- `kb/01-definition-and-boundaries.md` 是面向检索和执行的标准化定义。
- 当前状态为 `review`：知识库和 Skill 已生成，但尚待用户确认标准化表述。
- 语义修改必须先改 `source/` 或形成新的受控来源，再更新 `kb/`，最后重新编译 `.skill`；分发包不能反向成为知识权威。

## 2. 冲突裁决

现有历史材料 `paishu-business-methodology/source/paragraph-evidence/paragraphs.jsonl` 中：

- `PBM-EVID-SRC-STRAT-01-0037` 使用堂食、外卖和预制菜解释不同业态，可作为辅助例证；
- `PBM-EVID-SRC-STRAT-01-0038` 把京东价值链环节称为“十个业态要素”，混合了产业链环节与业态概念。

这些记录作为历史来源证据保留，但不再承担规范定义。当前标准统一为：

> 产业链位置描述价值传递与分工；业态描述面向客户的经营组合。二者应分别判断。

若未来材料再次使用“业态”泛指业务环节，应标注为原文用语，并在标准化输出中转换为“产业链环节”“业务环节”或其他更准确的术语。

## 3. 编译策略

本资产属于小型、关系稀疏的受控概念库，核心判断节点少于 30 个。依据 AP-10 反复杂化规则，Skill 使用扁平渐进式 `references/`，不为满足形式而创建 `graph/`。因此图谱验证为 `N/A — AP-10 exemption`，但导航、长度、来源归属、案例和 ZIP 包验证仍是必需门禁。

Skill 的允许任务是定义、辨析、分类、演变分析和术语纠错；不得仅凭框架编造现实企业、行业趋势、市场数据或政策事实。

## 4. 向量投影边界

- `knowledge-retrieval/` 是源知识权威；`paishu-global-v2` 只是派生检索投影。
- 本轮只完成源资产和 `.skill` 分发包，不运行会重建发布根的脚本，也不执行 `paishu-kb ingest`。
- 向量服务健康检查已通过，但发布与摄取仍需要独立、明确的执行授权。
- 获准后应先生成受控发布文件，核对 manifest，再摄取并用“定义型、对比型、案例型”三个查询验证召回。

## 5. 复核清单

- [ ] 用户确认标准定义与“状态”的解释
- [ ] 用户确认历史冲突的裁决口径
- [x] 源定义已保留
- [x] KG2 知识结构已生成
- [x] KG3 Skill 包通过导航、长度、结构、ZIP magic、压缩完整性与 SHA-256 验证
- [ ] 向量投影获单独授权并完成

<!-- PAISHU_META updated_at=2026-08-05T23:04:36+08:00 last_verified_at=2026-08-05T23:04:36+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
