# 电商经营 RAG 中枢

Read When: 检索电商知识、为内容生产做知识门禁、确认哪个源资产负责某个问题时。
Owner: PAISHU Knowledge Steward + Knowledge Base Architect。
Update Trigger: 电商资产、路径、生命周期对象、状态、检索问法或治理边界变化。
Validation: 主索引覆盖全部电商资产；Q&A 自包含；生命周期问题能返回对象、阶段、证据与决策边界；所有结果能回溯源文件；`paishu-global-v2` 烟测通过。

## 定位

这是检索导航和问答种子，不是新的电商编排 Skill，也不是事实权威。命中后必须读取被指向的源资产。

## 入口

- `kb/knowledge-index.md`：知识域与文件路由。
- `kb/rag-qa-seeds.md`：真实口语问法种子。
- `source/source-map.md`：源资产关系。
