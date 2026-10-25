# 剩余任务来源补证、许可基线修复与内部 Current 验收

验收时间：2026-10-06T00:47:39.186829+08:00。本批限定范围完成；全局状态仍为 PARTIAL。

## 已完成的实际处理

1. Addy 三项来源逐段核对并添加三份完整 MIT 及三份归属说明。
   已知上游版权保留为 Addy Osmani；新说明属于 PAISHU 的整理记录。
   54 段按适配、结构表达、参考与新增治理分别核对，不能据此断言独立历史作者身份。
2. Motion 11.11.17 的 185 个模块来源与官方包对应。
   两份上游许可证与模块映射补齐，原 vendor JavaScript 保持原字节。
   此结论限于对应模块；整个 bundle 的 header、glue、其他依赖仍需单独来源证据。
3. Anthropic 当前内容关系完成限定审查。
   官方历史版本候选已识别，缺少本地原始导入版本证据，历史改编关系保持待核。
4. 两份来源清单只更新 Addy 三项的三个许可字段。
   其余 335 项不被借此重新归属。当前技术分类为 203 项 manual、
   68 项记录许可但分享前复核、67 项已核对许可归属；这些分类不等于整包公开分发权。
5. Canonical Source9、Snapshot1 和 Live10 的真实应用已独立接受。
   本次 Source3 修复与新 P 流程未重复应用上述资产。

## 真实缺陷与修复

原 O 流程的发布检查确实失败，错误为
`rights_ownership_baseline_records_drift`。
其原因是新增许可元数据与被冻结的历史所有权记录摘要发生了合法变化，
旧校验器没有可验证的许可后继通道。

修复涉及三件真实源码：

- `scripts/skill_ownership_declarations.py`
- `00_RUNTIME_GOVERNANCE/manifests/skill-ownership-declarations.json`
- `tests/test_skill_ownership_declarations.py`

v2 后继只接受固定 Addy 三项的 `license`、`license_evidence`、
`redistribution_status` 变化，并核对完整 MIT 字节及原审查授权摘要。
逆投影在内存中验证原 338 项历史摘要；原 227 项声明、历史基线
64f6b9…/d68b51…及原声明字节均保留。v1 仍严格拒绝漂移。
没有新增整包许可、独立历史作者证明或第三方权利转换。

候选及应用后实际 43 项专项测试通过；原 29 项测试保留，新增 14 项
覆盖许可后继、无关记录漂移、第三方混入及许可证损坏等情况。
新 P 的 Source 验证真实通过 953 项单元检查、35 项执行评估和 8 项治理评估。
这些检查属于源码与有界本地行为，不能替代后台签名或全部 Agent 生产验收。

## 新内部 Current 的独立验收

- ZIP SHA-256：`84214f897a87c23b99994977e3889bb651c36edb5c5139ee5cd6b3252cc2f4b2`。
- 实际大小：482106119 字节；成员数：12132。
- 永久 Current 表面只保留六件最新产物；三组校验和侧车匹配。
- Root 对新 ZIP 完成一次实际 CRC，没有重跑旧包 CRC。
- 294 项实际投影通过，包含新增许可、来源清单、快照、治理清单和包内修复代码/数据。
- 227 份归属声明核对通过。
- 32 份既有 LICENSE 的 Source 全部不变，包内 32 项符合原投影契约：
  31 项字节一致，prototype-distiller 一项按既有退休品牌转换规则投影。
- 五份新增上游 LICENSE 均在包中保持完整原字节。
- Source 专项测试保留在源码树，根 `tests/` 本就不属于包的 INCLUDED_PATHS。
- 新 registered CTO 实际执行包内 v2 接口两例：正常返回全部 227 项原字段；
  临时 fixture 的一份 Addy LICENSE 被破坏后正确拒绝。
  同次临时目录已实际清除；没有复制完整 ZIP 或读取受保护 Memory/runtime 正文。
