---
schema_version: paishu-memory/same-session-lossless-rollout-v1
session_path_sha256: 7c81d47f815c0fc80cd891e9a9ef56449a07d85a1887c16b86b44298b7e5df01
portable_source_sha256: 8545e0da01d6d7e7e415f6ed1a96edd622a05773bea13f89f239c76b8288e1e8
live_source_sha256: 162d02a25eab1f1e84cafd24eda0e3c6071b10766b8359c7df15f1167d422e5a
raw_values_emitted: false
---

---
schema_version: paishu-memory/reviewed-rollout-candidate-v1
candidate_id: reviewed-rollout-01a025e8-07b8-7420-aafa-7e40ab64332a
created_at: 2026-08-22T15:39:46+08:00
last_verified_at: 2026-08-22T15:39:46+08:00
source_hash: sha256:162d02a25eab1f1e84cafd24eda0e3c6071b10766b8359c7df15f1167d422e5a
authority_scope: portable-candidate
freshness_status: intake-candidate
supersedes: none
superseded_by: none
content_class: redacted-rollout-summary
raw_live_copy: false
mutation_authority: false
---

# PAISHU Prompt 热路径复审与路由安全瘦身基线

## Scope and outcome

该记录是 Prompt/路由治理的只读 baseline。它区分自动注入、每轮必读、按需读取、审计参考和镜像，提出安全瘦身方向，但没有修改 Runtime、Portable、Live、Current、路由脚本或 Memory。

## Reusable findings

- 计算上下文负担前必须先建立真实 load-path inventory。Runtime 与 Live `AGENTS.md` 的字节镜像不能算两份独立热路径；Full Prompt 是审计参考时也不能计作日常自动负担。
- 仓库总文件体积、静态 marker 通过和 Skill catalog 大小都不能直接代表当前单轮上下文成本。
- 主要结构问题是 Authority、CEO/Cleaner/Governance Master/Content Design/Executive Owner、A1/A2、Portable/Live/Current 与 Queue 边界在多层重复展开。
- 合理方向是薄 Runtime、单源镜像、索引式 Full、仅保留项目差异的 `AGENTS.md`，以及由机器 registry/contract/validator 驱动的按需读取；建议目标不是已实现状态。

## Frozen routing safety contract

必须保持 Gate 顺序：CEO → Cleaner → Governance Master → Content Design → Executive Owner → Skill。

- CEO 命中后是同类唯一入口；handoff 必须原样保留 `route_contract`、`mode`、`match_reason`、`scope`。
- Cleaner 只在 CEO miss 后评估；S1/S2 与 P0–P4 正交，高风险治理资产保持独立 review-only。
- Governance Master 仅在 CEO/Cleaner narrow-owner miss 后进行跨域只读协调，不直接 dispatch 或 mutation。
- Content Design 在前三个控制面未保留任务后处理 final/near-final 内容；缺源材料或知识时必须 waiting_input。
- Executive Owner 每阶段恰好一个 primary；Owner registry、Skill route 和权限模型不能因文字瘦身而改变。
- Portable 是唯一源权威；Live 和 Current 的同步、fresh-session discovery、checksum、restore、freshness 与 release 是独立后续门。

## Acceptance matrix

任何候选必须逐字段比较新旧 `delegate/accept`、scope、mode、reason、handoff、primary owner、blocked actions、`mutation_authority` 和 `direct_dispatch`。旧正例不再触发、旧反例从拒绝变默认继续、Gate 顺序变化、Owner 多主、Skill 缺失或权限扩大都应废弃候选。

既有 Portable/Live Memory 或敏感命名 Finding 必须与瘦身候选的增量回归分离，不能被候选“顺手修复”或误归因。

## Same-session current-primary supplement

