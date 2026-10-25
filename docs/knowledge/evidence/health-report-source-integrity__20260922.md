# 健康行业报告原件完整性核验（2026-09-22）

## 结论

- 核验对象：`health-industry-reports-2026`。
- 核验开始时，`00_知识源文件_SOURCE/` 内没有 PDF、DOCX、XLSX 或 PPTX 原件；既有 561 份 Markdown 主要是历史抽取文本，不能自动视为原始报告。
- 本轮恢复 5 份已经由官方或出版者页面、PDF 封面/扉页、版权信息与真实字节共同确认的原件。
- 其余报告继续保持 `review / pending_review`；网页线索、同名页面或历史抽取文本不能替代原件，也不能据此自动激活。

## 已恢复原件

| 字段 | 值 |
| --- | --- |
| source_id | `SRC-20260922-002` |
| knowledge_id | `KB-71-HEALTH-REPORT-52E9AECF754E` |
| 原文件名 | `a-i7967e.pdf` |
| 标题 | *Regional Overview of Food Security and Nutrition in Africa 2017* |
| 出版者 | Food and Agriculture Organization of the United Nations (FAO) |
| 出版地/年份 | Accra, 2017 |
| ISBN | `978-92-5-109981-0` |
| 页数 | 108 |
| SHA-256 | `635f779352e2ea31a8e1e4d92feff9c5b22ff4050caf3a992b0752b4a7c0c5bd` |
| source_date | `2017-11-16` |
| 日期依据 | FAO 官方发布活动页 |
| 状态 | 原件已登记；当前适用性待负责人复核 |

## 官方证据

- FAO 报告记录：<https://www.fao.org/family-farming/detail/en/c/1062954/>
- FAO 发布活动页：<https://www.fao.org/africa/events/events-detail/New-Publication-Regional-Overview-of-Food-Security-and-Nutrition-%28Africa-2017%29-/>
- PDF 内部证据：封面显示 FAO 与 2017；版权页列明引用格式、出版地 Accra、ISBN 与 `© FAO, 2017`。

## 第二份已恢复原件

| 字段 | 值 |
| --- | --- |
| source_id | `SRC-20260922-003` |
| knowledge_id | `KB-71-HEALTH-REPORT-DF9B7602C349` |
| 原文件名 | `a-i8194e.pdf` |
| 标题 | *The State of Food Security and Nutrition in Europe and Central Asia 2017* |
| 出版者 | Food and Agriculture Organization of the United Nations (FAO) |
| 出版地/年份 | Budapest, 2017 |
| ISBN | `978-92-5-130046-6` |
| 页数 | 80 |
| SHA-256 | `76a4e51111006de22fc909e141cf156846189bfc45a1bc50f2faaecfb20e9836` |
| source_date | `2017-12-04` |
| 日期依据 | FAO 官方新闻发布日 |
| 状态 | 官方仓储原件已登记；当前适用性待负责人复核 |

官方证据：

- FAO 新闻发布页：<https://www.fao.org/newsroom/detail/New-FAO-report-reveals-food-insecurity-nutrition-problems-in-Europe-and-Central-Asia/>
- FAO Open Knowledge Repository 原件：<https://openknowledge.fao.org/server/api/core/bitstreams/a62a0ff2-1254-4790-b030-3b4453a9b7af/content>
- PDF 内部证据：封面显示 FAO 与 2017；版权页列明 ISBN 与 `© FAO, 2017`；扉页列明 Budapest, 2017。

## 保留边界

- 历史知识文档正文记录的旧原件哈希 `52e9aecf...` 与本轮恢复的官方 PDF 哈希不同，因此新文件作为新增官方来源登记，不覆盖、不冒充旧文件。
- 欧洲及中亚报告的历史本地原件哈希 `df9b7602...` 与当前 FAO 官方仓储版本哈希不同，且历史转写记录为 87 页、官方仓储版本为 80 页；两者保持为不同来源事实，不进行哈希替换或等同声明。
- `last_verified_at` 不更新：负责人尚未完成来源与当前适用性联合复核。
- 本轮不执行向量发布、状态激活、旧来源删除、标题去重或版本替代。

## 出版者原件补充恢复

### WCRF / AICR 癌症报告摘要

| 字段 | 值 |
| --- | --- |
| source_id | `SRC-20260922-004` |
| knowledge_id | `KB-71-HEALTH-REPORT-7CA415CC1CD4` |
| 原文件名 | `Summary-of-Third-Expert-Report-2018.pdf` |
| 出版者 | World Cancer Research Fund International / American Institute for Cancer Research |
| ISBN（PDF） | `978-1-912259-47-2` |
| 页数 | 116 |
| SHA-256 | `7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa` |
| source_date | `2018-05-24` |
| 状态 | 出版者原件已登记；医学适用性待负责人复核 |

出版者证据：<https://www.wcrf.org/research-policy/library/diet-and-cancer-report-2018-summary/>

### 中国太保与中国社科院养老白皮书

| 字段 | 值 |
| --- | --- |
| source_id | `SRC-20260922-005` |
| linked knowledge_ids | `KB-71-HEALTH-REPORT-4798E4272FF3`、`KB-71-HEALTH-REPORT-D2FCDB5630B4`、`KB-71-HEALTH-REPORT-E6FF4F7B77EF` |
| 原文件名 | `jmylghh.pdf` |
| 联合发布者 | 中国太保、中国社科院世界社保研究中心 |
| 页数 | 75 |
| SHA-256 | `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331` |
| source_date | `2021-10-29` |
| 状态 | 出版者原件已登记；三份历史转写的版本关系待负责人复核 |

出版者证据：<https://www.cpic.com.cn/c/2021-10-28/1628746.shtml>

### IBM 医疗保健认知未来报告

| 字段 | 值 |
| --- | --- |
| source_id | `SRC-20260922-006` |
| linked knowledge_ids | `KB-71-HEALTH-REPORT-55300EC7432F`、`KB-71-HEALTH-REPORT-74E0B9706D57` |
| 原文件名 | `ZGRXG9DX.pdf` |
| 出版者 | IBM Institute for Business Value |
| 作者 | Heather Fraser、Sandipan Sarkar、Dave Zaharchuk |
| 页数 | 23 |
| SHA-256 | `6df59d726a2e31320663ce3f778d7d362deff08fc634411845ebf68c097e89a5` |
| 明示出版月份 | `2015-09` |
| source_date | `null`（原件未明示具体日，不编造） |
| 状态 | 出版者原件已登记；两份历史转写的版本关系待负责人复核 |

出版者证据：<https://www.ibm.com/downloads/cas/ZGRXG9DX>

## 本批次差异说明

- 新恢复文件均保留出版者提供的原文件名或下载标识，并计算真实 SHA-256。
- 新恢复文件与历史已删除原件的哈希或页数不完全一致，只作为新增出版者来源，不覆盖历史来源指纹。
- 多份历史转写关联同一出版者原件，不代表它们已被判定为重复版本；正式合并、替代或删除仍须内容级版本关系证据。