- 原生七门均真实 SUCCEEDED，均 attempt1：构建、运行时一致性、
  有界 Registry、恢复、新鲜度、校验和、发布检查。

新 P 终态：revision200 / PARTIAL / CLOSEOUT，57 成功、39 人工核验、
6 跳过；其他状态为零，无活动租约或待审批执行。
旧 O187 的 Release FAILED/attempt1 与完整历史保留；新成功不回填旧失败。
本轮原生收尾只读查询及元数据，没有新增 SDK record。

## 全局仍缺的证据或能力

| 项目 | 当前已证实 | 仍缺条件 |
|---|---|---|
| 完整分发权 | PAISHU 用户声明范围及新增限定上游许可 | 全部复合资产的来源、贡献和授权范围；Anthropic 原始导入版本及未覆盖的 bundle 依赖证据 |
| Host Memory | 新 P 前后清单一致；实际原始差异 231、raw parity=false | 支持的 Host 管理精确对账通道及最终原始字节验收 |
| Agent/账号/隐私 | 新 Eyes 实际读取 36 份 TOML，18 对 Source/Live 配置一致；真实有界 Agent 调用 | 全18生产流程、后台身份签名、OAuth/资源权限及全局隐私对应证据；SG 精确任务契约 |
| 外部临时产物 | 六件旧外部产物登记保持；本次自己创建的 fixture 已处置 | 六件旧产物的受支持处置入口与精确目标执行证据 |

已知第三方版权与许可证继续保留。用户提供且没有来源的材料按 PAISHU
声明范围处理；该默认规则不覆盖已知上游，不把资料整理记录变成全树许可。
没有直接覆盖、合并或重置 Host Memory，也没有改写审计结果来隐藏差异。
70% 是既有全局估算，不能视作当前精确完成率；本批完成与全局验收分开记录。

## 主要验收证据

- `00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/ROOT-LINEAGE-P200-TERMINAL-SCOPED-INDEPENDENT-ACCEPTANCE.json`，SHA-256 `e9b8791230f10d37b53a0562e7f143167384316625f9cc955fa47f6f4dc5f666`。
- `root-observations/ROOT-LINEAGE-P-REQUIRED7-SCOPED-INDEPENDENT-ACCEPTANCE.json`。
- `root-observations/ROOT-LINEAGE-P-CURRENT6-PHYSICAL-CRC-PROJECTION-ACCEPTANCE.json`。
- `root-observations/ROOT-LINEAGE-P-PACKAGED-V2-PHYSICAL-INDEPENDENT-ACCEPTANCE.json`。
- `root-observations/ROOT-LINEAGE-RELEASE-BASELINE-SOURCE3-PHYSICAL-INDEPENDENT-ACCEPTANCE.json`。

## 项目交付收尾

项目 hook 实际执行一次，exit0。产生一份 0600、mutation_authority=false
的项目交付提案；没有写入或晋级 Canonical/Live/global Memory。
只读残留报告列出 50 项候选，删除为零。
312 件本范围资产的前后哈希保持一致，包括 Source、Live、Current 和原生 Queue。

- 项目提案：`memory_staging/post-delivery/20261006-004816-926093-PAISHU来源补证与许可基线修复验收.md`。
- 实际收尾回执：`root-observations/ROOT-LINEAGE-PROJECT-CLOSEOUT-ACTUAL-RECEIPT.json`，SHA-256 `36f8667682ce80a0e83297fad6c8f28e02dbf2fd59229474cba3bcdc38e9f93e`。

<!-- PAISHU_META updated_at=2026-10-06T00:48:17.496178+08:00 last_verified_at=2026-10-06T00:48:17.496178+08:00 authority_scope=project-audit source_hash=sha256:e9b8791230f10d37b53a0562e7f143167384316625f9cc955fa47f6f4dc5f666 freshness_status=current supersedes=previous-active-delivery-index superseded_by=none -->
