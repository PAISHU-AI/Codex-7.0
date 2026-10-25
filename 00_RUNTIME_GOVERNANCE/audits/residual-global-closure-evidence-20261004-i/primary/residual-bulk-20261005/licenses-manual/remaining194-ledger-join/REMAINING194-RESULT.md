# 剩余 194 项来源台账关联结果

状态：partial。194/194 完整分流已完成，公共分发权利未闭环；等待 Primary/Root 验收。

| 精确分类 | 数量 | 证据边界 |
| --- | ---: | --- |
| source-byte-bound | 56 | 当前 SKILL.md 与原始摄取 ledger SHA 一致；不证明 LICENSE 或整树权利 |
| drifted-adaptation | 51 | 存在同名历史原始 SHA，但当前字节不同，需要实际改编变更链 |
| no-lineage | 87 | 在该原始 ledger 中没有精确名称来源链，不否定外部可能存在材料 |
| safety-excluded | 0 | 已查 SourceReview/历史 STOPPED 元数据无声明 hold；不声称全局安全检查通过 |

范围为当前 manual206 减去原 first12，精确等于 194；NEXT11 纳入这 194 一次。原 first12、公开定位及其先前 64 个证据文件未覆盖写入或重新执行；本次仅校验保护哈希。

194 项读取当前 SKILL.md 的 SHA256 仅用于哈希，不解释或输出正文；如出现 hold/链接则使用旧 byte-inventory 元数据并排除新正文读取。声明检查与历史 STOPPED 为空已记录。文件名前缀只用于合法文件 locator，不把现有 LICENSE 文件名当成完整许可或产权。

历史来源关联：107 项有精确 ledger 名称关联，其中 56 字节一致、51 已变化。所有相关原始 tree/hash/origin/copy/install 字段保留。原始 PAI-zong-NB 目录当前缺失，根许可证历史为缺失；其原 ZIP 路径/hash 未在该 ledger 中记录。

87 项在该 ledger 中无精确来源关联。逐行补充当前已声明的 licence/attribution locator、实际法律文件名及具体作者/上游/改编证据缺口；5 个既有用户 ZIP 的 filename/SHA locator 从先前 index-only 回执复用，没有重读压缩包或源教程。

注册 SOURCE_INDEX/KNOWLEDGE_INDEX 全量名称关联只有 1 个 keyword hit。该 hit 只是索引词匹配，不是本地 Skill 来源或许可证明；没有读取知识/SOURCE 正文。

新增官方核查：既有完整官方固定树仅发现 1 个本次新目标 excel-author。冻结后执行 1 个官方公开名称查询及 2 个固定 raw blob 获取；当前及历史公开文件 SHA 均不匹配本地原始 SHA。官方文件声明 Anthropic 作者、Nous Research 改编及 Apache-2.0；完整固定 LICENSE/NOTICE 核查复用原证据。此许可声明仍不能证明本地摘要的改编链。

新 rights candidate 0；SourceReview 保持 206/65/67 及原 SHA。没有 Source、Live、Current、Queue、Memory、Root/UI/hook、Provider 写入；没有新 source test/current build 或子 Agent。

剩余资源缺口已形成精确集合：56 项需原始产权/完整许可回执，51 项需实际变更映射，87 项需首次安装/原作者回执；每项都带当前路径与 SHA。当前既有官方固定树内没有未核验的新精确名称候选。获得新材料后按该集合推进，不重复名称相似或无来源头扫描。

本批不授予整包或任一实际本地 Skill 公共分发许可。
