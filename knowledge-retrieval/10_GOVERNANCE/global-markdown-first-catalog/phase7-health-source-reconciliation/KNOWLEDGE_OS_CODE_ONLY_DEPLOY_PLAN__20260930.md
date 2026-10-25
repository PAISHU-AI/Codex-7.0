# Knowledge OS 代码差异的最小部署计划（待 A2）

- 负责人：PAISHU。制定日期：2026-09-30（Asia/Shanghai）。状态：`waiting_exact_A2_and_platform_permission`；`mutation_authority=false`。
- 目的：只把已通过项目测试的 `knowledge_os.py` 复核日期／有效期与引用元数据修正部署到本机正在使用的两份代码。正式知识、SOURCE、索引、数据库业务数据、向量、集合、Provider、配置、依赖、迁移、Portable、Live、Current 不在代码替换范围。
- 本计划是准备件，不是用户批准，也不授权工作区外写入或服务重启。授权前重新实算全部前态；任一漂移、备份目标已存在、服务身份或目录属性变化即停止并重绑。

## 冻结输入与精确目标

| 角色 | 绝对路径 | 当前 SHA-256 | 预期写后 SHA-256 |
| --- | --- | --- | --- |
| 唯一项目源码 | `/Users/hinchamtsang/GPT Codex PAISHU HONE /services/paishu-vector-knowledge-service/app/paishu_kb/knowledge_os.py` | `d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339` | 不变 |
| 安装 app 镜像 | `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/knowledge_os.py` | `9f9eb612feb9bd11a81e285e9533b49e9d5297f41d7cfc11b9993cf8d36799a2` | `d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339` |
| 实际 venv 导入副本 | `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/knowledge_os.py` | `9f9eb612feb9bd11a81e285e9533b49e9d5297f41d7cfc11b9993cf8d36799a2` | `d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339` |

三者当前属主／组均为 `hinchamtsang:staff`（501:20）、普通文件 `0644`、无 flags／xattr；目标父目录为 `0755`。本机 LaunchAgent 为 `gui/501/com.paishu.vector-knowledge-service`，仅监听 `127.0.0.1:8765`；健康检查为 `ok`，活动文档 80。`services/.../build/lib` 是旧构建产物，不在本次两目标内；原 2026-09-29 末段审计把它写作 `app/build/lib` 是历史记录路径笔误，不据此扩容目标。

源码差异仅涉及：`effective_from/effective_until` 与 `review_due_at` 的治理判断，缺 `source_ids` 的可追溯性；context citation 增加知识文件、来源编号／日期、核验／复核状态和问题列表。项目源码的 15 项相关单元／API／DB 契约测试在现有 venv 上通过；主机 Python 3.14 缺 `fastapi`、`psycopg`，不得把该环境的导入错误写作代码功能失败。

## 写前备份、事务与补偿

1. 重新核对三文件 SHA、属主／权限／xattr、普通文件身份、两个父目录、LaunchAgent 定义、健康状态及备份空位。以只读 G10／服务状态确认默认集合确实存在、身份与配置一致；若集合缺失或配置漂移，停止以避免重启时 `ensure_default_collection` 插入新集合。专用代码备份目录必须仍不存在：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/code-only-knowledge-os-d4596475-from-9f9eb612-20260930`。本计划不新建数据库 dump，也不授权数据库恢复。
2. 取得本计划 SHA 绑定的 PAISHU 精确 A2 和独立平台文件权限后，先设定无并发 CLI／服务部署的维护窗口；以仅本用户可读的 `0700` 专用目录分别保存两目标原字节，核 SHA、mode、owner/group、xattr，并在私有位置演练各自恢复。不输出凭据或知识正文。
3. 在各目标同一文件系统的私有临时位置复制已验证的项目源码，保持原 mode、owner/group、flags 与 xattr，检查新 SHA；分别原子替换两份目标，**两文件整体不是原子事务**，由备份与失败补偿保障。核两目标新 SHA 与其它包文件未变后，只重启 `gui/501/com.paishu.vector-knowledge-service`；确认新 PID、LaunchAgent 命令和该 venv 导入 `paishu_kb.knowledge_os.__file__` 的路径及 SHA。不得运行 `install_local_service.sh --apply`：它可能扩大到同步删除、依赖、迁移和其它 LaunchAgent。
4. 任一替换、重启或验收失败，按各自已校验的原文件备份原子恢复，复核两目标旧 SHA 并重启同一服务一次；保留备份与失败证据，标记 `partial/manual_check`，不得声称部署成功。未验证备份不可开始替换。烟测产生的读取审计事件是历史记录，不通过恢复整个数据库来抹除。

## 验收与数据库审计边界

- 离线／只读验收：重算项目源码、两目标和实际 venv 导入路径；运行 15 项相关测试、`paishu-kb health`、Markdown-first、知识 Skill 及 G10，只允许 G10 `0 Finding / 0 mutation`、活动向量 `80/80`。日期与 citation 的单元夹具必须通过。
- 若 A2 **明确包含**在线端到端烟测，仅对活动清单内 `KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6.md` 各发起一次 `exact search` 和 `exact context`；限制 tier 为 `internal`、不调用 semantic／hybrid 或 Provider、不打印内容正文。当前活动向量清单 SHA-256 为 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`，写前也须重算。正常完成且审计提交成功时预期各一条 `kb_audit_events` 读取事件；异常路径可能再次尝试记录，**现有代码不能证明绝对两条上限**。两次请求均不自动重试，异常立即停并只读核实际增量。只核在线检索与引用字段／集合身份；日期负例仍只属离线夹具，不宣称其在线端到端通过。
- 若 A2 **不包含**上述审计写入，只可宣称离线功能与 health／G10 通过，在线 citation 为 `not_run`，不得称本服务功能完全验收。
- 正式 KB/SOURCE/四索引、80 份活动向量、数据库业务表、Provider、模型、维度、Schema、Portable、Live、Current 应保持不变。选择在线烟测时，预期数据库增量仅为由上述两次请求实际产生的 `kb_audit_events`；若集合身份或其它业务数据改变，停止并报告，而不掩盖为正常读取事件。

## 一次性授权边界

执行需 PAISHU 明确绑定本计划的最终 SHA、上述三个输入 SHA、两个绝对目标、唯一代码备份目录、唯一 LaunchAgent，以及是否允许两次指定在线请求所实际产生的 `kb_audit_events` 记录；工作区外平台文件权限仍需单独取得。旧的“继续推进”或 R03 权限纠偏授权不覆盖此部署。

<!-- PAISHU_META created_at=2026-09-30T03:36:03+08:00 updated_at=2026-09-30T03:39:26+08:00 last_verified_at=2026-09-30T03:39:26+08:00 authority_scope=project-knowledge-governance source_hash=sha256:d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339 freshness_status=blocked-review supersedes=none superseded_by=none -->
