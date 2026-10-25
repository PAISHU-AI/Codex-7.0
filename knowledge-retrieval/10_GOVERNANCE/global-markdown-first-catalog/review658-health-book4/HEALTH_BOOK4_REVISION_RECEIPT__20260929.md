# 四份健康报告历史书目短卡：受控 review 换版收据

- 业务日：2026-09-29（Asia/Shanghai）；唯一知识库负责人：PAISHU。
- 精确前态：r22 JSON 真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 队列真 SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；四目标清单真 SHA-256 `c8a975a8c9cd7a90aba915d56e939e65180233504967a61efd3377236434b79d`。
- 范围：同一健康报告资产内 4 个互斥 `review/internal` 完整 ID；不含已是有限短卡的 DATE_NUMERIC110 六项及 HEALTH166 的两项摘要，也不含任何本地停读／第三方插页项目。

| knowledge_id 后缀 | 窄义当前内容 | 对应登记 SOURCE | 保留边界 |
| --- | --- | --- | --- |
| `141E0EA82D50` | 登记转写的 IBM 同题书目定位 | `SRC-20260917-001-0280:L2` | IBM [同题 PDF](https://www.ibm.com/downloads/cas/KJAWDJDE)今可读 20 物理页；本地旧转写自述 21 页，同版与发布日未证。 |
| `A646552F26C2` | 登记的 2019 年养老产业报告题名 | `SRC-20260917-001-0436:L2` | 艾媒[原发入口](https://report.iimedia.cn/repo155-0/36337.html)仅作前批已审书目证据；全文付费且再用权未明。 |
| `B903DBC8496C` | 登记的富达／蚂蚁财富 2021 年调查题名 | `SRC-20260917-001-0047:L2` | 富达[一方发布页](https://www.fidelity.com.cn/retirement-zone/retirement-survey/2021-ant-fortune-china-retirement-readiness/)明示 2021-10-27 联合发布；旧 PDF 同版未证，页面限制外发／复制。 |
| `F7D1F7D75CAC` | 登记的 2020 年功能营养代餐报告题名 | `SRC-20260917-001-0038:L2` | CBNData [原发入口](https://www.cbndata.com/report/2341/detail)仅作前批已审书目证据；旧 PDF 同版、全文权利与数字未核。 |

以上四个当前 MD 的原始 OCR/SOURCE YAML 前缀已被各自 v1.1 短卡替代为**当前 review 版本**；旧 v1.0 MD 和四份登记 SOURCE 仍在原路径、原字节。原件 PDF 历史缺失与当前官方同题页面可得分别记录，绝不把网页日期当旧 PDF 的 `source_date`。本轮网页工具独立打开 IBM 与富达正文；艾媒和 CBNData 本轮打开返回工具错误，所列入口结论只继承 `HEALTH166_PART1__20260929.md` 已有的受限核验，不宣称本轮重新读到全文。

同一选择门对 OTHER72 既有的 12 条 `qualified` 再做互斥排除：现行 r23／r08／格式 r07 下 **12/12** MD 与登记 SOURCE 真 SHA 一致，但 **12/12** 均为 `not_direct_source_yaml_prefix`（9 个 v1.1、3 个 v1.2），本轮可重复执行的直贴短卡换版数为 **0**。`limited_claim_current_revision=false` 单一字段不能推翻实际版式和旧版本证据；这些 ID 不计入本批四项，也不因此获得整文有效性或版权放行。

四份新卡均保留 `knowledge_id`、`source_ids`、`source_ref`、`review/internal/pending_review`、`last_verified_at=null`、原 `review_due_at` 和访问级别；没有沿用市场数值、医学推断或投资建议，没有申请外发、Provider 或向量。`review_due_at` 已过仅表示待复核，不是失效日期。

## 机器事务和写后对账

- `apply_markdown_review_revision_batch.py` 在绑定 25 个真实前态指纹的清单下 dry-run 与 apply 均 `ok=true`，只切四个版本并更新其局部／全局现行索引和旧版排除清单；`source_changed=false`、`vector_changed=false`。
- 派生全库 [r23 JSON](../FULL_CORPUS_DISPOSITION_LEDGER__r23__20260929.json) 真 SHA-256 `ef647bda7eec561e380064298291053272832899742197c8ac38de465b3249e2`、规范摘要 `sha256:b8a9228f374986ddd9fec20761502d91573e8b101d2aff79fd8f6cfa695cbcb9`；新旧逐 ID 比较仅四个当前 MD 路径／SHA 改变，其余 **759/759** 稳定记录逐字段不变，`--verify-existing` 通过。
- 当前 [review 队列 r08](../REVIEW658_SINGLE_PASS_TASK_QUEUE__r08__20260929.json) 真 SHA-256 `7d29d74020777c8bfe87ac20e4396ef65a805d01c6798e46911770506597d4b8`，658/658 当前路径重新对账；有限历史短卡从 252 到 **256**，不是 256 份整文有效性批准。
- 当前 [格式审计 r07](../REVIEW658_CORE_FORMAT_AUDIT__r07__20260929.json) 真 SHA-256 `a739722a530b32f0ba0803e24cdc0e41061ffb2af9eab44bd514972883630b5a`：直接 SOURCE YAML 前缀 **239→235**，非前缀 **360→364**，59 项已知安全 hold 仍停读；无正式状态变化。
- 四份登记 SOURCE 写后真实 SHA-256 **4/4** 与精确前态一致。Markdown-first：80 资产、853 SOURCE、1152 正式 MD 版本、320 索引、0 error；知识 Skill 闭环 `ok=true`；在线只读 G10 `ok=true`、0 Finding／0 mutation、80 条现行发布记录。批处理／台账／格式焦点单测 **54/54** 通过。

通用全库刷新脚本对带 phase7 历史处置的四项目标拒绝执行，未产生写入；本批另用绑定 r22、清单哈希和四个精确 ID 的 `refresh_full_corpus_health_book4.py` 复用现有严格逐字段 reconcile，不能把任意四项目标偷渡成合法刷新。此收据是可复核的**格式和书目边界改进**，不是四篇报告现时适用、全文再用权、完整隐私或旧 PDF 同版闭环。全库正式状态仍 **93 active / 658 review / 12 deprecated**；internal 活动向量仍 **80**。

<!-- PAISHU_META created_at=2026-09-29T20:50:00+08:00 updated_at=2026-09-29T20:50:00+08:00 last_verified_at=2026-09-29T20:50:00+08:00 authority_scope=project-knowledge-governance source_hash=sha256:ef647bda7eec561e380064298291053272832899742197c8ac38de465b3249e2 freshness_status=current supersedes=none superseded_by=none -->