# 对 PAISHU 当前提示词进行二次审查，并建立安全瘦身前后对照与验收矩阵
Rollout context: 用户先询问系统提示词是否冗余，随后要求再次审查，并进一步要求制作“整治前/整治后/改动内容/后果/能力与路由风险”的逐项比较表，明确担心优化后能力缺失、路由混乱或路由缺失。本轮全程只读，未修改 Runtime、Portable、Live、Current、路由脚本或记忆。
### Task 1: 二次审查实际装载链与提示词冗余
Outcome: success
Preference signals:
- 用户要求“你再审查一次”，说明对第一次统计口径不完全放心；类似任务应重新核对实际装载路径和热路径，而不是直接复用上次结论。
- 用户关心的是“当前实际运行负担”，不只是仓库文件总大小；未来应区分自动注入、每轮强制读取、按需读取、审计参考和纯镜像。
- 用户对高风险运行时变更保持“先只读 inspect + plan，确认后再执行”的边界；本轮只诊断，没有改动任何资产。
Key steps:
- 核对活动 Runtime Prompt、Live `~/.codex/AGENTS.md`、项目 `AGENTS.md`、Full Prompt、`runtime-version.json`、全局 user-skills 与 Skill catalog 的实际关系。
- 发现 Runtime Prompt 与 Live `~/.codex/AGENTS.md` 是字节一致的源/镜像关系，而不是两份独立热路径内容；两者均为 471 行、40,456 B，SHA-256 为 `7feda192de2ca4e2e81792e08c8036983c33d97be7cc5ae1ddeb0f5fca86524e`。
- 重新区分实际负担：Global Runtime 自动注入约 40,456 B，项目 `AGENTS.md` 约 27,042 B；每轮强制读取 `INDEX.md`、`routing-core.md`、`communication-style.md` 合计约 67,496 B；基础本地治理链约 135 KB。按需加载更多 memory/role/router 文件后，治理文本可达到约 237 KB；完整 Skills catalog 也会增加显著负担，但其由应用生成，不应与 Runtime 文件混为一谈。
- 发现 `Full Prompt` 是审计参考，不在日常热路径；其 116 行、21,225 B，且第 3–5 行明确说明 Runtime 是日常入口、Full 是完整审计参考。
- 通过静态与近似语义比对确认结构性重复：Runtime、Full、项目 `AGENTS.md`、`routing-core.md`、`skill-router-style.md` 等多层重复解释 Authority、CEO/Cleaner/Governance Master/Content Design/Executive Owner Gate、A1/A2、Portable/Live/Current、Queue 与 Owner/Skill 边界。排除 Global 镜像后，核心文档中仍有 `CEO_SCOPE_V1`、`CLEANER_SCOPE_V1`、`PAISHU Source Route` 和 A1/A2 等大量重复出现。
- 发现 Runtime 一方面声明“专业细节不写进主提示词”，另一方面又常驻展开 Agent Gate、Cleaner 预算、P0–P4、Queue lease/状态机、应用交付 schema 等细节，形成目标与实现不一致。
- 发现 `routing-core.md` 约 674 行、49.7 KB，且 Change Log 约占 6.5 KB；其每轮读取要求使历史内容进入热路径。还存在“当前机器契约 6.0.4、routing-core 文档仍写 V5.0”等版本归属漂移信号。
- 验证 `python3 -B scripts/audit_runtime_version_contract.py` 通过，`tests/test_runtime_version_contract.py` 15/15 通过；但验证器要求 Runtime 与 Full 各自包含约 66 个共同治理 marker，说明“审计绿”只证明静态契约/marker 一致，不证明上下文高效。
Failures and how to do differently:
- 初次结论把 Runtime、Live 镜像和 Full Prompt 的总文件体积近似当作常驻负担，二次审查修正为：Live 是镜像，Full 不在日常热路径；以后必须先建立注入清单再计算上下文成本。
- 不能把“删掉重复文字并保留 marker”视为完成；marker 验证可能掩盖路由入口缺失。应把静态结构、策略行为、跨 Gate 顺序和权限边界分开验证。
Reusable knowledge:
- 当前问题严重度可归为“中高程度的结构性冗余”：能力目前未显示失效，但上下文效率与可维护性明显偏低，并存在多副本版本漂移风险。
- 合理方向是“薄 Runtime + Runtime 单源镜像 + 索引式 Full + 只保留项目差异的 `AGENTS.md` + 按需读取详细 contract”，不是直接删除安全规则。
- 建议目标区间只是拟议目标，尚未实现或验证：Runtime 约 12–18 KB、项目 `AGENTS.md` 约 12–16 KB、固定 bootstrap 约 15–25 KB；第一阶段应保守减量，不要一开始追求 70% 以上压缩。
References:
- `skill_system/codex-v5/codex-prompt-v6.0-runtime.md`: 471 行、40,456 B；Runtime 第 14 行声明专业细节应下沉，第 63–169 行却展开大量路由与治理细节。
- `skill_system/codex-v5/codex-prompt-v6.0-full.md`: 116 行、21,225 B；第 3–5 行说明其为审计参考而非日常入口。
- `/Users/hinchamtsang/.codex/AGENTS.md`: 与 Runtime Prompt `cmp=0`，SHA-256 `7feda192de2ca4e2e81792e08c8036983c33d97be7cc5ae1ddeb0f5fca86524e`。
- `AGENTS.md`: 380 行、27,042 B；含项目特有 Required Reads、任务合并、closeout、Current-only、知识与媒体规则，也重复全局路由说明。
- `/Users/hinchamtsang/.codex/skills/yonghu-preferences/user-skills/routing-core.md`: 674 行、49,690 B；每轮读取，包含 Gate、验收和 Change Log。
- `scripts/audit_runtime_version_contract.py`: 静态要求 Runtime/Full 共同 marker；运行结果 `ok=true`，版本 `6.0.4`、兼容面 `6.0`。
### Task 2: 建立提示词瘦身前后逐项比较表与能力/路由保护门禁
- 用户明确要求“做一份比对表格，整治前后的差别，整治之后的后果，改动了什么等等，一项一项比较”，说明未来涉及提示词、路由或治理重构时，应先交付逐项对照矩阵，而不是直接提出或执行删改。
- 用户特别担心“优化后，能力缺失，或者路由混乱，路由缺失就坏事了”，因此每个删减项都必须同时写明唯一新归属、直接后果、潜在风险和硬性验收，不得只报告节省了多少字节。
- 用户接受只读规划但未授权执行；类似请求应保持 `mutation_authority=false`，不自动同步 Live、重建 Current 或修改 Portable。
- 将请求按跨提示词、运行时状态、Skill 生命周期、Custom Agent、权限安全多个治理域处理为只读 `GOVERNANCE_MASTER` 规划；结果为 `GOVERNANCE_MASTER_SCOPE_V1`、`operation=PLAN`、`mutation_authority=false`、`direct_dispatch=false`。
- 固定下一步任务为 `PROMPT_SLIMMING_BASELINE_FREEZE_A1`：先冻结文件哈希、路由黄金样例、规则唯一归属表和精确 diff；不要求新 Queue，不执行写入。
- 逐项比较 Runtime、Live 镜像、Full Prompt、项目 `AGENTS.md`、`INDEX.md`、`routing-core.md`、`skill-router-style.md`、`role-mesh-style.md`、Change Log、验证器、Agent policy scripts、Executive Owner、Live/Current 生命周期等。
- 形成核心策略：第一阶段只优化承载文字，不改变四个 Agent policy scripts、Owner registry、Skill route、权限模型；细节下沉到 canonical contract、routing policy、validator 和冷路径文档。
- 冻结现有行为基线：唯一活动路由 `PAISHU Source Route`；333 个 Skills；16 个 Custom Agents，其中 12 个 Executive Owners；11 个 Agent Skills；16 个 Role Mesh 映射；CEO 104 个 Queue 任务、15 个 G 域、718 个单元测试、35/35 eval、Governance Master 8/8；Cleaner 109 个单元测试、26 个 eval；Content Design 路由/单测通过；Executive Owner authority registry 与 advisory capability map 通过。
- 运行 `validate_runtime_routing_controls.py --format json`，五类路由和 Host Project Control 的正反例均通过：CEO 3、Cleaner 3、Governance Master 3、Content Design 4、Executive Owner 17、Host discipline 5；结果 `ok=true`，`mutation_authority=false`。
- 运行 CEO、Cleaner、Content Design、Executive Owner 和 Runtime contract validators。Cleaner、Content Design、Executive Owner、Runtime 均成功；CEO 最终成功输出 `live_parity=true`、`live_resource_parity=true`、15 个 G 域、104 个 Queue 任务、718 个单测、35/35 eval、Governance Master 8/8。
- `audit_portable_runtime.py` 的整体结果为 `ok=false`，但证据显示主要是既有 Portable/Live memory 差异和敏感文件名命中，不是本轮提示词规划造成；该既有 Finding 必须与未来瘦身回归严格分离，不能顺手处理。
- 一次对不存在的 `scripts/verify-skill-routes.mjs` 进行了查找，得到 `No such file or directory`；未来不要把不存在的路径当作验证入口，应先用 `rg --files` 发现实际 validator。
- CEO validator 单独运行初始超时，但后续通过并输出完整结果；长时间验证应记录 timeout 与最终续跑结果，不能把中途无输出误判为失败或成功。
- `audit_portable_runtime.py` 的整体失败不能直接归因于提示词瘦身；必须冻结既有 memory parity/sensitive-name Finding，新增候选的回归只比较差异增量。
- 不得用“删 marker、放宽 validator”作为单独优化；验证器必须从静态 marker 依赖逐步升级到文件身份、contract 指针、hash/registry 关系与独立行为测试。
- 必须保持的 Gate 顺序：CEO → Cleaner → Governance Master → Content Design → Executive Owner → Skill。
- CEO 命中后是同类任务唯一入口，handoff 必须保留 `route_contract`、`mode`、`match_reason`、`scope`，且 `match_reason` 必须直接复制 policy reason，不能改名或手工重写。
- Cleaner 必须在 CEO miss 后评估；S1/S2 扫描层与 P0–P4 清理优先级正交；高风险治理资产不进入 P0–P4，且保持 review-only/zero-mutation。
- Governance Master 只在 CEO 与 Cleaner 都明确 narrow-owner miss 后启用，至少跨两个治理域和两个 owner，输出只读 `governance-master/route-plan-v1`，不得直接 dispatch、修改、删除、同步或重建。
- Content Design 必须在前三个控制面未保留任务后接管 final/near-final 内容；缺少源材料或本地知识时必须 `waiting_input`，不能编造。
- Executive Owner 每阶段必须恰好一个 primary；12 个 Owner 与歧义、多 primary、未发现 Agent 等反例必须保持失败关闭。
- Portable 是唯一源权威；Live 是镜像；Current 是派生交付面。候选验证前不得替换；即使 Portable 候选通过，Live/fresh-session/Current/checksum/restore/release 仍是独立后续门。
- 瘦身后必须对新旧版本逐字段比较 `delegate/accept`、`scope`、`mode`、`reason`、handoff、primary owner、blocked actions、`mutation_authority/direct_dispatch`；任何旧正例不再触发、旧反例从拒绝变默认继续、Gate 顺序变化、Skill 缺失、Owner 多主或权限扩大，都应立即废弃候选。
- Governance route plan: `route_contract=GOVERNANCE_MASTER_SCOPE_V1`, `scope=GOVERNANCE_MASTER_COORDINATION`, `mode=GOVERNANCE_MASTER`, `operation=PLAN`, `primary_owner=rule-governor`, `mutation_authority=false`, `direct_dispatch=false`。
- Next task ID: `PROMPT_SLIMMING_BASELINE_FREEZE_A1`。
- Baseline validators:
  - `python3 -B scripts/validate_runtime_routing_controls.py --format json`
  - `python3 -B scripts/validate_paishu_ceo_agent.py`
  - `python3 -B scripts/validate_paishu_cleaner_agent.py`
  - `python3 -B scripts/validate_paishu_content_design_agent.py`
  - `python3 -B scripts/validate_paishu_executive_agents.py`
  - `python3 -B scripts/audit_runtime_version_contract.py`
  - `python3 -B scripts/audit_portable_runtime.py`
