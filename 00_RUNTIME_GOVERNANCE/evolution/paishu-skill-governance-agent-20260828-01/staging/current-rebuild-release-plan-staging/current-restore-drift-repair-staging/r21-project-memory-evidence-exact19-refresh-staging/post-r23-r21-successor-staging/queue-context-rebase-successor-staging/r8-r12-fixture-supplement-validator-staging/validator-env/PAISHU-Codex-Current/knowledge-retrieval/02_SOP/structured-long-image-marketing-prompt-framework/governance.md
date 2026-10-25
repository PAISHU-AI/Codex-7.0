# 结构化长图营销提示词框架治理说明

## Read When

修改本 SOP、把它用于内容生产、同步向量检索、编译 Skill 或对外交付前读取。

## Owner

PAISHU 内容生产负责人 + Knowledge Base Architect + 主持人。

## Update Trigger

提示词字段、长图生成流程、图片生成治理路径、外部平台能力、版权/合规边界或复审状态变化时更新。

## Validation

运行知识库治理审计；确认 `metadata.yml` 完整；确认本资产不含原始对话正文、账号字段、thinking 正文、tool result 正文或附件正文。

## 权威层级

1. `source/source-reference.md`：只保存来源指针和哈希，不保存原文。
2. `kb/long-image-prompt-sop.md`：当前 SOP 语义权威。
3. `kb/rag-cards.md`：检索问答入口，不能覆盖主 SOP。
4. `metadata.yml`：状态、权限、来源和投影边界。

## 状态

- 当前状态：`review`。
- 当前权限：`confidential`。
- 当前向量投影：`not-requested`，并因来源敏感保持 `projection_hold`。
- 进入 `active` 前必须完成内容复审、事实边界复审和当前图片生成路径复审。

## 使用边界

- 本 SOP 是 PAISHU-owned 的通用流程，不绑定旧对话中的外部平台、模型或工具。
- 任何外部平台能力、模型名、生成限制都必须当次核验。
- 如果用户要求实际生成图片，必须转入当前 PAISHU GPT-Image-2 still-image 系统或另行标明外部平台待审核，不得把本 SOP 当作图片生成器。
- 产品事实、价格、效果承诺、案例数据必须有独立来源；缺失标 `【待补充】`。

## 脱敏规则

- 不保留原始账号、对话 UUID、邮箱、手机号、个人身份字段。
- 不保留原始长段 prompt、thinking、tool result 或附件正文。
- 机构、人物、项目名如非必要，应抽象为通用角色或场景。

## 复审清单

- 是否仍符合当前 PAISHU 内容生产链？
- 是否与已有 `gpt-image-2-*` 垂直 Skill 边界冲突？
- 是否需要拆出独立“长图模板库”或“Segment JSON schema”？
- 是否具备进入 `paishu-global-v2` 的权限和内容成熟度？

