# ACTIVE80 上下文引用完整性：本地源码与在线投影批量验收

- 唯一知识负责人：PAISHU。
- 范围：`paishu-global-v4-siliconflow-qwen3-text06b` 的现行 80 个 `active/internal/enabled` external_id；本批不重审 658 个已逐 ID 分流的 `review` 内容。
- 权威前态：r22 全库台账真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；上一有界检索报告真 SHA-256 `1ad7cfbdd30742c025eefe2eb0629b7a92dd2cc5259d107599153255fd4c914a`。
- 动作边界：只读正式 MD／PostgreSQL 元数据对账，加项目服务**源码与测试**的最小修改；不安装、不重启、不写 DB／向量／Provider，不改正式 KB、SOURCE、四索引、状态或密级。

## 80 项真实元数据对账

以 r22 的 `published_external_id` 精确连接在线库 `kb_documents`，数据库事务先 `SET TRANSACTION READ ONLY`，末尾 `ROLLBACK`。只取 external_id 与 metadata，不取正文、embedding、密钥或私有检索片段。

| 检查 | 实测 |
| --- | ---: |
| r22 现行 internal 发布 ID | 80 |
| 数据库 active/internal/enabled ID | 80 |
| 当前正式 MD 真 SHA-256 与 r22 一致 | 80/80 |
| 正式 MD 具备知识 ID、来源编号、来源路径、来源日期字段、核验／复核字段、状态 | 80/80 |
| 数据库 metadata 与正式 MD 的上述字段及 canonical_document 逐 ID 一致 | 80/80 |
| `source_date=null` | 23/80，保留未知，未据文件名补造 |

第一次独立散列小检查漏加台账值中的 `sha256:` 前缀，误报 80 项不一致；识别格式差异后以真实字节重算为 80/80。该错误中间结果不作漂移证据，未触发任何修复写入。

## 项目源码最小修正

现行 `paishu-context-pack/v1` 的约束已有 `cite_source_ids=true`，但此前 citations 只给标题、source_uri、owner 和审阅时间，未交付正式知识文件位置、来源编号／位置、资料日期和核验状态。项目源码现在从**已有且 80/80 对账一致的 metadata**中原样交付：`knowledge_id`、`knowledge_file`、`source_ids`、`source_ref`、`source_date`、`last_verified_at`、`review_due_at`、`freshness_status`、`status` 与 `verification_issues`。未知日期保留 null。来源编号缺失时增加 `missing_source_ids`，使来源不再被标为可追溯，并要求 context 人工复核；不伪造来源编号。

本批仅修改 `services/paishu-vector-knowledge-service/app/paishu_kb/knowledge_os.py`、`tests/test_knowledge_os.py` 和 `tests/test_knowledge_os_api.py`；痕迹守门复核保留旧 citation 字段、旧 `valid_*` 兼容、复核日与失效日的不同义务及 `execution_authority=false`，无额外清理。三者修改前 SHA 为 `3c6353b7443eef863a93745492f1ed93ccd34983e223d35dd66957de93d7d818`、`794e80b59e6fe72a7e64e57eaa3769273f7834632981129829e295b36af9db59`、`6e885708f45998c5275847e7948b2e20884db816a0eae3f752c2d0976136b2fb`；修改后 SHA 为 `d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339`、`414ff04acd937c37adc4330a0688cbe5fb370fafae0e490328e841012f0e5c32`、`a34b88a144e3bae7765e42c0ace8d9fcde3f725a75357cac404ec2566cd66be8`。

使用已安装服务的依赖、但让 `PYTHONPATH=app` 优先载入**项目源码**，全服务 `unittest discover -s tests` 为 **20/20 通过**；其中 API 层用受控检索行直接验了引用字段回传。调用链 `main.compile_context -> _execute_search -> governance_rerank -> build_context_pack` 已核对；这是本地实现与模拟 API 路径验收，**不是**在线安装或真实生成答案验收。当前 `paishu-kb` 从独立 site-packages 导入，未因本批源码编辑而改变在线响应。

写后全库 Markdown-first 为 `ok=true`、80 资产／853 SOURCE／1148 正式 MD／320 索引、0 error；知识 Skill 闭环 `ok=true`；在线 G10 只读 `ok=true`、0 Finding／0 mutation、80 条发布记录。验收只证明本批未使权威知识与运行投影失配，不证明新增引用字段已上线。

## 未关闭的使用边界

- 课程 `ACE-CLAIM-004/005/006` 的命题级短周期复核仍没有独立结构化投影字段；整篇 `review_due_at` 不能代替命题复核。
- 经营状态历史快照的自然语言召回仍待单独的相关性评估；新增引用字段不能修复召回。
- 运行服务升级需要绑定**精确安装目标与即时前态**、变更／恢复办法、平台权限及上线后三路检索和 80 项对账；本批未执行。全库 658 项 `review` 的整文适用性／权利／隐私也未由引用字段升级。

安装前态只读定位：`paishu-kb` 从 `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/knowledge_os.py` 导入，该文件当前真 SHA-256 为 `9f9eb612feb9bd11a81e285e9533b49e9d5297f41d7cfc11b9993cf8d36799a2`；本机 `127.0.0.1:8765` 当时由 PID 15688 监听。安装副本与项目候选的 `diff -u` 仅显示上述复核日、来源编号及引用字段改动，未见其他源码段差异。PID 是瞬时观测，执行前必须重查；此定位不是安装、重启或权限批准，也不保证整个服务发行包等同。

<!-- PAISHU_META created_at=2026-09-29T20:30:00+08:00 updated_at=2026-09-29T20:31:00+08:00 last_verified_at=2026-09-29T20:31:00+08:00 authority_scope=project-knowledge-governance source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