- Key hard gates: `active_route_count=1`; 333 Skills with no missing/unassigned; 16 Custom Agents/12 Executive Owners; CEO 35/35 and Governance Master 8/8; Cleaner 109 unit tests/26 evals; Queue 104 tasks and G01–G15 complete.
- No files were modified in this rollout; the comparison and target-state rows are proposals, not implemented results.

<!-- PAISHU_UNION_SUPPLEMENT_BEGIN
candidate_created_at=2026-08-28T05:05:00+08:00
authority_scope=portable-owned-staging-candidate
portable_source_sha256=sha256:f162b90d9d1a9fdc11515c009b988f4f3d81b264a2b721a63cac138554d64b71
live_intake_sha256=sha256:162d02a25eab1f1e84cafd24eda0e3c6071b10766b8359c7df15f1167d422e5a
merge_policy=portable-base-plus-live-missing-line-multiset
-->
## PAISHU Live Intake Supplement

thread_id: 01a025e8-07b8-7420-aafa-7e40ab64332a
updated_at: 2026-08-21T20:23:59+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/08/22/rollout-2026-08-22T03-59-18-01a025e8-07b8-7420-aafa-7e40ab64332a.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 



## Task 1: 二次审查实际装载链与提示词冗余

Outcome: success

Preference signals:


Key steps:


Failures and how to do differently:


Reusable knowledge:

References:
## Task 2: 建立提示词瘦身前后逐项比较表与能力/路由保护门禁

<!-- PAISHU_UNION_SUPPLEMENT_END -->
