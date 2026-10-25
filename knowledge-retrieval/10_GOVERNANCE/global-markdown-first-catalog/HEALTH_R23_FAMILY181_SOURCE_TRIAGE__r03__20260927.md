# 健康 559 r23 家族181：115项来源身份分流派生台账 r03

- 生成业务日：2026-09-27（Asia/Shanghai）；唯一知识库负责人 PAISHU；`mutation_authority=false`。
- 机器台账：`HEALTH_R23_FAMILY181_SOURCE_TRIAGE__r03__20260927.json`，创建后真 SHA-256 `dc12c735c4946b13c3bd97b51d0d8f31500da06283235cc4de056fe678a7458f`。输入家族181 r02 真 SHA-256 `72d960f11876b91e86be19abf30e8aae328b3fbed06f47fb5c1a1e6806bfe640`；冻结选择真 SHA-256 `788111b2834c191dc6998622656b18208494213a980e8787d81e88c547a00168`；集成说明 `HEALTH_R23_REMAINING115_INTEGRATED__20260927.md` 的现时指纹由 JSON `header.input_reports.integrated` 绑定。
- 逐 ID 的完整正式 MD 路径、登记 SOURCE ID/路径与实算指纹继承旧 record；本轮只对选择中的 115 个完整 ID 新增 `source_triage`。其余 66 个 record 与 r02 深度相等；181 份 MD、186 条 SOURCE 当前真 SHA 已逐一核对，0 漂移；全部输入报告路径/真 SHA 与 JSON 绑定一致。

## 处置

| 初筛状态 | 数量 | 证据含义 |
| --- | ---: | --- |
| 首屏发行候选 `publisher_cover_candidate` | 38 | 仅书目定点搜索线索，不是第一方同版或适用性审核。 |
| 仅元数据 `metadata_only` | 27 | 文件名/YAML/目录不足以认证发行人或日期。 |
| 责任/载体错配 `conflict` | 7 | 需回原载体及发行声明核对。 |
| 必要封面不可辨 `unreadable` | 12 | 不凭近题或同族补齐。 |
| 敏感停读 `sensitive_stop` | 31 | 本批只在本机最小必要处理；不是正式密级变更。 |
| 合计 | 115 | 全部保持正式 `review/internal`，审计结论 `hold`，无 `usable`。 |

高优先级：`BEDEB0CAF4A7` 旧元数据将商务部当发行人，但登记 SOURCE 明示证券公司编写并限制收件人再分发；`9E98947FE6BF`、`30185F13A8C9`、`ADDCD8585EEF` 有保密标记待核。`9BAF3CE7CFCD` 出现社交账号线索，`27DB3D59413F` 只有疑似敏感数字模式、尚未确认个人身份。另 25 项保守停读的自动联系字段或项目/人群线索不被宣称为已证实 PII。上述均未在台账复述敏感原值，也未外送。

`047A28960710` 的冻结自动类型 `unknown` 已在派生字段明确更正为本机现存 PDF 1.5、42 页；该卡既有 AIA2021 专项的一方核验不在本批重计。其他历史 PDF 的缺失与后补/现存 PDF 严格区分。旧报告的券商预测、医学疗效、食品功效、政策适用、样本分母及版权没有获得新的事实审核，不能据此激活知识或发布向量。

**后续最小阻碍**：31 项停读卡先由 PAISHU 确定本机权限/敏感边界；7 项责任冲突需原件/发行页；38 项首屏候选仅可用非敏感书目信息找公开一方原版，仍需主张原表、版权和现时适用性核查。没有满足独立来源、合法可读一方正文及权利条件的另冻 ≤18 项事实审计批次，不为凑数生成 `true`。

本派生台账不会自动修改正式 KB、SOURCE、四索引、`last_verified_at`、状态、访问级别、数据库、向量、Provider、Portable、Live 或 Current。Markdown-first、知识 Skill 与在线只读 G10 的实跑结果作为本次对话与总控验收证据另报，不能凭本 Markdown 自称通过。

<!-- PAISHU_META created_at=2026-09-27T04:17:12+0800 updated_at=2026-09-27T04:17:12+0800 last_verified_at=null authority_scope=project source_hash=sha256:72d960f11876b91e86be19abf30e8aae328b3fbed06f47fb5c1a1e6806bfe640 freshness_status=blocked-review supersedes=none superseded_by=none -->
