# Terminal epoch 技术诊断与最小修复计划

状态：complete（只读诊断和修复 PLAN 已完成；代码修复、Queue 终止、successor 均未执行）。
Owner：paishu-cto-agent；Primary：/root/residual_primary_v2。
Skill：debugging-and-error-recovery，完整入口已读取并用于复现证据、定位和回归设计。
mutation_authority=false；知识 KG0；不写长期记忆。不访问 sessions/log/credential/provider。

## 当前证据与结论

旧 Queue 当前 SHA-256 fd2e58be45a22f3e43f577bd9bafaed382d6b60cfd05bfc51ceb5d3083c3bcf9；rev199；PARTIAL/CLOSEOUT；0 leases。本子任务直接读取 Queue JSON 并核对以上值，没有修改任何 Queue。

现有 stock historical-terminal 接口确实存在，但只对 engine/approval 等身份历史化；并未支持 V8 settlement 与命令参数的完整历史回放。Primary 已实际复验 validate_queue_termination_source 和 supersede_authorization_bindings 两接口，均在同一调用链失败，本子任务依照授权未重复 ordinary load 或 Host Memory 扫描。

首个失败链：part_05:66/86 validate_queue_termination_source → part_08:541/547 成功 command argv 校验 → part_11:639/654 handler_argv → part_17:44 validate_v8_profile_live_binding → current_profile_v8:182/186 live_binding → current_profile_memory_snapshot（part_15:637）→ ProfileError: v8 Host memory drift。

这是历史成功命令证据被当前 epoch 条件重新解释。不能删除普通校验、修改 settlement、重置 after、复制 Memory，或用 argv/evidence 自证正确绕过校验。part_08 现有 _historical_command_argv 通道只允许 verify_catalog=false 且 catalog-drift engine 上下文；直接将其复用到普通 catalog 不漂移的终止入口会被 part_08:370 拒绝，也会扩大该老接口含义。

## 后续校验，不能只改首个失败点

1. part_08:603/604 对存量非 command 结果调用 validate_result；part_10:542/545 → part_17:38/40 → CurrentProfileV8.validate_settlement。该路径不比较当前 Host snapshot，但仍要求当前 Root envelope 信任上下文、未过期窗口、implementation/policy 字节及 source binding 一致。即使 argv 问题修复，未来 envelope 过期或源版本变化仍可能使历史 terminal replay 失效。此时不能从旧 settlement 自取 trusted digest。
2. Current build 的固定结果和已 settled delegated Current build 都会进入 validate_current_build_settlement_receipt（part_10:338、439、553）。它保留 exact-six、approval prehash、posthash 和当前六文件字节验证。目前不是已证实的 Host epoch 阻断；本计划保留该保护。Current 字节后续变化应独立失败，不可借本修复忽略。
3. supersede_authorization_bindings → terminal source；validate_supersede_authorization 再次重算绑定；supersede 前置和 _write_terminated_queue 后置又各调用 terminal source。修复必须覆盖终止前 PARTIAL 与终止后 CANCELLED 两种形态，不能只让第一遍读取通过。
4. successor_from_terminated:283 ordinary load 失败时仅捕获 QueueError。当前 ProfileError 是 ValueError，并非 QueueError，所以该异常不会进入 part_09:290 的历史回退。应仅在这处接收经确认的 V8 ProfileError 并转入同一严格 terminal validator；不得宽泛捕获 ValueError/Exception，亦不得绕开历史 validator。predecessor 的终止 marker、successor_required、新 run_id 和 fresh STATUS→AUDIT init 仍必须全部验证。

## 最小分阶段修复计划（未编写候选代码）

阶段 A：只处理当前仍有效 Root context 下的 Host epoch 漂移。这是当前目标的最小必要变更，不扩展到已过期 envelope 或 Current 漂移。

