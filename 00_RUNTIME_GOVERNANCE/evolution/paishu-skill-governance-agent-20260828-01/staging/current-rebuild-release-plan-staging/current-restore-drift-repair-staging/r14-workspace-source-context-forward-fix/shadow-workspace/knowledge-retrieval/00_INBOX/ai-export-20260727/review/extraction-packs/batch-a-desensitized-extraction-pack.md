# Batch A 脱敏提炼候选包 - 2026-07-27

## Read When

从 `AIEXP-20260727` 的 Batch A 候选中决定哪些内容进入正式知识库分类时读取。

## Owner

项目助手 + Knowledge Base Architect + 主持人。

## Update Trigger

用户确认候选、最小原文复核完成、正式生成 SOP/案例/研究/治理资产或发现敏感风险时更新。

## Validation

本文件只使用脱敏索引和候选卡片信息，不包含原始消息正文、账号字段、thinking 正文、tool result 正文或附件正文。旧对话中的平台、模型、工具和 runtime 判断均标为 `待审核`，不得作为当前事实。

## Batch A 总结

Batch A 原本按 `runtime_skill_governance` 初筛，但二次路由后发现只有 1 条适合继续作为 Skill / 治理候选，另外 9 条应改走提示词、多媒体工作流、运营案例或内容生产 SOP 方向。

Batch A 已按 4 个高价值方向完成正式 review 资产提炼：

- Skill 生产与治理方法：只保留可复用结构，必须对照当前 PAISHU Portable Runtime。
- 视频/多媒体提示词工程：提炼为 Prompt/SOP 结构，不写成 runtime 规则。
- 营销内容与长图生成流程：提炼为内容生产方法论或案例。
- AIGC 培训运营材料：如保留，必须去除机构、人员、课程活动的敏感细节。

## 候选提炼清单

| ID | 建议类型 | 建议正式落点 | 保留价值 | 当前状态 |
|---|---|---|---|---|
| `AIEXP-20260727-CONV-0217` | Skill 设计候选 | `10_GOVERNANCE/skill-factory-lifecycle-review/` | 可提炼 Skill 工厂化流程、包结构、验证门禁 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0235` | Skill 架构治理候选 | `10_GOVERNANCE/skill-architecture-patterns-review/` | 可提炼 Skill 多文件架构、主控制器与参考附件边界 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0236` | 视频提示词方法论 | `02_SOP/video-generation-prompt-director-framework/` | 可提炼视频生成模式、镜头语言、参考图/音频处理框架 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0245` | 营销内容 Skill/Prompt 系统 | `10_GOVERNANCE/commercial-multimedia-skill-system-review/` | 可提炼商业内容生产 Skill 包设计经验 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0198` | 国漫 3D 分镜提示词 | `02_SOP/guoman-3d-storyboard-prompt-sop/` | 可提炼分镜、镜头、风格约束、剧情转视觉流程 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0211` | 长图营销提示词融合 | `02_SOP/structured-long-image-marketing-prompt-framework/` | 可提炼多智能体提示词融合、布局 JSON、长图模块化设计 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0244` | 角色编排框架 | `06_RESEARCH/antigravity-role-orchestration-framework-review/` | 可提炼角色/任务/约束/输出框架，但平台语境需重新核验 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0259` | 方案审查方法 | `02_SOP/ai-project-proposal-review-sop/` | 可提炼 AI 项目方案审查维度与落地化改写流程 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0156` | AIGC 培训传播案例 | `05_CASES/aigc-training-promotion-writing-case/` | 可提炼培训项目传播结构，但机构/活动信息需脱敏 | `extracted_to_review_asset` |
| `AIEXP-20260727-CONV-0157` | 招生运营 SOP | `02_SOP/online-course-enrollment-assistant-ops-sop/` | 可提炼线上课程招生、助教协作、运营文档结构 | `extracted_to_review_asset` |

## 候选卡

### AIEXP-20260727-CONV-0217

