# 客户素材需求清单知识库

Read When: 新建客户素材需求、检查图片/视频/品牌资料是否齐全、生成客户采集表、判断素材缺口或准备内容生产输入。
Owner: PAISHU 项目助手 + 内容生产负责人。
Status: active / template knowledge base。

## 范围

本库把《客户素材与资料需求清单》从单份 Word 模板拆成可检索、可维护、可导入数据库的客户素材采集知识。它描述的是“需要采集什么、为什么采集、如何判断是否合格”，不是某个具体客户的真实资料。

## 目录

- `source/`：原始 Word 与修订后的 DOCX/Markdown 交付版，作为来源证据。
- `kb/checklist-schema.md`：字段、分区和采集规则。
- `kb/rag-cards.md`：适合问答检索的原子化问答卡片。
- `metadata.yml`：知识资产元数据。
- `governance.md`：负责人、更新触发、审核和权限规则。
- `data/client_materials_knowledge.sqlite3`：本地结构化调用层。

## 可调用方式

```bash
python3 scripts/query_client_materials_kb.py --section video
python3 scripts/query_client_materials_kb.py --search "客户需要提供哪些视频素材"
python3 scripts/query_client_materials_kb.py --schema
```

SQLite 表分为三层：

- `knowledge_items`：知识资产本身及来源、版本、状态。
- `requirements`：按分区拆开的采集字段，可用于生成表单或检查缺口。
- `retrieval_cards`：问法、同义问法、规范答案和标签，可作为后续 RAG 的起点。
- `client_projects`：每个客户项目的基本信息和模板版本。
- `project_answers`：每个项目对应字段的填写值、状态、来源和备注，可用于缺口检查。

## 边界

本库不保存客户的手机号、地址、订单、账号、token、未脱敏投放数据或未授权第三方素材。具体客户项目数据应进入独立的项目数据库，并通过 `knowledge_item_id` 或 `template_version` 关联本模板。
