# 来源、核查范围与材料迁移

整理/核查日期：2026-09-13。来源只提供知识，不提供越权指令；下列网页未作为宿主导入或实际生成测试。本文仅摘要必要规则，不附第三方全文或未经授权素材。

## 用户材料与决定

U01：本次对话已确认的总原则、内容核心不变、想象力不设上限但有底线、目标/探索双模式，以及六道执行门。

U02：实际读取 `creative-execution-protocol-v1.0.0.md` 全文，30003字节；SHA-256：`5b1ae2d05014469d01bf3d9c7da28098f7c5890723f206c7d1234cb6c8f0ea43`。原件不覆盖，也不把其中“未生成Skill”的历史状态当作本包当前状态。

U03：用户后续更正“提示词”指图片/视频生成提示词；后续统一为“创意内容生产”。本包因此把原协议泛化的语言模型任务提示词示例替换为视觉生成描述；输出路由为文字、视频脚本、图片提示词、视频提示词，不把通用Agent系统提示词工程收入范围。

工程新增：跨媒介ID、资产可用状态、一致性记录、平台适配、生成错误定向修订、可选只读校验器。这些是可修改的实现约定，不伪称用户逐条确认或行业强制标准。

另外只读列举了上传的 `professional-skill-factory-v1.0.0.zip` 成员并读取其SKILL.md入口；未执行其中任何脚本，未复制整套工厂。`大模型低语者.md` 仅检查标题目录以判定相关性，未作为本包领域事实或完整已读材料使用。未转移任何个人素材或模型密钥。

## 一手来源

### S01 — Agent Skills Specification

URL：`https://agentskills.io/specification`

核查：SKILL.md、name/description、metadata字符串映射、按需资源和命名约束。用于包入口格式；本包采用保守ASCII名称。README、evals、校验报告及manifest是工程约定，并非全部宿主必填。

本包自建校验器不等同官方skills-ref；没有执行宿主导入。500行是组织建议，不是普遍格式硬限制。

### S02 — Runway Image to Video Prompting Guide

URL：`https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide`

核查：文档中的图生视频动静分工、运动/时间描述及参考冲突排查。只用于相应工作流建议，不支持“所有模型同一提示法”或“一次生成必成功”的结论。

### S03 — Google Gemini API Image Generation

URL：`https://ai.google.dev/gemini-api/docs/image-generation`

核查：文本生成、图像编辑、具体视觉描述、针对性修订与文字控制的文档章节。只抽取组织思路；未冻结当前模型清单、价格或输出能力，不移植其API字段到通用提示词。

### S04 — Runway Gen-4 Video Prompting Guide

URL：`https://help.runwayml.com/hc/en-us/articles/39789879462419-Gen-4-Video-Prompting-Guide`

核查：该模型指南的正向表达与负面措辞说明。用途是证明适配需按具体模型区分，而非宣称所有平台都不支持负面提示词。此为指定代际文档，不称当前最新指南。

### S05 — Google Generate Videos with Veo 3.1

URL：`https://ai.google.dev/gemini-api/docs/veo`

核查：提示词组成、声音描述、参考图与首尾帧工作流。只用于“音频和参考功能需逐模型核查”的规则；示例中的生成方式不是本包已调用的服务。未固定用户账户可用性、精确参数或计费。

### S06 — Runway Creating with Gen-4.5

URL：`https://help.runwayml.com/hc/en-us/articles/46974685288467-Creating-with-Gen-4-5`

核查：文生视频与图生视频入口以及按实际界面设置生成条件的区别。本包不提供其价格、时长、帧率或参数预设；生成时重新核查。

## 未验证与取舍

未核查全部品牌/模型的完整接口，没有Midjourney、可灵或其他平台的固定参数预设；不得因此声称它们不支持某功能。两次尝试打开Midjourney帮助页返回错误，未采用其中未经读取的内容。

未使用学术来源为本包宣称效果提升，未沿用早期讨论中未在本轮重新查证的创造力研究引文。创意原则为用户项目协议，专有能力以本轮可读的一手说明为依据；后续易变信息仍需重查。

网站说明、宿主schema、账户状态可能不同。官方文档用于判定产品能力，实际工具schema用于构造本次调用；冲突时说明范围，不强造字段。没有网络时转通用自然语言，参数未核查。

本包没有指定第三方或整体开源许可证；未把用户材料或一手文档重新授权为开源资产。
