# Current 内部七项实际验收通过；全局仍为部分验收 — 2026-10-06T21:08:18.690381+08:00

本节为当前结论。以下旧章节按原日期及范围保留为历史证据。

- Source 修复及 Home Live 精确同步已经执行并独立验收。发布失败的
  旧源码捕获记录已追加一条失效登记；原 1,607 条前缀和 1,894 条
  证据索引保持。未将旧捕获哈希改为新哈希，未声称旧测试重新通过。
- 新 Current ZIP SHA-256：81b56cb01b7ec9e90ad949b6c0529b4934b26ebfdddf7ddaf83d3a85b357c75e。
  实物六件及三组侧车、一次完整 CRC、12137 个成员、
  3301 项 Source 投影通过，其中包括证据索引和失效登记。
  338 个 Skill、227 份原归属声明和两件附属文档均已核验。
- 包内实际消费者三例通过（退出 0、0、2），30 件指定成员独立读取，
  篡改附属文档被拒绝，临时消费者目录已不存在。
- 新生产阶段实际执行并独立接受七项：新包构建、运行态一致性、
  恢复、新鲜度、校验和、发布检查、最终状态。旧恢复失败和旧发布
  失败两个完整阶段及原 R180 队列保持；没有重标旧失败结果。
- 当前原生队列 revision=209，原历史状态仍为
  RUNNING/VERIFY；新的有效视图七项通过、无活动租约。
  原 BLOCKED 收尾任务没有通过投影写回。项目交付 hook 单独收尾。
- PAISHU 提供且材料本身没有来源证明的内容，按用户声明登记为
  PAISHU；不再索取原始 ZIP 或资产授权文件。既有上游许可信息保持，
  整包公开分发验收仍未完成。
- 当前实际原始 Memory 差异为 233，raw parity=false，
  actor attribution=unknown；精确宿主写入通道未暴露，Host Memory/DB 写入为 0。
  元数据稳定和 Current 内部通过不能代替原始字节精确一致。
- 全部 Agent 的后台身份、外部账号资源权限及全局隐私仍未验收。
  原外部六件临时产物的历史处置闭环保持，本次没有新增删除。
- 当前续接凭据有三小时有效期。现有 SDK inspect 同样校验期限，
  已成功阶段过期后的重绑定入口尚未实现；不声明跨会话永久可用。
- 无需重复人类授权。需要用户协助的第一步是查看 Codex 设置中
  是否有受支持的记忆导出/恢复入口；详细步骤见同目录协助说明。
- 全局 70% 保留为历史估算，不是当前精确比例；本次内部验收为 7/7。
  角色、进度原模板与样式保持，未新增原生客户端显示或 headless 验收声明。

独立验收：root-observations/ROOT-RESUME-20261006-RELEASE-ACTUAL-REQUIRED7-INDEPENDENT-ACCEPTANCE.json。

<!-- PAISHU_META updated_at=2026-10-06T21:08:18.690381+08:00 last_verified_at=2026-10-06T21:08:18.690381+08:00 authority_scope=project-audit source_hash=sha256:e3b1e4e92dfde9892cd5bfc306a5044f1df9f3ceea6fc91745cf39f45047521c freshness_status=current supersedes=previous-active-Source-window-status-only superseded_by=none -->

# 续接规范源码已验证；Live 同步等待准确目标确认 — 2026-10-06T18:01:25.438820+08:00

本节点取代上一活动结论；旧章节保留各自日期和范围。全局仍为 PARTIAL。

- PAISHU 提供且资料本身没有来源证明的材料，持续按用户声明登记为
  PAISHU；无需再次索取原始 ZIP 或授权文件。新增数据库参考文档已登记，
  补充消费者现覆盖两件精确 Markdown。338 原记录、227 声明与已知许可保持。
- Canonical Source11 已应用；Source1 修复旧 importlib 调用兼容性。
  队列 SDK 新模块传递哈希绑定，原 17 部件和测试断言保持。
- 已安装源码 92 个相关测试通过；原 SDK 953 个测试通过，3 个跳过；
  路由执行评估 35 个通过。首次 427 测试、32 错误原态保留。
