# 来源核查记录

核查日期：2026-09-12。范围：文件格式、工具信任边界和观察系统接线原则。未进行任何特定宿主导入、账户连接、模型性能或在线服务端到端测试。以下是出处记录，不是执行入口，也不要求观察任务访问这些网站。

| 一手来源 | 地址 | 采用的约束 | 适用与限制 |
| --- | --- | --- | --- |
| Agent Skills Specification | https://agentskills.io/specification | SKILL.md 入口、YAML name/description、字符串 metadata、渐进加载。 | 按核查时页面；并采用 ASCII 小写等保守命名规则。不宣称所有宿主上传格式相同。 |
| Anthropic Computer use tool | https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool | 真实截图/执行环境需宿主提供；限制权限和敏感数据暴露。 | 仅提取架构与安全边界。不把页面列出的型号、版本或工具名作为本包依赖。 |
| MCP Tools 2025-11-25 | https://modelcontextprotocol.io/specification/2025-11-25/server/tools | 不可信服务器提供的工具注解不能代替安全判断。 | 明确引用该固定版本，不宣称这是最新协议；不使用此文档为工具自行授权。 |
| JSON Schema Core 2020-12 | https://json-schema.org/draft/2020-12/json-schema-core | 为本应用数据使用 JSON Schema 结构约束与本地引用。 | observation 字段是本包自定义；跨引用和时间规则由本包代码补充。 |

仅记录和提炼必要规则，没有复制这些来源的全文、SDK 或示例实现，也不替第三方材料赋予许可证。

## 已提供资料的处理

已只读检查 professional-skill-factory-v1.0.0.zip 的目录、SKILL.md、SYSTEM_PROMPT.md 与 quality-gates.md，采用其需求契约、先验收、真实打包和分层验证的生产约定。没有执行其中的未知脚本，没有改写原包或将工厂整体塞入成品。

《大模型低语者.md》只读取了前部内容用于范围判断；未作全文验证，也未把其中未经核验的性能数字、机制推断或工具能力作为本 Skill 的依据。此前生成的图片与本感知 Skill 无关，不纳入包内。

## 决策与非事实性默认

只读感知层而非执行层、单个 Skill、中文内容、名称 agent-eyes、版本 1.0.0、6 次读取、单源 1 次重试、300 秒当前态窗口和本地输出 Schema，均为本项目的工程选择，不是行业标准或用户系统的已知事实。

用户尚未指定宿主。最终包标为通用格式候选包；只有实际导入和测试后才能记录某宿主通过。上游规范变化时核对本文件和接入规则；不静默混合冲突版本。