精确代码目标（均在 portable-runtime/.codex/agents/paishu-ceo-agent/scripts）：
- task_queue_parts/part_05.py：validate_queue_termination_source 创建唯一私有 terminal-replay context。绑定 canonical path、queue_id/run_id、source revision、当前 source SHA、settlement 完整结果 hash、successful-result hashes；只接受 lease-free PARTIAL/CLOSEOUT 或由 exact supersede marker 推导的 CANCELLED/CLOSEOUT。既有 catalog、engine、audit、approval、successful-result 校验保留。
- task_queue_parts/part_08.py：新增私有 terminal context 参数并验证它，仅传给历史成功 command 的 argv 校验；默认 None 仍走现有 handler_argv。不改老 _historical_command_argv 的 catalog-drift 限制，也不更改普通 load/claim/mutate。
- task_queue_parts/part_11.py：将 handler argv 的 deterministic construction 与 active profile validation 分开。在上述严格 terminal context 下只针对 VERIFY-PACKAGE-FRESHNESS 的 V8 分支，用 _v8_profile(queue).validate_settlement + exact-six target/project 校验重建 argv，不调用 live_binding/current snapshot；普通 handler_argv 和 execute 仍调用 live_binding。不能返回 record.command_evidence.argv 作为 expected argv。
- task_queue_parts/part_09.py：successor_from_terminated 的 ordinary-load 失败仅对已知 V8 ProfileError 转交 terminal validator，历史回退失败仍停止；fresh init 不继承 result/plan/approval/lease/attempts。

current_profile_v8.py、part_17.py 中 active strict 函数无需删改，current_profile_memory_snapshot 无需触碰。part_10.py 无需变更，因为当前最小方案继续要求完整 settlement/receipt 校验和当前可信 envelope；这项限制必须在验收报告明确。

阶段 B：若业务要求存量结算在 Root envelope 过期后仍可终止，另冻结历史验证 contract 再实施。不能让阶段 A 暗中将“有效的当前独立 Root context”降为“settlement 自证”。候选目标为 current_profile_v8.py 的纯结构/历史 authority-time 校验、part_17.py 的显式 trusted historical context adapter 和模块 hash pin、part_10.py validate_result 的私有 context 透传、part_08.py 对 stored_result 透传。历史 context 必须由独立审阅的精确终止授权绑定，保留原 envelope/hash/审批证据、settlement 结果 hash、before==after、schema、proof refs、exact-six、source/implementation 历史字节 hash 及源时间窗适用性；不得导入旧可执行 engine 或读取被禁止的 session/log。源证据缺失时 waiting_input/manual_check，不能推测补齐。

## 调用图与安全边界

终止专用：bindings / supersede / terminal publish / successor fallback → validate_queue_termination_source → terminal context → validate_queue_data → historical deterministic argv + 完整 stored result/approval/receipt 校验。

当前活跃：load_queue / claim_task / execute / complete_task / Current build / runtime parity / package freshness → 原有 strict handler_argv/live_binding/current_settlement_snapshot/prestate/zip validation。不得传 terminal context。历史成功结果不变，active 仍按当前 epoch 拒绝。

## 必须完成的验收

正例：同一冻结 source Queue rev199/hash、0leases，模拟独立 Host epoch 增量时，terminal validator 和 bindings 成功；ordinary load 同时仍拒绝。模拟 supersede 后 CANCELLED source 再验证成功；successor 只从该 marker 建立新的 STATUS→AUDIT 数据，无原审批/执行继承。现有 fresh settlement、Current build、memory freshness 正常态仍通过。

负例：active RUNNING/READY source、非CLOSEOUT、任何 lease、篡改 source revision/hash/path、settlement 任一字段、before/after 不一致、伪造 Root digest、重复 evidence refs、argv 不同、成功结果 hash 改变、catalog/engine/audit/approval drift、Current posthash drift均拒绝。普通 claim/execute/build/complete settlement 在 Host memory drift 下必须继续拒绝。阶段 A 中 envelope 到期仍拒绝并明确阶段 B 尚未实现，不能宣称跨期完整历史接口。

测试目标：现有 tests/test_current_profile_v8.py 保留 memory drift 与 Root context 负例；新增一个隔离 temporary fixture 的 terminal-only 集成测试文件，覆盖 bindings→supersede前后→successor fallback 和 active 负例。禁止测试写真实 Queue、Current、Memory；不能以 monkeypatch live_binding 成功充当集成证明。

## 提交 Primary 的下一步

Primary 接受诊断后冻结阶段 A 精确目标与 prehash、候选验收和授权边界，再由有权治理 Owner 生成候选；先在隔离 fixture 验证，独立验收后才允许另行授权 Portable promotion / Live sync / Queue supersede。此报告不授予任何上述动作。完整源码、契约和 Queue hashes 见 SOURCE-HASHES.json。

记忆只用于历史边界提醒（MEMORY.md:773）；所有当前诊断结论以本次源码与 Queue 字节为准。未运行 closeout hook：授权仅限本 task-owned 报告目录，closeout 的 memory_staging 写入超出本有界手册。
