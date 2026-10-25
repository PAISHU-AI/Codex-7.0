# 知识库末段两写面只读联合审计

- 核查日：2026-09-29（Asia/Shanghai）。负责人：PAISHU；执行边界：`mutation_authority=false`。
- 本审计只绑定一项访问级别冲突和一个本机知识服务代码差异。未读取名单正文、联系人原值、`.env`、token 或密码；未修改知识、SOURCE、索引、密级、服务、数据库或向量。
- 写前控制页 `FULL_LIBRARY_CLOSURE_CONTROL__20260929.md` 真实 SHA-256：`f40dc852860ebef78f3a97bd06f0bb5fcc83202d3492f48d428da18e90b13c3d`。全库 r25 JSON：`5ddb508ed12fe31d9ce75b73b67fa6ae549386f29b0a90dbfdc80cd0cd3852a4`；review r10：`473219777b4e790b35b232305c227bd954c02b196690e10a4090ff1cbd38cb12`。本报告不替换其逐 ID 权威导航。

## A. 唯一 SOURCE/知识访问级别冲突

目标 `KB-71-HEALTH-REPORT-78828578DD37`，来源 `SRC-20260917-001-0118`。SOURCE frontmatter 为 `restricted`、`blocked_sensitive_source`，正式知识、两层派生索引及 catalog 仍为 `internal`。正式知识保持 `review/pending_review`、`last_verified_at=null`。Markdown-first 只读校验 `ok=true`，同时报告 `review_source_access_mismatches=1`；这项错误没有因一般结构校验通过而消失。

以下是六个**既有候选写目标**的现时完整字节 SHA-256；正式 MD 与 SOURCE 的精确路径由当前 review r10 同一 ID 定位，避免在审计页复制含私题的文件名。资产目录为 `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/`，全局目录为本报告所在目录。

| 目标 | 现时 SHA-256 | 仅可预演的最小差异 |
| --- | --- | --- |
| 正式 KB MD | `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` | 仅 frontmatter `access_tier` 和该 ID 的 `internal` 标签收紧为 `restricted`；正文与其余元数据保留。 |
| 资产 `SOURCE_INDEX.md` | `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052` | 仅该 SOURCE ID 行的派生 tier。 |
| 资产 `TAG_INDEX.md` | `bf5031d3fd892d383d090881b9d0a447a7a1e8c1da10fb47a3f2afedd20f9966` | 仅该知识 ID 的标签成员关系。 |
| 全局 `SOURCE_INDEX.md` | `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e` | 仅该 namespaced SOURCE 行的 tier。 |
| 全局 `TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | 仅该知识 ID 的标签成员关系。 |
| 全局 `catalog.json` | `21cedf50aa0708ada29bd4c0fa8f21a874372053c036da3b2e5a6b578c90cf8e` | 仅目标 document/source 的 tier、标签成员及确定性摘要。 |

零变更哨兵：SOURCE 真 SHA-256 `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1`；80 项活动向量清单 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`，目标 ID 在清单中为 0。旧 [R02](phase7-health-source-reconciliation/ACCESS_TIER_MISMATCH_PLAN_R02.md)、9 月 26 日候选及 [SPECIAL10](review658-safety68/SPECIAL10_SAFETY_AND_ACCESS_PLAN__20260929.md)的前置指纹均不完全对应现态。资产 `TAG_INDEX.md` 的当前指纹已在上一轮只读观察到；全局 `catalog.json` 在提示词换版后的本次核查中由上一轮 `147b6e7495d699e91709612a7b0f4727e3b069d70c8ac92cafff604c051cc981` 漂移到表中值。这里是当前重新绑定依据，并非权限纠偏已经执行。

后续若执行，应在并发写入结束后冻结六目标、SOURCE、资产/全局未改索引及向量清单的新真指纹；只预演上述目标字段，记录其他 762 个知识 ID 的零差异。准备工作区外可恢复的精确代码/文件备份及恢复验证、失败补偿，取得 PAISHU 对该计划和目标的明确 A2 授权及独立平台权限，再以一个受控事务落地。写后必须复算 SOURCE 原字节、正文及非目标知识、`review/pending_review` 与时间字段、四索引/catalog 一致性，Markdown-first 冲突数从 1 到 0，并重验 G10 0 Finding、80/80。任一前态漂移即停止重冻。不得把 SOURCE 扩为 `internal`，也不得以本审计授权修改 tier。