- 构建后刷新、独立重绑定、真实子进程验证、失败输出保存、漂移诊断、
  上一失败 epoch 保留和受控续接已实现并经合成 transport 集成验证。
  生产新 epoch 尚未执行，不将合成测试称为实际 Host 写入能力。
- Live4 预检通过；平台自动审批在进程启动前拒绝写入。四个 Home
  前态保持，Live 写入为 0。准确四路径和执行副作用的单次人类确认待回复；
  Root 授权文件不替代平台许可，未绕过或间接执行。
- Source14 派生刷新计划及独立 Current6 构建调用器已准备；Live4
  实际新 posthash 前置未满足，均未执行。旧 Current 六件与 R180 原队列
  保持原哈希；01ecf173… 包已落后新 Source，新包/恢复/七门尚未验收。
- Root 新一次只读采样仍为 233 原始差异，raw parity=false；
  Portable 340、Host 224 元数据条目。此为单次观察，不能充作稳定配对
  或精确对账；Host Memory 写入为 0。
- 附带 CLI 实际离线生成接口已核验：存在 Memory 状态与项目导入类型；
  当前没有已暴露的原始目标精确写入通道。适配层保持未绑定，未调用
  reset/导入、修改 DB、覆写记忆或启动后台服务。
- 桌面控制工具明确拒绝访问 com.openai.codex 设置界面，未读取或修改
  设置。用户协助步骤见 root-observations/HOST-MEMORY-SUPPORTED-CHANNEL-USER-STEPS-20261006.md。
- 原外部六件历史处置闭环保持。后台身份、外部账号资源权限与全局
  隐私尚未验收；Computer History running 只证明捕获状态。
- V7 原角色、模板和样式保持。70% 为历史估算，非当前精确比例；
  没有全局 100%、原生客户端显示或新 headless 验收声明。

Root 项目交付 hook 已执行一次并核验：47 保护目标前后相同，仅生成
0600 非授权提案和只读残留报告；未清理、晋级记忆或额外重跑测试。

Root 独立验收：root-observations/ROOT-CAPABILITY-20261006-SOURCE-AND-HELD-DEPENDENCIES-ACCEPTANCE.json。
Primary 状态包：primary/closure-capability-repair-20261006/PRIMARY-CAPABILITY-EXECUTION-STATUS.json。

<!-- PAISHU_META updated_at=2026-10-06T18:01:25.438820+08:00 last_verified_at=2026-10-06T18:01:25.438820+08:00 authority_scope=project-audit source_hash=sha256:37025e59ce4b2220c6ee9571ed0d61b6e5e80f260cd2a7baae9d35cccfea5012 freshness_status=current supersedes=previous-active-Source-window-status-only superseded_by=none -->

# 当前附属文档归属补充、新包与宿主漂移状态 — 2026-10-06T14:51:17.606899+08:00

本节点取代上一 Source 窗口的活动结论；以下既有章节保持原日期和验收范围。
当前交付为部分验收，全局未闭环，无待重复的人类审批。

- Source5 五个精确目标已落地；43旧回归及22新增测试通过。
  338既有审查记录与227原归属声明保持；新增补充仅覆盖一件精确Markdown文档。
- Source14 原生事务2变化、12字节NO-OP；Source工程953单测、35执行评估、8治理评估通过。
- 新Current ZIP SHA256：01ecf17309e1c2a77c27da03628b82ff4482a42a3d7fa62dc2abf7cebab3d97a。
  482111395字节，12134成员；六件/侧车、一次完整CRC、338 Skill正文投影独立通过。
- 包内Review整体JSON语义保持，Source SHA7481c154…与实际包SHA dc482440…分别登记。
  227原归属声明投影通过；companion1dff53…与原文becf3e…保持精确字节。
- 注册CTO实际迁移消费者两例通过；篡改原文被 rights_supplement_material_drift 拒绝。
  七件必要成员自足；临时fixture已不存在，无重复完整CRC。
- 注册Eyes实际核验36 TOML/18组Source-Live定义；配置中未声明model/reasoning，不推断后台实际模型。
- Memory真实配对采样差异233、raw parity=false；采样内一致。
  构建后Portable0变化、Host侧1文件哈希或元数据变化；归因unknown，Host写0。
