# 脚本修复与新 Current 范围验收

本批已闭环：两处真实脚本缺陷已修复，必要治理索引已刷新，新 Current
已完成内部七门与独立验收。全局状态仍为 PARTIAL；本批接受不改变原始
Host Memory、整包公开分发、后台身份与外部账号的未验收状态。

## 修复及真实行为

| 文件 | 原问题 | 修复后行为 | Source SHA-256 |
|---|---|---|---|
| `scripts/post_delivery_closeout.sh` | macOS Bash 3.2 在只传 title/summary 时，空数组展开触发 unbound variable | 可选数组为空时不展开；最小参数交付命令成功 | `c4e1a5a5b917e1d7a55d63ce973205fcd1cb0b58eb74d76776f03e1e3e5c3220` |
| `scripts/verify_restored_runtime.sh` | 未知及多余参数未在恢复流程前拒绝 | 只允许零参数或单个 guard-only 参数；非法参数先退出 2 | `d31bebc516ce0b86eaa8b90b9c4947852586009a971c2d133afae75402e0b85c` |

两文件权限仍为 0755。修复没有改变来源许可、用户资料或 Host Memory。

有限行为证据包括最小参数成功、非法参数拒绝、嵌套环境中的提前拒绝、
第二阶段注入失败与恢复。恢复运行追加另一份独立 proposal，不是幂等
去重。原空数组失败、旧校验器进入 guard 的证据均保留。

## 执行与验收

- 同一 Queue ID 延续到原生 N200；前驱 M201 终止，原任务记录与事件前缀保留。
- Source14 精确事务执行成功，其中 2 件内容变化、12 件字节不变。
- Snapshot 预览只有时间字段差异，按语义无变化处理；未写 Snapshot 或 Home Live。
- 核心 953 项、35 个评估及 8 个治理检查执行通过，原有跳过保留。
- 另外 14 项既有 closeout 合同回归通过。
- CQO 实际审查 41 件批准证据；Primary 与 Root 独立核对，接受有限审查范围。
- Fresh Agent Eyes 实际读取 36 个 TOML，18 组 Portable/Live 字节一致。
- CTO 从新 ZIP 精确取出 4 个脚本成员，执行 3 个隔离用例，退出码为 0/2/2。
  原始日志、成员哈希、非授权 proposal 与临时目录缺席由 Primary/Root 验证。
- 真实必需七门全部 SUCCEEDED，均为 attempt 1：构建、运行时一致性、注册发现、
  恢复、新鲜度、校验和、发布检查。注册发现发生在构建前，没有重复执行。
- 恢复门明确报告 `memory_restored=false`；接受范围为代码、Skills、Agents
  与运行提示词。发布门也明确保留原始 Memory 差异。

## Current 实际交付

ZIP SHA-256：
`51394e65e2aaaa94fae2f227671387a3a5cbb579aba2445314de786ee3283555`

482,077,103 字节，12,123 个成员。永久 Current 表面恰好六件：ZIP、安装器、
运行提示词与三份校验侧车。Root 独立 CRC 只执行一次；六件哈希、侧车、
两处新脚本、治理投影、227 份归属说明及本范围 32 份原 LICENSE 均通过。

运行治理 manifest 使用既有内部来源选择投影，合法增加 raw_source_counts
与来源策略哈希。Root 首次检查误按字面 Source 比较该 manifest，已保留失败；
后续使用未改动的 Source 投影方法校正检查，没有重建包或重复 CRC。

## 当前队列与剩余条件

Queue：`queue-b4338a1fc282c8e06cd840f1`

N200 SHA-256：
`5151abdb9ff00b7b7c967d33829f39eacc2020140890d796abcda759b5ef7ec4`

PARTIAL / CLOSEOUT；56 成功、40 人工核验、6 跳过；失败、阻塞、待审批、
待运行、运行中任务与租约均为零。40 条人工核验含证据与能力边界，不能
当作本批还有 40 个可直接修复的错误。