## B. 项目知识服务与运行副本

项目 `services/paishu-vector-knowledge-service/app/paishu_kb/knowledge_os.py` 真 SHA-256 `d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339`；安装镜像 `~/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/knowledge_os.py`、构建产物 `app/build/lib/paishu_kb/knowledge_os.py` 及实际 CLI 导入文件 `~/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/knowledge_os.py` 均为 `9f9eb612feb9bd11a81e285e9533b49e9d5297f41d7cfc11b9993cf8d36799a2`。其他 `paishu_kb` 包文件只读比较一致。项目源码已实现 `review_due_at` / `effective_until` 兼容与 context 来源引用补丁；源码单元测试 20/20 通过，此结果不代表在线代码已更新。

单次 `paishu-kb health` 在仅对该命令取消 `HTTP_PROXY`、`HTTPS_PROXY` 后返回 `ok`；带原有代理时得到 502，故未改全局代理。默认 v4 集合有 enabled 80、disabled 1323、chunks 25188。受限 exact 查询命中当前 ID；hybrid 查询命中目标素材并启用 semantic 通道。在线 exact context 返回 2 条 citation，字段只有 `citation_id/title/source_uri/owner/last_reviewed_at/source_traceable`，缺少项目补丁的 `source_ids`、`knowledge_file` 等，而 `constraints.cite_source_ids=true`。因此**在线上下文补丁尚未生效**；现有查询未证明 `review_due_at` 与 `effective_until` 的新分支已在线生效。

在线只读 G10：`ok=true`、Finding 0、mutation 0、publish 80、missing 0、changed 0、enabled extra 0、disabled extra 1323；证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。80 份正式发布投影与现行清单一致，不等于运行代码一致。现有数据库 dump `paishu_knowledge-20260929-032004.dump` 为 134775091 bytes、mode 600、SHA-256 `a285f756873ca7d789384d7f344791c652ac941e3ac3f3a63ba0ebb9a86a0570`，`pg_restore --list` 通过；它仅是现有备份证据，正式执行前须重查时效和恢复方案。

后续最小部署候选是将项目 `knowledge_os.py` 经受控方式更新到安装 app 镜像与上述实际运行 venv 导入副本；`build/lib` 是构建产物，不是当前 CLI 导入路径，若重打包则须由新源码再生并验证最终导入字节。先冻结两目标现时 pre-hash，形成可恢复代码副本和失败补偿，取得 PAISHU 对精确目标/环境的 A2 授权及独立平台权限，才可实施并重启；随后真实复验 health、exact/hybrid/context 新 citation 字段、有效期/复核日负例、G10 80/80。现有安装脚本 `--apply` 会扩大到同步、依赖、迁移、重启和备份，不是本次最小代码差异的默认执行路径。

## 本批结果与决策边界

本批可自动安全完成的是上述只读取证、现时指纹重绑定和治理导航记录。两项写入分别需要精确 A2 与平台权限：①六文件 SOURCE/知识 tier 纠偏及恢复方案；②安装副本的 code-only 部署与重启。正式 status、`review_due_at`、数据库/向量、Provider、Portable、Live、Current、删除和全库激活均不在本批授权内。全库仍按 r25 为 93 active／658 review／12 deprecated；本审计没有让 658 项整文闭环。

<!-- PAISHU_META created_at=2026-09-29T22:52:10+08:00 updated_at=2026-09-29T22:52:10+08:00 last_verified_at=2026-09-29T22:52:10+08:00 authority_scope=project-knowledge-governance source_hash=sha256:5ddb508ed12fe31d9ce75b73b67fa6ae549386f29b0a90dbfdc80cd0cd3852a4 freshness_status=partial supersedes=none superseded_by=none -->