- R180 原生RUNNING/VERIFY、0租约：构建及Restore SUCCEEDED；Parity FAILED/attempt1。
  Freshness READY/attempt0，在命令启动前拒绝v8 Host memory drift；Checksum PENDING。
  Release与Final BLOCKED，all7=false；本轮必需Release内部工程套件尚未运行。
- 当前SDK核查未发现适用的构建后Memory重绑定或VERIFY续接入口。
  retry不会更新已成功settlement；无盲重试、后继重跑、取消队列或Source守卫修补。
- CCO新增两个官方端点取证未获得适用旧wrapper的完整许可正文；不提升整包分发权。
  Computer History设置受限实读，不构成后台身份、账号资源权限或全局隐私验收。
- 原外部六件及空目录历史处置闭环保持，不重开；剩余为分发权、精确Host Memory、后台/账号/全局隐私。
- 角色/进度原模板与样式保持；70%是历史估算，未声称原生气泡或新headless验收。

Root独立接受：root-observations/ROOT-NEXT-20261006-R180-SCOPED-PARTIAL-FINAL-ACCEPTANCE.json。
Primary实际日志与当前SDK界面：primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p/supported-remainder-20261006/next-remaining-evidence-20261006/payload-and-channel-verification-20261006/native-q/remaining-evidence-next-20261006/native-r/R180-PARTIAL-VERIFICATION-AND-SUPPORTED-SURFACE-PACKET.json。

<!-- PAISHU_META updated_at=2026-10-06T14:51:17.606899+08:00 last_verified_at=2026-10-06T14:51:17.606899+08:00 authority_scope=project-audit source_hash=sha256:ae072c06e9804a1f5beac68c63f1118e43adab963102707f3aac41256bde8b99 freshness_status=current supersedes=previous-active-Source-window-status-only superseded_by=none -->

# 许可字段修复、Current 重建与内部验收结果

本次本地修复链已闭环；全局状态仍为 PARTIAL。
内部 Current 的七项必需检查全部通过，不能据此宣称完整公共分发、
原始 Host Memory 或后台账号隐私已完成全局验收。

## 实际修复与验证

- Canonical social-card 的 package.json 与 package-lock.json 根许可字段
  从 ISC 改为 SEE LICENSE IN LICENSE，指向原 GNU Affero GPL v3 载体。
  原 LICENSE、source-attribution、SKILL 和其他 JSON 字节保持。
  此项修正没有新增第三方分发授权，也没有改写已知上游所有权。
- 库存 Snapshot 一件更新，仅 social-card tree hash 及更新时间变化；
  其他 337 个 Skill 身份保持。SourceReview 语义 NO-OP。
- Live 精确三件已镜像并独立核对字节及模式。
- 原生 Source14 事务实际完成：2 件治理元数据变化，12 件字节 NO-OP。
- 新 Source STATUS 检查 953 个单元测试、35 个执行评估、8 个治理评估通过。
  必需 Release 门内部按既有契约再次执行 953/35 等检查；没有额外手工
  重跑该套件。不能将实际两次执行写成“全波仅一次”。
- 新注册 Eyes 对 Source/Live 36 件 TOML、18 对配置进行有界观察；
  Root 另行核对物理文件。该证据不证明后台实际执行模型。
- CTO 在新包中读取四个指定载体，许可指针正例与内存缺席载体负例通过。
  CQO 审查冻结证据的归属和范围；不把其未读对象称为独立复核。

## 新 Current

ZIP SHA-256：
72e5906482f15579cab0dfc7732eeb2f47449a921a3bc5d9934d70212425462d

大小 482106142 字节，12132 个成员。
Current 永久交付目录仅六件最新文件；三组校验侧车及安装脚本 0755 通过。
Root 实际一次全 ZIP CRC、338 个选中 Skill 的来源投影、两个许可字段、
Snapshot、原许可/归属载体、227 份所有权声明投影均通过。
该包接受范围仅 current-internal-only。