1. 用户无来源资料的 PAISHU 声明归属规则及 227 项说明继续有效；41 项明确
   第三方来源保留，2 项已有归属不重复，1 项安全保留不读正文。该声明不
   自动成为 MIT 或整包公开分发许可。来源审查计数 206/65/67 保持。
2. 新 N 只读结算实测原始 Host Memory 差异 231，前后清单一致，raw parity=false。
   Current 内部 V8 配置就绪，不代表 Host Memory 原始字节已对账。
3. 具名 Agent 的实际有界任务已执行；完整 18 项生产流程、后台身份、OAuth
   与全局隐私证据仍不足。CIO 新派发曾被实际槽位限制拒绝，不能算作成功调用；
   当前工具发现没有新增精确对账或账号验收通道。
4. SG 正向任务仍需其合同要求的精确人类目标与真实 Owner 收据。
5. Cleaner 原治理候选没有新增可执行处置入口；前批两件精确临时文件已处置，
   本批测试目录也已处置。没有扩大删除范围或把只读报告当作清理授权。
6. 本批 N 未新增 SDK 事件或回填历史。旧 K 写入重叠仍保留未接受状态；
   本批顺序执行与原生收据接受范围单独记录。

角色及进度继续使用原模板、原样式，只更新证据标签。70% 是旧阶段估算，
不是实时剩余任务比例；本批闭环不会被标成全局 100%。没有新增原生显示证明。

## 首次失败与证据边界

首次 fixture 空数组失败、预览输出路径拒绝、参数标签误传、任务 ID 查询
拒绝、phase 请求类型错误、SDK 环境/字段检查及 Markdown 字段检查错误均
保留。修复后产生新证据；没有改写历史失败、冒用子 Agent 验收、重跑 CRC
或将有限 Shell 用例称为全部自动化覆盖。

## 关键回执

- `root-observations/ROOT-SCRIPT2-N200-TERMINAL-REQUIRED7-SCOPED-ACCEPTANCE.json`
- `root-observations/ROOT-SCRIPT2-N-CURRENT6-PHYSICAL-CRC-PROJECTION-ACCEPTANCE.json`
- `root-observations/ROOT-SCRIPT2-N-PACKAGED-CLI-INDEPENDENT-ACCEPTANCE.json`
- `root-observations/ROOT-SCRIPT2-N126-SOURCE14-PHYSICAL-INDEPENDENT-ACCEPTANCE.json`
- `root-observations/ROOT-SCRIPT2-N173-FRESH-PROFILE-INDEPENDENT-ACCEPTANCE.json`
- `root-observations/ROOT-SCRIPT2-CQO-SCOPED-INDEPENDENT-ACCEPTANCE.json`
- `root-observations/ROOT-SCRIPT2-V7-ORIGINAL-UI-ACCEPTANCE.json`

以上路径相对于本报告所在目录。Root 交付收尾结果另附于本报告末尾。

<!-- PAISHU_META updated_at=2026-10-05 last_verified_at=2026-10-05 authority_scope=project-audit source_hash=sha256:21c0f78478e1dff46566676a900904c059d73e1500b5b5e44ed084f0d2527bbb freshness_status=current supersedes=previous-active-evidence-node superseded_by=none -->

## 实际交付收尾

Root 项目交付 hook 实际执行一次，退出 0。生成一份 0600、
mutation_authority=false 的项目 proposal；只读报告 50 个候选，删除 0。
没有 Portable/Live/Host Memory 晋级、同步或新 SDK 事件。

Proposal：`memory_staging/post-delivery/20261005-163140-564229-PAISHU脚本修复与Current范围闭环.md`

Proposal SHA-256：`ac60d88f36c1f4ea442149cc33bff6309dfb4687d76c38607bc7d54631f67427`

收尾回执：`root-observations/ROOT-SCRIPT2-DELIVERY-CLOSEOUT-ACTUAL-RECEIPT.json`。
