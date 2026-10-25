# 本轮治理残余与内部 Current 交付验收

当前结果：本批已授权可执行修复与内部 Current 验收完成。
全系统仍为 **PARTIAL**；不是全域动态、原始 Memory 或对外许可全绿。

唯一队列 `queue-20261001-sol-residual-doc-successor.json`，修订 `200`，原生 `PARTIAL/CLOSEOUT`；无 READY、RUNNING、WAITING_APPROVAL 或 FAILED。历史旧队列199→200合法终止、第一次继任失败和修复证据全部保留。

## 实际修复

| 问题 | 实际处理 | 验收边界 |
|---|---|---|
| Live print-image 目录0755 | 精确收紧0700；inode/dev/owner不变 | 另外3个Live目录更严格0700保留；不是原始mode全一致 |
| CURRENT_RUNTIME旧入口 | 已追加日期限定事实checkpoint，旧正文完整保留 | audit排除位置，不改变Current源；最终200checkpoint已由Root独立guarded prepend写入，旧body完整保留 |
| 两个被Current捕获的状态入口未清楚区分历史 | .ai_project.md与docs/CURRENT_OPERATING_STATE.md极小历史说明/最新audit指针 | 保留旧221/354事实、完整原历史，不以新数字覆写过去 |
| Cleaner API/候选/注册CLI授权描述混淆 | docs/governance/paishu-cleaner-agent.md说明registeredCLI默认零写、Python分支存在但不能推导许可 | 代码/权限/删除条件未弱化；50候选/0删除，候选promotion缺口真实保留 |
| 文档改动使证据和图谱适用性漂移 | 两ledger各追加1真实行，旧字节前缀完整；仅3语义复核graph绑定更新 | Python1894/1607错误0警告0；不机械重刷旧hash |
| Source变化使旧Currentaee过期 | 原生exact14批准事务与新Source338/RootV8冻结；一次exactCurrent6重建 | 两derived变化仅RuntimeGov与staged457时点；Source代码/Live/HostMemory不变 |

## 真实验证

- 新Current ZIP：`2d6a9bd01ebe9e1bf161e2d4aec9e716a30352bd6db3065da9334ab7c4cddc16`，481476366字节、11835成员、338 selected Skills。
- Root独立：CRC、零重复、exact6、三checksum对、7投影、6修复Source文档/ledger/graph、完整Source选择全部通过。
- 原生7门：Build、Parity、Restore、Freshness、Checksum、完整Release、FinalStatus全部SUCCEEDED。Restore/Release各首次成功，600预算/原max不变。
- Source953套件950通过、3既有skip；35路由/8master为真实pre evidence。最终新包完整Release实际重新执行mandatory Source953/130/相关negative，不用旧结果代替新包。
- Restore实际outer739/113字节与原生命令SHA匹配；独立preflight197.596秒只作前置，两次流分别保留。Memoryrestored=false、overall raw acceptance=false保留。
- 完整Release实际exit0/32562stdout/753stderr与native一致；stderr为negativefixture，不掩盖实际ZIP零重复。
- 独立前/后七件：pre133000与post133001；post7/15/68/8/25371/errors[]/risky。25371是既有命名记录账实范围；14目标仅11在原库存，另外3README由独立14receipt验收，无虚增覆盖。非14历史timestamp/hash/status保留。
- AUDIT与REMEDIATE各1去敏repetition事件，真实平台允许后record；只读3次/2独立run查询，无自动Skill/Agent进化。

## 保留的边界

- HostMemory观察-only，当前窗口before=after，226原始差异/rawparityfalse、actorunknown；零HostMemory写/覆盖/恢复。
- 213公开分发受限，其中194缺wholeSkill/intake适配证明；25URL线索与4官方当前HEAD/许可补证均不能授新版权，0新publicgrant。
- Source18TOML身份前后不变；本批实际CTO1正负响应验收。CFO触发Host threadlimit后停止，不换身份或CLI绕cap；不证明18调用、未命名路由或模型backend。
- UI fragment可生成；native Codex观察被Host安全能力拒绝，显示样式实际可见性unknown，不声称已改客户端。
- Quark536runtime entries仅metadata，3Live更严格mode保留；selected code parity通过不等于rawdiskparity。外部自动化/账户/全隐私完整性仍未知。
- 安全清理0删除；知识/私人Memory路径保护，Cleaner未受批变更分支不能用于绕过。

## 历史与交付

First failures retained: Source dependency audit, first successor prestate mismatch, target order binding拒绝及Root精确rebind、artifact schema/reference修复、typed/API入口参数或slug beforeclaim拒绝。无倒签、无历史SUCCESS替换、无阈值/max/engine改动。

本Summary及receipt只写audit排除位置；captured Source文档/manifest冻结后没有再写。通用post-delivery hook本批仅Root运行一次，实际生成1个0600/mutation_authority=false项目提案与50个只读残留候选，零删除/零Canonical-Live Memory同步。Primary未运行hook；不会因新提案回刷457生成时点manifest或重建Current。Root子过程exit code未单独保留，不能编为exit0。

## 验收证据

