# 工作区健康诊断与升级迭代计划

## Read When

执行本工作区修复、治理关闭、资产瘦身或结构升级前。

## Owner

Project assistant + Rule Governor.

## Update Trigger

任一 P0-P4 项目完成、发现新健康问题、或审计状态变化。

## Validation

P1 完成以 `python3 -m pytest tests/ -q` 全绿为准；P2 以全局审计 `overall_verdict` 脱离 risky 且状态声明文档回写为准。

诊断日期: 2026-07-31（基于当日四路只读诊断：测试/脚本、运行时治理、轮换/残留、文档/知识库）

## 一、健康诊断结论

总体判断：无系统性崩塌。技能权威层（Portable↔Live 296/296 parity）、单路由模型（41 个 active_route 全为 PAISHU Source Route）、Asset package 三 surface 均健康。问题集中在：记忆层漂移、一个疑似挂起的修复队列、测试与状态声明滞后于实际、下游治理积压、安全卫生项。

### 1. 测试与脚本（4 失败 + 9 错误 / 278 项）

- `scripts/validate_pai_zong_nb_full_intake.py:279` 崩溃 `KeyError: 'auto-video-editing'`：吸收矩阵 owner 引用已删除的 skill；硬编码库存数 290 与实际 296 漂移（9 个错误同源）。
- multimodal 编译包过期：产物 36KB vs canonical 38KB，缺 references 引用段，未随源重建（`test_multimodal_primary_support_contract.py`）。
- `docs/knowledge/ecommerce-case-led-knowledge-base.md` 缺 Read When/Owner/Update Trigger/Validation 元数据；该文件与 `docs/governance/derived-state-safe-fast-path.md` 未登记进 docs 索引（`test_project_memory_governance.py`）。
- `00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968/kimi-v8-memory-union-candidates/` 下 `raw_memories.md`、`MEMORY.md`、`memory_summary.md` 含旧路由术语（`test_single_route_model.py`）。
- `00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json` 与测试期望漂移：`nihai-tcm-consultant`、`paishu-social-card-skill-main` 不在 explicit-only 层（`test_skill_execution_tiers.py`）。
- 次要：`scripts/audit_asset_pack_profile.py:515` 对已不存在的 `portable-runtime/.codex/memories/RUNTIME_RULES.md` 做正向检查（同事包审计误报）；`scripts/build_asset_pack.py:284` 引用不存在的 `portable-runtime/.codex/overlays/`。

### 2. 运行时治理

- 声明失真：`.ai_project.md`、`docs/CURRENT_OPERATING_STATE.md`、`00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md` 仍声明 07-28 全绿；最新全局审计 `00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260731-031253/` 结论为 `overall_verdict: risky`。
- 未关闭 finding 6 个：high open = G08-DURABLE-MEMORY-DRIFT、G15-CURRENT-PACKAGE-STALE、G14-RESTORE-NOT-READY；medium open = G09 项目记忆证据、G10 知识证据新鲜度；medium manual_check = G11 provider smoke。
- G08 记忆层双向漂移：5 个同名文件内容不同（`MEMORY.md`、`memory_summary.md`、`raw_memories.md`、`automations/no-automation-id-provided/memory.md`、`skills/feishu-daily-group-summary/SKILL.md`）；`rollout_summaries/` Portable-only 14 个、Live-only 4 个；总文件数 206 vs 193。
- 队列疑似挂起：`00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json`（104 任务）2 个 RUNNING lease 约 7.5 小时无事件；queues/ 下共 8 个 0 字节陈旧 `.lock`。
- Live 侧残留：`$HOME/.codex/agents/paishu-ceo-agent/` 有 Portable 无对应物的 `task_queue.py`、`test_queue_e2e.py`、`__pycache__`。
- 格式瑕疵：`portable-runtime/.codex/skills/qiaomu-bento-ppt/SKILL.md:11` 的 `active_route` 未加引号（其余 40 个均加）。

### 3. 残留与安全

- 安全：根目录 4 张飞书认证二维码截图（`feishu-auth-qrcode.png`、`feishu-search-auth-qrcode.png`、`feishu-auth-automation-2.png`、`feishu-auth-automation-2-20260730-2232.png`）；`pkcs11.txt`（权限 600，疑似证书配置，与 secrets 边界冲突）。
- 磁盘大户：`输出/资产包工作区/` 839M（同事包疑似旧副本，需核实血缘）；`缓存/临时渲染/tmp/` 96M（94M 为 pdfs，无下游引用）；`skill_system/paishu-rebranded-skills/` 35.5M 未晋升副本（`paishu-social-card-skill` 与 portable 版本内容漂移）。
- 轮换违规：`输出/PPT与演示/outputs/` 怪石岭景区线 3 版本并存（7-04 基础版、7-04 高级版、7-12 转换版），按双版本规则应删最早版。
- 治理积压：`memory_staging/post-delivery/` 308 份提案（最早 7-11，约 20 天未消化）；`knowledge-retrieval/00_INBOX/ai-export-20260727/` 停滞 3 天未归档。
- 卫生：`plugins/`、`previews/`、`缓存/临时渲染/rendered_contract/`、`输出/PPT与演示/outputs/wahaha_doc_render/` 空目录；根目录散落 5 个一次性构建脚本（`automation_build_issue14.py`、`automation_contract_issue14.py`、`build_daily14.py`、`tmp_build_article14.py`、`cdp_print_a4.js`）；`.tmp-daily-routing.json` 滞留根目录；`node_modules/` 疑似残桩；`.mypy_cache/`、`.pytest_cache/`、`__pycache__/` 缓存残留。
- 结构性：整个工作区不是 git 仓库，无版本控制兜底。