元数据：{id: AIEXP-20260727-CAND-0217 | owner: PAISHU | status: extracted_to_review_asset | source: conversations.json#record_index_0217 | tier: confidential | confidence: 中}

- 主题：Skill 工厂化创建与治理。
- 可复用内容：Skill 包结构、创建流程、审核步骤、交付边界、验证清单。
- 建议提炼形态：治理候选卡 + Skill lifecycle SOP。
- 必要验证：必须对照当前 `portable-runtime/.codex/skills/` 和已安装 skill 治理规则；旧对话不能覆盖当前 Portable 权威。
- 风险：含大量附件和工具输出；tool result 不可直接作为事实；存在 runtime drift 风险。
- 推荐动作：已生成 `10_GOVERNANCE/skill-factory-lifecycle-review/` review 资产；不进入 runtime mutation。

### AIEXP-20260727-CONV-0235

元数据：{id: AIEXP-20260727-CAND-0235 | owner: PAISHU | status: review | source: conversations.json#record_index_0235 | tier: confidential | confidence: 中}

- 主题：Skill 多文件架构与 skill-writer 升级模式。
- 可复用内容：`SKILL.md` 主控制器、次级参考文件、引擎/示例结构、ZIP 与文件夹交付边界。
- 建议提炼形态：Skill 架构模式审查资产。
- 必要验证：任何 runtime 使用前必须对照当前 Portable Runtime、项目规则和治理脚本；旧对话不能覆盖当前 Portable 权威。
- 风险：含大量附件、工具输出和历史 Skill 生成内容；不可直接安装或推广。
- 推荐动作：已生成 `10_GOVERNANCE/skill-architecture-patterns-review/` review 资产；不进入 runtime mutation。

### AIEXP-20260727-CONV-0236

元数据：{id: AIEXP-20260727-CAND-0236 | owner: PAISHU | status: review | source: conversations.json#record_index_0236 | tier: confidential | confidence: 中}

- 主题：全能视频艺术提示词系统。
- 可复用内容：镜头语言、参考图模式、视频编辑、音频/卡点、延长、一镜到底等提示词分面。
- 建议提炼形态：视频提示词导演 SOP + RAG 卡片。
- 必要验证：平台功能与模型名必须刷新核验；旧提示词只作为结构素材。
- 风险：涉及具体外部视频平台与生成能力，时效性强。
- 推荐动作：已生成 `02_SOP/video-generation-prompt-director-framework/` review 资产；外部平台能力仍需使用前核验。

### AIEXP-20260727-CONV-0245

元数据：{id: AIEXP-20260727-CAND-0245 | owner: PAISHU | status: extracted_to_review_asset | source: conversations.json#record_index_0245 | tier: confidential | confidence: 中}

- 主题：AI 营销内容 Skill 系统。
- 可复用内容：商业内容生成流程、Skill 包设计、营销素材生产链。
- 建议提炼形态：商业内容生产 Skill 设计案例。
- 必要验证：与当前 `content-strategy-master -> ad-copywriter -> GPT-Image-2 vertical` 链路比对，避免重复或冲突。
- 风险：可能含旧 Skill 设计和外部 AI 语境，不可直接安装或覆盖现有 Skill。
- 推荐动作：已生成 `10_GOVERNANCE/commercial-multimedia-skill-system-review/` review 资产；与当前商业内容链路比对后才能复用。

### AIEXP-20260727-CONV-0198

元数据：{id: AIEXP-20260727-CAND-0198 | owner: PAISHU | status: extracted_to_review_asset | source: conversations.json#record_index_0198 | tier: confidential | confidence: 中}

- 主题：国漫 3D 风格分镜提示词。
- 可复用内容：从剧情到分镜、镜头类型、光效、动作、风格约束的转换框架。
- 建议提炼形态：分镜提示词 SOP 或视觉叙事研究卡。
- 必要验证：如果用于图片生成，必须走当前 GPT-Image-2 still-image 体系；如果用于视频，需单独标明外部平台待审核。
- 风险：可能包含具体风格、人物、剧情素材，需要去版权和去项目语境。
- 推荐动作：已生成 `02_SOP/guoman-3d-storyboard-prompt-sop/` review 资产；生成执行仍需走当前图片/视频治理路径。

### AIEXP-20260727-CONV-0211

元数据：{id: AIEXP-20260727-CAND-0211 | owner: PAISHU | status: extracted_to_review_asset | source: conversations.json#record_index_0211 | tier: confidential | confidence: 中}

- 主题：长图营销提示词与多智能体融合。
- 可复用内容：多段内容布局、视觉模块、JSON 约束、长图生成流程。
- 建议提炼形态：长图营销内容生产 SOP。
- 必要验证：外部引擎名称、JSON schema、生成限制均不可当成当前事实。
- 风险：涉及外部生成引擎与平台能力；需要抽象为 PAISHU-owned 方法。
- 推荐动作：已提炼为 `knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`，当前正式资产状态为 `review`。

### AIEXP-20260727-CONV-0244

元数据：{id: AIEXP-20260727-CAND-0244 | owner: PAISHU | status: extracted_to_review_asset | source: conversations.json#record_index_0244 | tier: confidential | confidence: 低}

- 主题：角色编排框架。
- 可复用内容：角色、任务、约束、工具/Skill、输出契约框架。
- 建议提炼形态：低置信度角色编排研究卡。
- 必要验证：标题涉及外部产品语境，需确认是否仍有价值。
- 风险：摘要显示是续接旧任务，缺少完整上下文；含工具/thinking 风险。
- 推荐动作：已生成 `06_RESEARCH/antigravity-role-orchestration-framework-review/` review 资产；外部产品语境和能力声明使用前必须重新核验。

### AIEXP-20260727-CONV-0259

元数据：{id: AIEXP-20260727-CAND-0259 | owner: PAISHU | status: review | source: conversations.json#record_index_0259 | tier: confidential | confidence: 中}

- 主题：三人电商短视频 AI 项目方案审查。
- 可复用内容：项目方案审查维度、执行策略反馈、AI 短视频生产协作框架。
- 建议提炼形态：AI 项目执行方案审查 SOP。
- 必要验证：项目事实、人员结构、商业判断不得直接公开；应抽象为方法。
- 风险：可能包含具体项目代号、策略和人员信息。
- 推荐动作：已生成 `02_SOP/ai-project-proposal-review-sop/` review 资产；具体项目事实不作为案例公开。

### AIEXP-20260727-CONV-0156

元数据：{id: AIEXP-20260727-CAND-0156 | owner: PAISHU | status: extracted_to_review_asset | source: conversations.json#record_index_0156 | tier: confidential | confidence: 中}

- 主题：AIGC 培训项目传播材料。
- 可复用内容：培训项目传播文案、活动定位、报名/课程推广结构。
- 建议提炼形态：AIGC 培训传播案例。
- 必要验证：机构、活动、地名、赛事、课程信息都应脱敏或确认可公开。
- 风险：源材料含具体机构和活动名称，正式资产不保留原专名。
- 推荐动作：已生成 `05_CASES/aigc-training-promotion-writing-case/` review 资产；公开复用前需另行授权与事实核验。

### AIEXP-20260727-CONV-0157

元数据：{id: AIEXP-20260727-CAND-0157 | owner: PAISHU | status: extracted_to_review_asset | source: conversations.json#record_index_0157 | tier: confidential | confidence: 中}

- 主题：招生运营与助教协作指南。
- 可复用内容：线上课程招生流程、区域助教协作机制、运营文档结构。
- 建议提炼形态：线上课程招生与助教运营 SOP。
- 必要验证：课程项目、组织和协作对象需脱敏。
- 风险：可能包含具体机构、地域、活动和协作细节。
- 推荐动作：已生成 `02_SOP/online-course-enrollment-assistant-ops-sop/` review 资产；具体机构、活动、区域和人员信息不复用。

## 推荐正式提炼顺序

1. `AIEXP-20260727-CONV-0217`：已提炼为 `10_GOVERNANCE/skill-factory-lifecycle-review/`。
2. `AIEXP-20260727-CONV-0211`：已提炼为 `02_SOP/structured-long-image-marketing-prompt-framework/`。
3. `AIEXP-20260727-CONV-0236`：已提炼为 `02_SOP/video-generation-prompt-director-framework/`。
4. `AIEXP-20260727-CONV-0259`：已提炼为 `02_SOP/ai-project-proposal-review-sop/`。
5. `AIEXP-20260727-CONV-0157`：已提炼为 `02_SOP/online-course-enrollment-assistant-ops-sop/`。
6. `AIEXP-20260727-CONV-0235`：已提炼为 `10_GOVERNANCE/skill-architecture-patterns-review/`。
7. `AIEXP-20260727-CONV-0245`：已提炼为 `10_GOVERNANCE/commercial-multimedia-skill-system-review/`。
8. `AIEXP-20260727-CONV-0198`：已提炼为 `02_SOP/guoman-3d-storyboard-prompt-sop/`。
9. `AIEXP-20260727-CONV-0244`：已提炼为 `06_RESEARCH/antigravity-role-orchestration-framework-review/`，仍为低置信度研究资产。
10. `AIEXP-20260727-CONV-0156`：已提炼为 `05_CASES/aigc-training-promotion-writing-case/`。

## 暂缓项

- `AIEXP-20260727-CONV-0244`：已保留为低置信度研究卡；外部产品语境仍需使用前核验。
- 涉及具体外部平台、模型、机构或活动专名的条目：必须二次脱敏和事实核验。

## 未执行事项

- Batch A 10 条均已生成正式 review 资产。
- 未写入 PAISHU 长记忆。
- 未同步 `paishu-global-v2`。
- 未修改 Portable / Live Runtime。