- [ROOT-SOURCE-DOC3-ACTUAL-ACCEPTANCE.json](root-observations/ROOT-SOURCE-DOC3-ACTUAL-ACCEPTANCE.json) SHA-256 `55d19871360f271376d2aadcdc1809cbc17dc9ff15ca01a1d56f6481e36cf4d3`
- [ROOT-G09-AND-NATIVE-SUCCESSOR-ACCEPTANCE.json](root-observations/ROOT-G09-AND-NATIVE-SUCCESSOR-ACCEPTANCE.json) SHA-256 `1e35d08b58913c4f75eac30a5e3114cbac302fd159d49e24b89fd74f7b83e84f`
- [ROOT-MODE-ACTUAL-STAT-ACCEPTANCE.json](root-observations/ROOT-MODE-ACTUAL-STAT-ACCEPTANCE.json) SHA-256 `c3e7789f449b3c4b9df25515937197c33f9c2adbac43df967232153033eda8bb`
- [ROOT-CURRENT-RUNTIME-CHECKPOINT-ACCEPTANCE.json](root-observations/ROOT-CURRENT-RUNTIME-CHECKPOINT-ACCEPTANCE.json) SHA-256 `45ea183838192c0638a0f713d8d003efc26d36252f047cf5d8e0967b03d382a1`
- [ROOT-CTO-EXPLICIT-PROBE-ACCEPTANCE.json](root-observations/ROOT-CTO-EXPLICIT-PROBE-ACCEPTANCE.json) SHA-256 `5ed3c5267af720d9fb5681cb261944589d9a1b41a1c9bbf96f4a1f69fcf0bb65`
- [ROOT-RIGHTS4-OFFICIAL-CURRENT-HEAD-FALLBACK.json](root-observations/ROOT-RIGHTS4-OFFICIAL-CURRENT-HEAD-FALLBACK.json) SHA-256 `856fcbce6d1105cc31c1b60163e695104ce61cf1b3b2ec390b7200990dc070f1`
- [ROOT-FINAL-SOURCE338-AND-EXACT14-INDEPENDENT-ACCEPTANCE.json](root-observations/ROOT-FINAL-SOURCE338-AND-EXACT14-INDEPENDENT-ACCEPTANCE.json) SHA-256 `790d516d45f1b204d1720f1231e01b04f060175d0548f48ac1f64159d852c802`
- [ROOT-POST133001-SEVEN-INDEPENDENT-ACCEPTANCE.json](root-observations/ROOT-POST133001-SEVEN-INDEPENDENT-ACCEPTANCE.json) SHA-256 `4cbb98a89769f2ce2174254f1066ace563af8c2e5b3be585b12bd0d11ea402b5`
- [ROOT-NEW-CURRENT-INDEPENDENT-ACCEPTANCE.json](root-observations/ROOT-NEW-CURRENT-INDEPENDENT-ACCEPTANCE.json) SHA-256 `bfbf52eb8a9758b7200660582c42e0e985e04fa71e9c9ddd686c7a9e84a41984`
- [ROOT-CURRENT4-NATIVE-STREAM-INDEPENDENT-ACCEPTANCE.json](root-observations/ROOT-CURRENT4-NATIVE-STREAM-INDEPENDENT-ACCEPTANCE.json) SHA-256 `b3e93a149aee2687b175b77b0dfcbdd1c2d24c2ea06fcec51e5eafecbe0fbbc2`
- [ROOT-RELEASE-NATIVE-INDEPENDENT-ACCEPTANCE.json](root-observations/ROOT-RELEASE-NATIVE-INDEPENDENT-ACCEPTANCE.json) SHA-256 `ab780468070d3aa957f7bb384b4883077112cb3f807c58d471d15e44357a9cdf`
- [REMEDIATE-REPETITION-ACTUAL-RECEIPT.json](REMEDIATE-REPETITION-ACTUAL-RECEIPT.json) SHA-256 `f5f22b97fd36413efc2d522db479fc2c20e3a724b684b4d9ecc6b2869f343fb4`
- [REMEDIATE-REPETITION-QUERY-ACTUAL.json](REMEDIATE-REPETITION-QUERY-ACTUAL.json) SHA-256 `092341a188ee285b220a110e632697c671a06a25ba1bc59f75a21c38967e28f0`

## 最终两项收尾事实

- Root已精确更新audit排除位置CURRENT_RUNTIME.md：post `9333af49146ddb5158b2cf6fc8a5184185d2bb274b201756207eccb552d69024`/0644，旧完整正文与历史suffix保留；captured两个状态入口没有再改。
- 实际项目提案：`memory_staging/post-delivery/20261001-164209-436310-残余治理源修复与内部Current閉环-20261001.md`，0600，`Mutation Authority: false`；只读50候选/零删除，无自动Memory推广。
- Root首次验收将prose marker误当YAML，验后assertion错误保留；独立按真实marker/权限/报告/空stderr重验接受，未重跑hook。过程exit code未单独保存，报告仅接受实际产物与边界。
- [ROOT-FINAL-CHECKPOINT200-ACTUAL-ACCEPTANCE.json](root-observations/ROOT-FINAL-CHECKPOINT200-ACTUAL-ACCEPTANCE.json) SHA-256 `eece32f28e8395db03fdbb6728e23991fc97f4d2642a26b5b3717d55645e59b8`
- [ROOT-POST-DELIVERY-ACTUAL-RECEIPT.json](root-observations/ROOT-POST-DELIVERY-ACTUAL-RECEIPT.json) SHA-256 `fdcc1ee4dde1c9ff926d90d598a0f94fe8877eddac2e096efbd1c897da1c728e`

Root post-hook再次独立接受：Current6最终SHA、Source7/freeze77均不变，完整source inventory→新ZIP Selection.validate_zip通过；native200/PARTIAL-CLOSEOUT且无active/failed。[ROOT-POST-HOOK-CURRENT-SOURCE-UNCHANGED.json](root-observations/ROOT-POST-HOOK-CURRENT-SOURCE-UNCHANGED.json) SHA-256 `9a80276e359f7cb8d2f43fac9307ded79911b9a9915cb386f32e7ac813dfeb05`。
