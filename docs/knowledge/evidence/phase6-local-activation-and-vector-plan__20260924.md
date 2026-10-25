# PAISHU 知识库第六阶段本地激活与向量计划

## 已完成的本地治理

- 知识库负责人：PAISHU。
- 执行依据：PAISHU 在收到3份精确本地计划及摘要后回复“继续”；本次执行绑定计划 `842e51db2b980d150f919bb0804119b32d8b73e140dc31d3d5f51c514b1bbc62`。
- 精确激活3份：2份 internal、1份 confidential local-only；弃用0份，其余14份本批候选保持 review。
- 全库状态：90 active / 661 review / 12 deprecated → 93 active / 658 review / 12 deprecated；总数763不变。
- 改动范围：3份正式Markdown治理元数据与迁移说明、所属资产的 KNOWLEDGE_INDEX / VERSION_INDEX / TAG_INDEX，以及由此派生的全局治理目录，共17个文件。
- 核心知识正文、原件、SOURCE_INDEX、knowledge_id和access tier保持不变。
- 本地执行回执：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase6-governance/LOCAL_GOVERNANCE_RECEIPT.json`。

## 验证

- 3份文档均与计划预期post SHA-256一致；其余14份候选与冻结前态哈希一致。
- 全库Markdown-first验证：80资产、848来源、763知识文档、320索引、错误0。
- G10只读审计：`ok=true`，Finding 0，Repair Plan 0；当前78份向量清单与数据库同步。
- 向量服务健康：1个集合、78份启用文档、1323份禁用文档、25182个切片；confidential向量启用0。
- 当前向量审计清单 SHA-256：`f3c62dad302f8773654bdcfea246100c75957678ad9dcc1b875a2ceaa4b9dc4c`。

## 下一道向量计划

- 计划摘要：`27eead5d0fd305f1a050dea29244ed90cce8835d2fe99cdf7c36c7f9f560fffa`。
- 目标集合：`paishu-global-v4-siliconflow-qwen3-text06b`，SiliconFlow / `Qwen/Qwen3-Embedding-0.6B` / 768维。
- 精确目标：本阶段新增激活的2份 internal；数据库中这两个 external_id 当前均不存在。
- 排除：本阶段1份 confidential，保持local-only。
- 前态enabled 78；计划后态enabled 80；既有78份须保持启用且内容不变。
- 写入前须新建并验证PostgreSQL CUSTOM备份；写入后须完成80份全量对账、G10零Finding与exact/hybrid/semantic检索验收。
- 当前权限：计划已冻结，尚未执行向量写入、数据库变更或Provider调用。
- 计划文件：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase6-governance/VECTOR_AUTHORIZATION_PLAN.json`。

## 剩余review处理

658份review中仍包含559份健康行业报告转写材料。原始PDF可用性、旧指纹与当前PDF字节差异，以及知识蒸馏缺口记录在阶段6 `BACKLOG_DIAGNOSTIC.md`；这559份不包含于本次向量计划。

<!-- PAISHU_META updated_at=2026-09-24 last_verified_at=2026-09-24 authority_scope=project source_hash=842e51db2b980d150f919bb0804119b32d8b73e140dc31d3d5f51c514b1bbc62 freshness_status=current supersedes=none superseded_by=none -->
