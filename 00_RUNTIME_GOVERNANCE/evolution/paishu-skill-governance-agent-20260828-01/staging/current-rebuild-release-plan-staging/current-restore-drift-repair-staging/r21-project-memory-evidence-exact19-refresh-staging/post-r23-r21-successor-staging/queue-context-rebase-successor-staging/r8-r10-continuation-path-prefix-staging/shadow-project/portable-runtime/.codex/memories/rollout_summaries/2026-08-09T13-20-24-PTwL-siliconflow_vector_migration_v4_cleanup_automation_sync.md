thread_id: 019fe6ae-823f-7f93-82bd-20ac0d114a13
updated_at: 2026-08-09T15:43:31+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/08/09/rollout-2026-08-09T21-20-24-019fe6ae-823f-7f93-82bd-20ac0d114a13.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# 将本地向量检索从旧模型迁移到 SiliconFlow，并完成默认 collection、旧数据与定时任务同步

Rollout context: 工作目录为 `/Users/hinchamtsang/GPT Codex PAISHU HONE `。用户最初要求卸载本地向量模型，改用 SiliconFlow 线上嵌入模型；后续确认文本检索应使用 Qwen/Qwen3-Embedding-0.6B，并授权清理旧 collection、更新两个定时任务。

## Task 1: 接入 SiliconFlow embedding provider

Outcome: success

Preference signals:

- 用户明确要求“将本地向量模型卸载，然后换线上模型”，并持续追问实际默认模型、collection 和运行状态 -> 类似迁移任务应区分模型、provider、collection、维度和运行态配置，不应只改一个 `.env` 值。
- 用户要求旧 collection 清理前先备份并保留当前 active v4 -> 数据删除必须先给出精确范围、备份证据和保留对象，再执行事务删除。

Key steps:

- 检查发现服务源码位于 `services/paishu-vector-knowledge-service/app/paishu_kb/`，不是 `src/`。
- 扩展配置以支持 `EMBEDDING_PROVIDER=local|siliconflow`、线上 endpoint、API key、可配置默认 collection 和请求超时。
- 增加 SiliconFlow `POST https://api.siliconflow.cn/v1/embeddings` 调用，支持批量输入、按 `index` 排序、维度校验和脱敏错误处理。
- 将默认文本模型改为 `Qwen/Qwen3-Embedding-0.6B`，默认 collection 改为 `paishu-global-v4-siliconflow-qwen3-text06b`，维度保持 768；`Qwen/Qwen3-VL-Embedding-8B` 保留给未来视觉检索。
- 更新源码、安装器、迁移包、Portable/live skills、知识流程文档、验证脚本和 `.ai_project.md`。

Failures and how to do differently:

- 系统 Python 和 bundled Python 均缺少 `pytest`/部分依赖；改用已部署服务 venv 的 `unittest` 与离线 mock smoke test，避免临时全局安装依赖。
- 初次 CLI 补丁遗漏了两处 `args.collection`，导致未传参可能落成 `None`；随后统一使用解析后的默认 collection。
- 旧脚本没有执行位，直接运行返回 `permission denied`；使用 `bash <script>` 成功执行。

Reusable knowledge:

- 服务数据库 schema 固定为 `vector(768)`；模型或维度变化必须新建 collection 并全量 re-index，不能原地修改 active collection。
- API key 只应存放在本机受保护 runtime `.env`，不写入项目、Portable、安装包、日志或记忆。
- 当前默认文本检索链路是 SiliconFlow + `Qwen/Qwen3-Embedding-0.6B` + `paishu-global-v4-siliconflow-qwen3-text06b`。

References:

- `services/paishu-vector-knowledge-service/app/paishu_kb/config.py`
- `services/paishu-vector-knowledge-service/app/paishu_kb/embeddings.py`
- `services/paishu-vector-knowledge-service/app/paishu_kb/main.py`
- `services/paishu-vector-knowledge-service/app/paishu_kb/cli.py`
- `services/paishu-vector-knowledge-service/tests/test_embeddings.py`
- `paishu-kb health`：provider `siliconflow`，model `Qwen/Qwen3-Embedding-0.6B`，dimensions `768`
- `unittest`：5 项通过；`compileall`、`bash -n`、knowledge closed-loop validator 和 Portable/live parity 均通过。

## Task 2: 删除旧 vector collections

Outcome: success

Key steps:

- 删除前确认：`paishu-global-v2` 和 `paishu-global-v3-siliconflow-qwen3vl` 均为 `deprecated`；v4 为唯一 `active`。
- 备份成功：`~/Library/Application Support/PAISHU/knowledge-service/backups/paishu_knowledge-20260809-233631.dump`，并通过 `pg_restore --list` 验证。
- 在事务中按精确 slug、deprecated 状态和 active v4 保留条件删除旧数据。

Reusable knowledge:

- 删除结果：2 collections、1495 documents、1883 revisions、29527 chunks。
- 清理后数据库仅剩 `paishu-global-v4-siliconflow-qwen3-text06b`，1323 documents、24577 chunks。
- 删除后 `paishu-kb health` 和 `paishu-kb search "客户素材需要提交什么" --top-k 3` 均通过，搜索仍返回 `knowledge-retrieval/02_SOP/client-materials-intake` 来源。

References:

- 备份脚本：`services/paishu-vector-knowledge-service/scripts/backup_local_database.sh`
- 清理记录：`memory_staging/post-delivery/20260809-233755-197068-Deprecated-vector-collection-cleanup.md`
- 项目记忆：`.ai_project.md`

## Task 3: 同步两个定时任务

Outcome: success

Key steps:

- 复查 `/Users/hinchamtsang/.codex/automations/ai/automation.toml` 与 `/Users/hinchamtsang/.codex/automations/automation/automation.toml`。
- 两个 automation prompt 都指定 v4 collection 和 Qwen3-Embedding-0.6B。
- 两个 automation 的 `memory.md` 顶部均有 `Effective Retrieval Override`，明确 v2/v3 仅为历史，不得作为当前默认检索规则。

Failures and how to do differently:

- 旧 memory 中仍保留历史 v2 记录；这是历史证据，不代表当前配置。未来判断 automation 默认值时应优先读取顶部有效 override 和当前 prompt，而不是全文命中旧字符串。

References:

- `/Users/hinchamtsang/.codex/automations/ai/automation.toml`
- `/Users/hinchamtsang/.codex/automations/automation/automation.toml`
- `/Users/hinchamtsang/.codex/automations/ai/memory.md`
- `/Users/hinchamtsang/.codex/automations/automation/memory.md`
