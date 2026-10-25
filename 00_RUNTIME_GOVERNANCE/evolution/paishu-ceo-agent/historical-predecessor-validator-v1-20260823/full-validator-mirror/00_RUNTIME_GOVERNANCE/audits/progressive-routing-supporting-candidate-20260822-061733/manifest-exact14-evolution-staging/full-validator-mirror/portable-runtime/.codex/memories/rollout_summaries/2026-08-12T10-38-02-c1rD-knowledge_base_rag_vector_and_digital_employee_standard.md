thread_id: 019ff58c-efc5-7923-84b3-d7f3a945c555
updated_at: 2026-08-12T18:13:18+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/08/12/rollout-2026-08-12T18-38-02-019ff58c-efc5-7923-84b3-d7f3a945c555.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# 知识库、RAG、向量检索与数字员工标准梳理及治理闭环

Rollout context: 用户先询问甲方资料接入、本地搜索与向量化边界，随后要求生成可分段发送给同事的话术和一份内部标准文档，并明确解释 RAG、向量知识库、权威源。工作区为 `/Users/hinchamtsang/GPT Codex PAISHU HONE `。

## Task 1: 甲方知识库搭建、向量化与数字员工判断标准

Outcome: success

Preference signals:

- 用户要求“我要跟我公司同事说清楚这个标准，你分段发话术给我，然后给份标准文档给我，另外还要说清楚RAG、向量知识库、权威源” -> 类似主题应同时提供可直接转发的分段话术和正式标准文档，并先统一核心术语，避免只给技术解释。
- 用户关心“什么时候做向量？什么时候做数字员工？你有一个标准吗？” -> 应给出可执行的门槛、评测指标和升级路径，而不是只说“视情况而定”。

Key steps:

- 建立四层模型：原始资料/权威源、结构化知识资产、检索投影、数字员工执行层。
- 明确甲方资料先做隔离、资料台账、来源/版本/责任人/密级/AI与向量化授权/复审日期登记，再提炼为可回溯的 FAQ、SOP、术语、产品卡和规则条目。
- 本地检索先使用规范命名、目录、全文/关键词、标签、同义词和源文件回溯；“只靠文件名”不足以构成可靠检索。
- 向量化采用“关键词 + 向量 + 元数据/权限过滤 + 回源验证”的混合检索，不把向量库当事实本体。
- 数字员工必须建立在稳定知识、明确 SOP、工具权限、审批、异常升级和审计之上，先从检索/起草开始，再逐步增加低风险、可逆动作的自动执行权限。

Reusable knowledge:

- 典型本地检索足够条件：活跃知识资产约不超过 100 个或检索单元不超过 1,500 个；用户主要使用稳定术语；30 个真实问题的关键词 Top-3 正确来源率达到约 85%。
- 建议评估向量/混合检索的触发条件：口语和同义问法导致关键词漏召回；资产超过约 100 个或检索单元超过约 1,500 个；每周检索超过约 20 次或超过 3 类角色使用；30–50 个真实问题中关键词 Top-5 正确来源率低于 90%；需要跨文档综合回答。满足任意两项再进入评估。
- 向量上线应保留关键词基线，使用至少 30–50 条真实问法；目标是 Top-5 正确来源召回率约 90%，并相对关键词基线提升约 10 个百分点。关键答案必须读取 `source_uri` 或原始文件验证。
- 数字员工试点建议同时满足：明确且高频的单一场景（约 5 次/周或 20 次/月）；SOP 常见情形覆盖约 80%；检索评测达标且可回源；读写系统、禁止动作、人工审批、回滚路径明确；业务、系统和风险/隐私负责人明确。
- 本地知识资产的推荐结构为 `knowledge-retrieval/<category>/<asset>/`，完整资产包含 `README.md`、`source/`、`kb/`、`metadata.yml`、`governance.md`。源资料权威，向量服务只是可重建派生投影。
- 甲方交付物默认不直接混入 PAISHU 自有 `knowledge-retrieval/` 或全局向量集合；只有经脱敏、去品牌化、可复用性和权限审核的通用经验，才可另行沉淀。

Failures and how to do differently:

- 第一次直接把 JSON 传给 routing policy 的 `--signals` 参数，触发 `[Errno 63] File name too long`；该脚本把参数当文件路径读取，后续应使用临时 JSON 文件或 stdin（不同脚本行为需先确认）。
- 用系统 Python 运行向量服务测试导致 `ModuleNotFoundError: dotenv/fastapi/psycopg`；实际服务依赖位于 `~/Library/Application Support/PAISHU/knowledge-service/venv/bin/python`，应使用该 venv。切换后服务测试为 17/17 通过。
- 沙箱内访问 `127.0.0.1:8765` 出现连接失败，但沙箱外只读健康检查返回 `{"status":"ok"}`；本地服务验证遇到网络隔离时，先区分沙箱假阴性与真实服务故障。
- 全局 evidence ledger 存在非知识域历史哈希旧债；本轮只追加知识域 supersession/invalidation，不应为了追求全局归零而修改无关历史证据。

References:

- `knowledge-retrieval/README.md`：权威源、RAG、当前 v4 派生投影和客户交付边界。
- `docs/knowledge/local-knowledge-base-workflow.md`：本地知识库工作流、分类、三技能链和向量投影边界。
- `/Users/hinchamtsang/.codex/skills/knowledge-base-architect/references/vector-projection-handoff.md`：源资产与向量投影职责分离、触发条件和回源验证。
- `/Users/hinchamtsang/.codex/skills/knowledge-base-architect/references/rag-optimization.md`：原子化、切块、同义问法、元数据过滤和治理优先原则。
- 当前固定三技能链：`knowledge-base-architect -> structured-text-pipeline -> paishu-vector-knowledge-service`。

## Task 2: 内部话术与标准文档交付

Outcome: partial

Preference signals:

- 用户明确要求“分段发话术” -> 输出应按可直接复制发送的段落组织，而不是只给一篇连续说明。
- 用户要求“给份标准文档”并点名 RAG、向量知识库、权威源 -> 正式文档必须包含术语定义、分层架构、接入流程、升级门槛、职责边界、验收指标和禁止事项。

Key steps:

- 已读取并核对本地知识治理、内容生产门禁、知识库架构和向量投影规范。
- 已更新项目知识治理文档，新增 Knowledge OS 2.0 旧资料人工复核覆盖说明和 30 问离线基准说明。
- 已完成 Knowledge OS 2.0 相关验证：知识闭环、源契约、91 条旧元数据人工复核、30 问离线 benchmark、Portable/Live 技能一致性及向量服务健康检查。

Failures and how to do differently:

- 证据中没有清晰显示最终向用户交付了一份独立、完整的“分段话术 + 标准文档”成品；未来应把用户要求的两类交付物作为显式最终产物，分别命名并提供路径或全文，不要让后续治理闭环取代原始交付。
- 30 问 benchmark 结构验证通过，但生产指标仍是 `not_run`；不能把离线结构验证描述成真实 Recall@5、MRR 或 NDCG 结果。

Reusable knowledge:

- Knowledge OS 2.0 将新/实质更新的检索单元区分为 `fact`、`judgment`、`action`；旧资产缺失 `knowledge_types`、有效期和关系字段时进入人工复核队列，禁止自动推断或批量回填。
- 运行态验证记录：活动集合 `paishu-global-v4-siliconflow-qwen3-text06b`，91 个启用文档、1232 个禁用文档、24577 个活动 chunks；服务仅监听本机 `127.0.0.1:8765`。
- 当前闭环明确排除 Current 重建、向量重建、外部 embedding、旧资产自动重分类和 cleanup；这些动作必须单独授权和验证。

References:

- `docs/knowledge/knowledge-os-2-legacy-coverage.md`：91 条旧元数据全部进入人工复核，自动回填为 false。
- `docs/knowledge/knowledge-os-2-production-benchmark.md`：30 问离线 benchmark，覆盖 exact、paraphrase、relationship、effective-time、access、no-result、embedding-failure。
- `00_RUNTIME_GOVERNANCE/remediation/knowledge-os-2-governance-closure-20260813/QUEUE-CLOSEOUT.json`：最终知识域闭环回执。
- `00_RUNTIME_GOVERNANCE/remediation/knowledge-os-2-governance-closure-20260813/A2-LIVE-MIRROR-RECEIPT.json`：Portable/Live 镜像回执。

