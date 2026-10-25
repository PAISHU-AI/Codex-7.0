# 国漫 3D 风格分镜提示词 SOP

Read When: 需要把剧情、故事梗概或人物动作转成风格化 3D 分镜提示词、镜头清单或视觉叙事 prompt 时读取。

Owner: PAISHU Content / Creative Owner + Knowledge Base Architect。

Update Trigger: 图片/视频生成路径、GPT-Image-2 still-image 规则、镜头字段、风格边界或版权风险规则变化时更新。

Validation: 如果用于静态图生成，必须走当前 GPT-Image-2 still-image system；如果用于视频或外部平台，能力声明必须另行核验。

## 资产说明

本资产由 AI 导出对话 `AIEXP-20260727-CONV-0198` 脱敏提炼而来。源对话围绕国漫 3D 风格、分镜、角色动作、镜头语言和视觉提示词展开。本资产抽象为通用“剧情到镜头”SOP，不保留具体项目剧情、人物设定或平台参数。

## 文件结构

- `source/source-reference.md`：脱敏来源说明。
- `source/extraction-pack-reference.md`：候选包引用。
- `kb/storyboard-prompt-sop.md`：SOP 正文。
- `kb/rag-cards.md`：检索友好卡片。
- `metadata.yml`：治理元数据。
- `governance.md`：维护、权限和复审规则。

## 当前状态

`review / confidential / 已脱敏`。未同步向量，未调用图片或视频生成，未修改 Portable/Live。
