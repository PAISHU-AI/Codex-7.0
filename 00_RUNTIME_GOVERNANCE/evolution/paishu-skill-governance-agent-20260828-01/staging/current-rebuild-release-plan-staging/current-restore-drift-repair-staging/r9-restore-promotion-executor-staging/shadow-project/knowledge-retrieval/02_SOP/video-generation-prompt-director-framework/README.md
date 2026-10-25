# 视频生成提示词导演框架

Read When: 当你需要把一个模糊视频创意转化为可执行的视频生成提示词，并需要处理参考图、首尾帧、音频、视频延长、视频编辑、镜头运动或多素材约束时读取。

Owner: PAISHU 内容生产负责人 + 多媒体负责人 + Knowledge Base Architect。

Update Trigger: 视频生成模型能力、参考素材规则、镜头控制方法、音频/字幕边界、平台合规或 PAISHU 多媒体执行路径变化时更新。

Validation: 使用前必须核验目标平台/模型的当前能力；本资产只沉淀提示词方法论，不声明任何外部平台的实时能力事实。

## 资产说明

本资产由 AI 导出对话 `AIEXP-20260727-CONV-0236` 脱敏提炼而来。源对话围绕一个视频生成系统提示词反复迭代，最终可复用价值在于：

- 把视频生成任务先路由到合适模式，再写提示词。
- 用导演式创作内核约束视觉、镜头、声音、材质和叙事。
- 处理参考图、首尾帧、音乐卡点、视频延长、视频编辑等常见场景。
- 在输出前做冲突预判、迭代精修和质量红线检查。

## 文件结构

- `source/source-reference.md`：脱敏来源说明。
- `source/extraction-pack-reference.md`：候选包引用。
- `kb/video-generation-prompt-sop.md`：正式 SOP。
- `kb/rag-cards.md`：检索友好卡片。
- `metadata.yml`：治理元数据。
- `governance.md`：维护、权限和复审规则。

## 当前状态

`review / confidential / 已脱敏`。未同步向量，未编译 `.skill`，未修改 Portable/Live。
