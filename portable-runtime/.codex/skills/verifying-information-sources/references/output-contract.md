# 输出契约

## 人类可读报告

```text
核验对象：
事实截止时点：
实际核验日期：
范围、模式及工具限制：

结论：
C1｜规范化主张｜判定｜置信度｜证据 E1、E2｜理由｜使用限制

证据：
E1 → S1｜原文位置｜实际读取的证据摘要｜能证明什么｜不能证明什么
S1｜标题｜作者／机构｜网址或文件定位｜发布／更新／数据时期｜读取状态

冲突与缺口：
未核查内容：
可安全使用的改写：
下一项最关键补证：
```

单一、低风险主张可缩短为结论、依据、范围与缺口。不要为了填模板生成不存在的来源或无关调查。

## JSON 契约

使用 `assets/report.schema.json`；`assets/example-report.json` 为合成示例，不是现实核验报告。所有未能取得的日期可为 `null`；未知事实不能用空字符串冒充已知。机器输出只返回 JSON，不加入 Markdown 围栏。

| 字段 | 含义 |
|---|---|
| `schema_version` | 本接口版本，当前为 `1.0.0`。 |
| `is_synthetic` | 是否纯示例／测试；真实任务必须为 `false`。 |
| `checked_at` / `as_of` | 实际核验日期／命题事实截止日期，保留实际已知精度。 |
| `scope` / `mode` / `risk` | 适用边界、执行模式、使用风险。 |
| `limitations` | 工具、访问、来源范围、时间或授权限制。 |
| `claims` | 已作判定的主张 C，包含原文、规范化命题、判定、证据引用和使用策略。 |
| `sources` | 来源 S，记录身份、实际位置、读取状态、日期和上游线索。 |
| `evidence` | 证据 E，将某个来源中的具体内容映射到某个主张。 |
| `search_log` | 实际执行的检索；没有检索就为空数组，不编造记录。 |
| `unreviewed_claims` | 尚未作判定的主张及未核原因，与已核但缺证区分。 |
| `safe_wording` | 不越过已验证边界的最终改写或限定表述。 |

`claims[].confidence` 不是概率；不与来源打分相乘。`claims[].subclaim_ids` 用于解释复合主张的子项；每个 ID 必须对应本报告内的实际主张，不能构成循环。证据 E 只归属于一个 C；同一段来源用于两个不同主张时分别记录证据关系。

`evidence[].dependency_group` 只在已识别共同原始依据时赋值；未知为 `null`。`dependence_note` 解释共同新闻稿、访谈、实验或数据集关系。独立性不能仅按域名确定。

`evidence[].source_role` 是针对该命题的角色：`primary`、`secondary`、`synthesis`、`lead`。相同来源对不同命题可以有不同角色。`entailment` 是 `direct`、`indirect` 或 `none`，用于揭示“有引用但不支持”。

`source.content_status`：
- `full_read`：实际读取全文或完整目标材料。
- `excerpt_read`：只读取明确的局部、摘要或用户片段。
- `snippet_only`：只有搜索结果摘要。
- `unavailable`：未能读取。

`unavailable` 来源不能创建假装取自其正文的 E；可在来源表与局限中保留。`snippet_only` 的内容只能作为线索，不能单独为决定性判定提供正文证据。对不可访问原文的转述，只能定位到确实读取的转述来源。

## 判定与下游策略的合法组合

| 判定 | 置信度 | `use_policy` |
|---|---|---|
| `supported` | `high` / `medium` / `low` | `usable` / `qualified` / `hold` |
| `refuted` | `high` / `medium` / `low` | `exclude` |
| `partial` | `high` / `medium` / `low` | `qualified` / `hold` |
| `misleading` | `high` / `medium` / `low` | `exclude` |
| `disputed` | `not_assessed` | `hold` |
| `insufficient` | `not_assessed` | `hold` |
| `not_factual` | `not_assessed` | `not_applicable` |

`usable` 仅允许 `supported` 且置信度不为 `low`。高风险任务不允许 `usable`，应保留专业复核条件。`qualified` 不得被下游删除限定后当成无条件事实；`hold` 不得写入“已验证事实”记忆；`exclude` 针对原表述，不等于禁止讨论该主张为何被反驳。

`partial` 必须列至少两个实际子主张；尽量直接输出各原子主张的判定，而不是用混合结论掩盖细节。

## 校验与审计边界

Schema 检查类型、枚举及部分条件组合。它不能自动确认引用地址存在、引文准确、证据支持命题或信息真实。

应用层还必须检查 C／S／E 编号唯一且引用存在、E 的 claim_id 与主张的 evidence_ids 相互一致、子主张无环、来源读取状态与引用不矛盾。再由实际原文核对确定蕴含、独立性及判定是否合理。

不得自动把 `supported` 等同于“可执行任何行动”。采取高影响行动需宿主原有权限、授权和专业复核；Skill 的状态字段不是权限令牌。

## 覆盖率与停止

可报告“已识别 N 项、已判定 K 项、未核查 N−K 项”，并列出关键遗漏。这个数量只描述任务范围，不能称作真实性准确率。已判定项可包含 `insufficient`，不能被计为“已证实”。
