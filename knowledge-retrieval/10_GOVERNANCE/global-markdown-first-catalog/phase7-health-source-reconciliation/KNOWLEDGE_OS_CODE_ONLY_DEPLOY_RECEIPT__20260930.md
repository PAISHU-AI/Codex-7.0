# Knowledge OS 双文件 code-only 部署执行回执

- 负责人：PAISHU。执行依据：[精确计划](KNOWLEDGE_OS_CODE_ONLY_DEPLOY_PLAN__20260930.md) SHA-256 `29d65780abee6c46a57fd47c3f47568ea607fb548d7efe0b841366d5566c7a21`，以及 PAISHU 对该 SHA、两目标、唯一服务重启与两次 exact 请求及其读取审计记录的明确 A2 授权。执行日期：2026-09-30，Asia/Shanghai。
- 本回执是治理证据，不是新知识正文或向量发布清单；不使 658 项 `review` 知识自动激活。

## 目标与恢复点

| 唯一受控目标 | 写前 SHA-256 | 写后 SHA-256 |
| --- | --- | --- |
| `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/knowledge_os.py` | `9f9eb612feb9bd11a81e285e9533b49e9d5297f41d7cfc11b9993cf8d36799a2` | `d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339` |
| `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/knowledge_os.py` | `9f9eb612feb9bd11a81e285e9533b49e9d5297f41d7cfc11b9993cf8d36799a2` | `d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339` |

项目源码及两目标写后同 SHA `d4596475…22339`，文件仍为属主／组 `501:20`、权限 `0644`、无 flags 或 xattr。两份旧字节经 SHA、元数据和各自恢复预演核验后保留在计划指定的本机私有目录：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/code-only-knowledge-os-d4596475-from-9f9eb612-20260930`（目录 `0700`）。这不是 SOURCE 证据层；不删除该恢复点。

## 运行与验收

- 只重启 `gui/501/com.paishu.vector-knowledge-service`；PID `15688 → 10295`。写后 LaunchAgent 为 `running`，程序仍为同一 venv Python，实际导入的 `paishu_kb.knowledge_os.__file__` 指向上述 venv 目标，健康检查为 `ok`。
- 项目、安装 app 与 venv 三处 `paishu_kb` 包的 11 份 `.py` 源码现逐文件一致；相关离线单元／API／DB 契约测试 **15/15** 通过。Markdown-first 为 80 资产、853 登记 SOURCE、1186 正式 MD、320 索引、0 error、来源访问差异 0；知识 Skill 验证 `ok=true`。
- 获批的 `exact search` 与 `exact context` 对同一活动 `internal` ID 各执行一次，检索与引用字段检查通过；未调用 semantic／hybrid 或 Provider。PostgreSQL `knowledge.read.*` 审计事件总数 `326 → 328`，最新两条均为 `knowledge.read.succeeded`；这两条是预期数据库读取审计写入，不伪称数据库零写入。未运行在线日期负例，其功能仅有离线夹具测试证据。
- 写后独立只读 G10：0 Finding、0 mutation，集合 `paishu-global-v4-siliconflow-qwen3-text06b` 活动发布投影 `80/80`、changed/missing/enabled-extra 均 0；活动向量清单 SHA-256 仍为 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。

本次未运行广域安装脚本、数据库业务数据迁移／恢复、向量或集合写入，也未改 Provider、配置、依赖、正式 KB、SOURCE、四索引、Portable、Live 或 Current。控制页仅登记该执行事实；全库仍为 93 active、658 review、12 deprecated。658 项的现版整文权利、适用性及负责人接受仍依 [r15 review 队列](../REVIEW658_SINGLE_PASS_TASK_QUEUE__r15__20260930.json) 的 hold 边界，不从服务健康或历史短命题推导激活。

<!-- PAISHU_META created_at=2026-09-30T05:01:29+08:00 updated_at=2026-09-30T05:01:29+08:00 last_verified_at=2026-09-30T05:01:29+08:00 authority_scope=project-knowledge-governance source_hash=sha256:29d65780abee6c46a57fd47c3f47568ea607fb548d7efe0b841366d5566c7a21 freshness_status=current supersedes=none superseded_by=none -->