### 4. 文档一致性

- 光核超级智体 5 篇文档集体悬空引用（目标 `输出/开发原型/guanghe-super-agent-desktop-20260706/` 已不存在）：`docs/INDEX.md:13`、`docs/api/guanghe-super-agent-api-20260706.md`、`docs/desktop/guanghe-super-agent-desktop-20260706.md`、`docs/maintenance/debug-reports/guanghe-super-agent-launcher-20260706.md`、`docs/release/guanghe-super-agent-dmg-audit-20260707.md`。
- `docs/governance/` 26 篇中 23 篇无 PAISHU_META 尾标，与新鲜度标准矛盾（仅 `derived-state-safe-fast-path.md`、`paishu-system-map.md`、`paishu-freshness-supersession-standard.md` 有）。
- `ai-matelab/` 停滞原型（2026-05-17 后未动，无索引关联）。
- Mac/Win 同事包停留在 7-25，落后于 7-31 的 Current。

## 二、升级迭代计划

### P0 · 安全与止血

1. 删除根目录 4 张飞书二维码截图；人工核查并处置 `pkcs11.txt`。
2. 处置挂起队列：终止 2 个陈旧 RUNNING lease，清理 8 个残留 `.lock`，裁定 104 任务队列继续或关闭。

### P1 · 测试回绿

3. 修 `scripts/validate_pai_zong_nb_full_intake.py`：更新吸收矩阵 owner（`CURRENT_PAI_ZONG_NB_ABSORPTION_MATRIX.json`）、库存计数 290→296。
4. 重建 multimodal 编译包，使产物与 canonical 一致。
5. 按治理流程处置队列结果中 3 个含旧路由术语的文件（归档或失效化，非直接删除）。
6. 对齐 `skill-execution-tiers.json` 与测试期望；补 `ecommerce-case-led-knowledge-base.md` 元数据；登记两篇文档入 docs 索引。
7. 修 `audit_asset_pack_profile.py:515` 的 RUNTIME_RULES.md 正向检查。

### P2 · 关闭 risky 审计

8. G08：裁定 5 个漂移文件与 18 个单侧 rollout_summaries 的权威侧，按 A1/A2 门禁完成 Portable↔Live 记忆结算。
9. G15/G14：重建 Current 包并验证恢复链路；随后同步 Mac/Win 同事包。
10. G09/G10/G11：补项目记忆证据、知识证据新鲜度、provider smoke。
11. 回写三份状态声明文档，消除声明与审计失真。

### P3 · 资产瘦身与积压消化

12. 核实 `输出/资产包工作区/` 839M 血缘后清理。
13. 308 份 post-delivery 提案批量评审（晋升/作废）；00_INBOX intake 归档。
14. `skill_system/paishu-rebranded-skills/` 晋升或清理；怪石岭线执行双版本轮换；`缓存/临时渲染/tmp/` 清理。

### P4 · 结构性升级

15. 工作区纳入 git 版本控制。
16. 测试套件接入交付门禁（post-delivery closeout 前强制 pytest 绿）。
17. memory staging 建立消化 SLA 或自动汇总机制。

### 小项（顺手做）

- `qiaomu-bento-ppt/SKILL.md:11` active_route 补引号。
- 光核 5 篇文档标记 superseded 或移除；`docs/INDEX.md:13` 同步更新。
- 23 篇治理文档批量补 PAISHU_META 尾标。
- 清理空目录：`plugins/`、`previews/`、`缓存/临时渲染/rendered_contract/`、`输出/PPT与演示/outputs/wahaha_doc_render/`；核查 `node_modules/` 残桩。
- `ai-matelab/` 登记入索引或外移。
- 根目录 5 个一次性构建脚本归入 `缓存/临时渲染/tmp/` 或 `scripts/`；`.tmp-daily-routing.json` 归位。
- 核实 `build_asset_pack.py` 对 `overlays/` 引用的实际影响。

## 三、P0/P1 执行记录（2026-07-31）

- P0-1：经用户确认后，删除根目录 4 张飞书二维码截图与 `pkcs11.txt`。
- P0-2：经用户确认后，删除当前扫描到的 24 个 0 字节 `.lock`；`queue-20260731-031253-global-remediate` 因 approval engine identity drift 无法安全走官方终止/关闭写路径，已写入 sealed-evidence closure receipt，原队列 JSON 未手工改写。
- P1-3：`PAI-zong-NB` intake ledger 与 absorption matrix 已对齐当前 296-skill Portable inventory，旧 `auto-video-editing` owner 残留已改绑到当前 owner。
- P1-4：multimodal 编译包已按 canonical skill 源重建并刷新 metadata SHA。
- P1-5：队列结果中的 3 个旧路由术语候选文件已移入 invalidated evidence 目录并生成 receipt。
- P1-6：`skill-execution-tiers.json` 使用 retired-alias contract 对齐；电商 case-led 知识文档补齐元数据并登记 docs/project-memory 索引。
- P1-7：同事包审计不再要求已退役的 `portable-runtime/.codex/memories/RUNTIME_RULES.md`；构建和测试契约同步为同事包零 portable memory 文件。
- 验证：每项完成后均执行 `python3 -m pytest tests/ -q`；最终结果以本轮终验报告为准。

<!-- PAISHU_META updated_at=2026-07-31T12:30+08:00 last_verified_at=2026-07-31T12:30+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
