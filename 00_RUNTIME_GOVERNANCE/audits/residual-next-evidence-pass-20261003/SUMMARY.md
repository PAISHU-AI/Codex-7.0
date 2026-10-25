# F 剩余证据与运行修复交付 — 2026-10-03

本批可执行的 Source、精确 Live 与内部 Current 范围已通过 Root 独立验收。
全局状态保持 PARTIAL；70% 是既有阶段权重估算，global_accepted=false。
内部范围验收不构成整包公开分发、原始 Host Memory 对账或全宿主能力验收。

## 已接受的实际结果

- 原生同 ID Queue `queue-b4338a1fc282c8e06cd840f1`，revision 199，
  `PARTIAL/CLOSEOUT`；54 SUCCEEDED、43 MANUAL_CHECK、5 SKIPPED。
  FAILED、BLOCKED、PENDING、READY、RUNNING、WAITING_APPROVAL 均为零，无活动 lease。
- BUILD、PARITY、REGISTRY、RESTORE、FRESHNESS、CHECKSUM、RELEASE 七门均为原生
  SUCCEEDED。Registry 使用真实 36 文件对及 18 个命名样本的收据，未运行子进程，
  exit=null；其余六门真实子进程 exit=0。G15 的 exact14 与 Current6 原生结算均
  finding_closed=true。没有把先前 deferred metadata 回执当作物理执行。
- 许可修复保留原始上游 copyright/LICENSE/NOTICE；新增 PAISHU 当前贡献声明只覆盖
  自有或有权许可贡献。Anthropic 两项、Supabase、五项 Superpowers 的归属证据已补。
  四项 HTML vendor 许可与两项 Bento 字体 OFL 原件已补；复合依赖与图像权利仍受限。
- RLS 文档改正可信 helper owner、条件权限、authenticated 使用范围和行依赖执行说明。
  这是教学文档修复，没有部署 SQL、执行迁移或声称数据库运行验收。
- 历史 Queue 终态校验保留完整原记录、原授权到期和四实现字节约束；新 Source epoch
  及实际 Current 替换后均通过只读历史校验。旧 envelope 截止
  2026-10-10T07:24:50.611735Z，不能作为永久豁免。
- 当前 snapshot 与精确 Live26 已真实同步并逐文件接受。Source953 suite 退出0，
  35/35 路由用例、8/8治理用例通过；本次输出未报告 skip count。
  另完成真实恢复、发布回归、Current 完整 CRC、安全路径、六件目录、三侧车和26个
  关键 Source 成员字节比对。

## 当前内部包

- 路径：`输出/资产包工作区/Current/PAISHU-Codex-Current.zip`
- SHA-256：`72b38eed8502ce78b43e9e6417e97ed9995c196f69d48efee1062c059a854064`
- 481,563,133 bytes；11,873 members；338 selected Skills。
- 永久 Current 目录精确六件，三项 checksum 侧车均匹配。
- 包内仅含 `CURRENT_PACKAGE_RUNTIME.md` 的 Memory 范围说明；memory_restored=false。
- 内部 Current-profile release 通过；没有对外发布、公共整包许可或 Mac/Win 新分发。

## 四项原始问题的处置及剩余边界

| 问题 | 真实处置与剩余证据 |
|---|---|
| 完整分发许可 | 当前338项分类为206 manual、77 license-recorded、55 reviewed。分类是证据状态；历史213项未自动获得权利。HTML复合依赖、factory内部限制、Bento历史素材、Quark缺许可及Vercel wrapper范围仍需逐项证据。未知项保持分发限制。 |
| Host Memory | 当前325 Portable文件、173 Live文件，230原始差异，raw parity=false；本次前后库存相同、零写入。没有受支持的精确字节对账通道。内部包投影不代替该验收。 |
| Agent、账号、隐私 | 18个真实命名身份：17个有限职责/审查样本和1个拒绝越界边界样本。完整工作流、匿名Host选择、后台身份、外部账号资源授权及全局隐私未验收。产品选项/配置不能代替相应证明。 |
| 外部六件临时产物 | 既有阶段已按精确处置收据完成。本批无新增删除、外部处置或广泛清理；只读残留候选不是自动删除授权。 |

selected code parity 可接受；raw disk/mode parity 仍为 false。
Quark 的536项差异属于原有 metadata-only 范围，三项 Live 目录模式差异保留；
本批未读取 Quark 正文或擅自统一权限。

## 可追溯证据

- Root终审：`root-observations/ROOT-FINAL-F-NATIVE-BOUNDED-ACCEPTANCE-199.json`
  SHA-256 `1d0921156357566e80fdd5ee8945ffb3f4741abca7fc5e3d07ec9614fb40e7b7`。
- Primary七门原生包：`primary/lifecycle-f/F-FINAL-BOUNDED-NATIVE-DELIVERY-PACKET.json`
  SHA-256 `2c22e4c2d4a2541b9119af8a5a01ead408fb71600296af687ee7600400baa88b`。
- Current物理验收：`root-observations/ROOT-F-CURRENT6-FULL-CRC-AND-26-MEMBERS-ACCEPTANCE.json`
  SHA-256 `6182724774cc63d717ea09d4ae390c07707c73d1330fa7caf04b38bd9f76c0f7`。
- Queue SHA-256 `f9240599845201558188436f893ed29a12f9a4dd910030dd4c341123d2248625`。

F 命令索引日志未覆写；旧 E checksum 首 stdout 覆写的历史限制保留。
此前失败检查、断言修复及队列继任记录保留，未改称初次成功。
Root终验首次只读断言使用不存在的 settlement 字段，已根据原生 A3/A4 字段修正并
取得新成功证据；该失败未修改 Queue 或运行资产。

## 交付登记边界

本交付执行一次项目 post-delivery closeout：仅暂存 mutation_authority=false
项目记忆提案并输出只读残留报告。其实际收据另见
`root-observations/ROOT-F-PROJECT-CLOSEOUT-RECEIPT.json`。
不更新全局记忆、Portable/Live Memory 或 Obsidian，不安装、不发布、不后台监控。
Host repetition DB 本批仅只读查询，knowledge-only，不触发 Factory 或自动推广。
