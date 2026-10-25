# 官方来源记录

核查日期：2026-09-12。这里记录本次实际读取的官方页面及适用范围，不保证它们在未来保持不变。没有声称本包获得任何厂商认证。

## S1｜Agent Skills Specification

提供目录、SKILL.md、元数据、可选资源、相对引用与渐进式加载的格式依据。

```text
https://agentskills.io/specification
```

## S2｜Anthropic：Skill authoring best practices

用于精简内容、任务自由度、分层资源、示例、评估与迭代原则。具体产品附加限制不能擅自扩大为通用标准。

```text
https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
```

## S3｜OpenAI：Build skills

用于核实本地 Skill 的结构、触发方式、Codex 本地发现目录，以及独立 Skill 与插件分发的区别。本次官方入口重定向到 ChatGPT Learn 页面。

```text
官方入口：https://developers.openai.com/codex/skills
读取页面：https://learn.chatgpt.com/docs/build-skills
```

## S4｜Anthropic：Use skills in Claude

用于核实自定义 Skill 文件夹的 ZIP 上传方式、入口和运行前提。具体账户可用性与管理员设置仍取决于用户环境，未替用户实测。

```text
https://support.claude.com/en/articles/12512180-use-skills-in-claude
```

## S5｜Anthropic：Evaluation and iteration

来源为 S2 的评估章节，用于区分基线、场景设计、真实执行与效果评估。不是另一个独立证据源。

```text
https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices#evaluation-and-iteration
```

## 适用与版权边界

本工厂的六场景起步要求、文件过滤、文件上限、打包脚本和报告结构是本包的设计决定，不是对厂商规范的引用。本包未附带官方文档全文或第三方程序，不代表用户已授权公开分发其输入资料。未来任务有“最新”要求时，应重新核查相关官方来源。

## S6｜Next-Read 3.0 的装载依据

核查日期：2026-09-25。再次读取S1及Agent Skills客户端实现指南：https://agentskills.io/client-implementation/adding-skills-support 。支持名称/描述发现和按需读入口/资源的设计；Next-Read字段、返回栈、9条路由和8次兜底上限为本套件工程约定，不是厂商通用接口。具体宿主导入/联动未实测。