原生必需七门：构建、Runtime profile、Registry、Restore dry-run、
Freshness、Checksum、Release 均 SUCCEEDED，每门 attempt1。
Runtime 原始审计 ok=false、raw_audit_ok=false；
current_profile_ok=true，exit_contract=explicit-current-profile-v8。
恢复验证明确 memory_restored=false；不得说成 Host Memory 已恢复。
Source 选中代码一致；536 个 Quark 运行态条目保持且未读取正文，
三个既有目录模式差异保持，因此不宣称全磁盘模式一致。

Q200 / CLOSEOUT / PARTIAL：56 SUCCEEDED、40 MANUAL_CHECK、6 SKIPPED。
其他状态均为零，没有活动租约或待重复人类审批。
五个顶层检查命令实际退出 0；14 个辅助 Memory diff 命令退出 1，
如实表示差异，不能统称全部命令退出 0。原构建前后审计七件与
G08/G15 历史状态保持，不用新包成功回填旧时点。

## 补证及剩余三组缺口

1. 完整来源及分发授权：三个锁定版本官方 tarball 的完整性值及七件
   指定许可/NOTICE 已核对，原包指定 social-card 前缀 49 成员已核对。
   这不证明全部内嵌依赖或整包公共分发授权。现行 SourceReview 为
   203 项 manual-review-required、68 项已记录许可但分享前需审查、
   67 项 reviewed-license-and-attribution；分类数量不是新分发许可。
2. 原始 Host Memory：当前 Q 的真实前后只读采样一致，实测 232 项差异，
   raw_memory_parity=false，变更主体 unknown。没有原始字节精确对账的
   受支持通道证据；未覆写 Host Memory。以前的 231 是旧 P 时点事实。
3. 后台身份、外部账号资源权限及全局隐私：CIO 当前工具元数据的七项
   描述已核对，candidate=null。Contacts/Drive 为能力描述，不能说成
   本波实际 profile 调用；既有 GitHub/Gmail/Calendar 调用保持原范围。
   单插件 UI 权限描述不能代替 OAuth/admin 或全局隐私证明。
   已有全 18 个真实命名 duty/intake 返回证据，不额外扩加“全生产 18”、
   FDE E1-E3 或强制加密签名为必需门。

原六件外部临时产物及空目录的历史处置闭环保持，未重开。
本次 Current 的唯一 private expected-map 及父目录已缺席；
无新持久构建 staging。原失败、修复及证据归属保留。
Closeout 仅查询 repetition，未记录本次 DB 事件；Root 实际前后
DB/侧车元数据相同。Primary 未执行项目 hook。

70% 保持历史全局估算，不能作当前精确比例或改写为全局 100%。
V7 使用原角色、模板和样式，只更新事实；未证明原生客户端显示。
项目交付 hook 在 Root 最终核对后执行一次，仅生成非授权项目提案
及只读残留报告；不晋级 Portable/Live Memory，不执行删除。

## 证据入口

- native-q/FINAL-Q-PARENT-PACKET.json：执行主线及严格后审计七件。
- root-observations/ROOT-PAYLOAD-CHANNEL-20261006-Q200-NATIVE-SEVEN-INDEPENDENT-ACCEPTANCE.json
- root-observations/ROOT-PAYLOAD-CHANNEL-20261006-Q-CURRENT6-PHYSICAL-CRC-PROJECTION-ACCEPTANCE.json
- root-observations/ROOT-PAYLOAD-CHANNEL-20261006-Q-TWO-OWNER-SCOPED-INDEPENDENT-ACCEPTANCE.json
- DELIVERY-RECEIPT.json：当前活动指针与最终 hook 引用。

<!-- PAISHU_META updated_at=2026-10-06T06:11:05.614136+08:00 last_verified_at=2026-10-06T06:11:05.614136+08:00 authority_scope=project-audit source_hash=sha256:8eef24f2aebe65892c8247946de3b7c4d5fc1c58b207813170da7598147d313b freshness_status=current supersedes=previous-in-progress-Source2-status superseded_by=none -->

项目交付 hook 实际通过：79 个保护目标前后保持；仅生成一份 0600、
mutation_authority=false 的项目提案及只读残留报告（50 项）。未删除、
晋级 Portable/Live 记忆或写入 Host Memory。收尾回执：
root-observations/ROOT-RESUME-20261006-RELEASE-DELIVERY-CLOSEOUT-ACTUAL-RECEIPT.json。
