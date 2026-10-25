# 健康行业报告 13 ID：一方来源审计集成验收

- 验收日：2026-09-26（Asia/Shanghai）；知识库唯一负责人：PAISHU；本批为治理证据，`mutation_authority=false`。
- 精确范围：`health-industry-reports-2026` 资产中此前未单项审过的 13 个 `review/internal` 当前 ID，仅核代表主张、来源身份、版次、权利与时效边界；**不宣称 13 篇全文已核或已激活**。
- 基线：[r08 全库处置台账](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json)实算 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。本批所有正式知识、已登记 SOURCE、索引和活动向量保持原状态。

## 一、三个互斥分组与交付指纹

| 分组 | 精确知识 ID 尾码 | 有界报告及实际 SHA-256 | 主责验收 |
| --- | --- | --- | --- |
| A · 5 | `27904A908579`、`2CE502F4D326`、`2E7E5093BCCA`、`33EDA56CA7CA`、`40B00331FE07` | [A 组](HEALTH_13_A_FIRST_PARTY_AUDIT__20260926.md) · `9744118f37145291a0f598d461027e377516e0b5511943c166b4ce40e9e74c75` | 5/5 当前 MD、5/5 已登记 SOURCE 转写真 SHA 与 r08/索引吻合；同题星图两 ID 不合并。 |
| B · 4 | `146A899D6EF0`、`3C2A588834BC`、`387F064CE5DE`、`4798E4272FF3` | [B 组](HEALTH_13_B_FIRST_PARTY_AUDIT__20260926.md) · `842a7fdb4830f520d0a5b09dbebf19514fa43d5cd7e0c2be73f854acc6947c46` | 4/4 当前 MD、5/5 已登记 SOURCE 真 SHA吻合；太保有旧转写与后增官方 PDF 两源，均单独核验。 |
| C · 4 | `0655A5F3A8D3`、`2E253149BB78`、`476E33C299B4`、`509338DCC9C3` | [C 组](HEALTH_13_C_FIRST_PARTY_AUDIT__20260926.md) · `8c553bd68c7335754796fae14ec07ca932ba925113b4d87d9860931a2ce7a7f0` | 4/4 当前 MD、4/4 已登记 SOURCE 转写真 SHA吻合；把统计历史事实、券商推测与政策现行效力分开。 |

主责另从磁盘重算并对照了 **13/13 当前正式 MD 与 r08**、**14/14 登记 SOURCE 与本地 SOURCE_INDEX**，并复核 14/14 本地/全局 SOURCE_INDEX 的资产路径和 SHA 一致：均为 `PASS`，13/13 状态/访问级别仍是 `review/internal`。三组输出的 13 个 ID 两两不重叠，且并集正好等于上述冻结范围。登记 SOURCE 多数是旧 PDF/JPG 的派生 Markdown 转写；太保另有一份已登记的官方 PDF。旧原件缺失、新一方版本可取得以及内容权利不明，是不同的判断维度。

## 二、最影响后续使用的证据变化

1. **中国太保同 URL 字节漂移**：已登记 `SRC-20260922-005/jmylghh.pdf` 本地文件实算 SHA `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331`，75 页、9,832,942 字节；2026-09-26 从[中国太保发布页所链官方 PDF](https://www.cpic.com.cn/c/2021-10-28/1628746.shtml)完整 HTTP 200 GET 的现时字节也为 75 页、9,832,942 字节，但实算 SHA 为 `c59b4b0ee06b57ba67e033ebc8c5a82b593d63f98b0827be9310a80c312ca129`。字节不等；同页数、大小、元数据和 URL 均不能证明同版。差异原因与逐页语义差异尚未裁定，已登记文件不覆盖。
2. **同题/相邻年份不能自动替代**：两份星图数据 2022 功能饮料材料各有独立历史 PDF 声明 SHA，转写页数 35/36，其中一份有第三方推广插页，不能按标题合并。魔镜官网 2024 健康蓝海 PDF 实测 34 页、真 SHA `e0da56806905c9911529d6bc3c0df73287f310ce184a3154468c0b5ec86df401`，但与旧 PDF 历史 SHA 不同；官网 2023 药食同源 PDF 实测 32 页、真 SHA `a7f29f7e68224a07a27459d0b2bf2cbfcff3d5b6218d8daa6fab01e79a89ea1e`，是不同研究窗口，不是 2022 版的字节恢复。
3. **不可读及归因问题**：`146A899D6EF0` 的旧单页 JPG 缺失，现存 OCR 近乎不可读；维达与 AgeClub 的共同发布记录只能证明 2021 报告家族的发布身份，不能补全该 JPG。`3C2A588834BC` 不应仅因文件名前缀“京东”而把维达、京东相关单位、AgeClub 联合发布误写成京东唯一作者。美世 2022 旧版与 2023、2024–2025 新样本分开；旧 2022 原 PDF 页数未重测。
4. **事实、观点和时效分层**：海通两份 2021 康养报告所引七普 65 岁及以上人口占比 `13.50%`，可由[国家统计局七普公报](https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1901085.html)窄证为 2020 年历史数据，不能替其 2060 床位缺口或商业养老保险预测背书。国信 2024“以新补旧”是券商对房屋养老金试点的推演，不是住建部已颁规则。平安 2022 周报所述房贷及个人养老金措施有阶段/区域边界，不能当 2026 年现行普遍规则；[证监会后续公告](https://www.csrc.gov.cn/csrc/c100028/c7524088/content.shtml)载个人养老金制度 2024-12-15 推广全国。

## 三、验收结论与仍待处理的门

- **已完成**：13 个唯一 ID 的代表性证据审阅；13 份正式 MD 与 14 个已登记来源对象的现存字节/索引对账；三份治理报告的 ID、边界及真 SHA 复核。现存证据可用于带机构、年份、样本/平台范围归因的历史线索，不能自动成为 2026 年市场、医疗、保险、政策事实。
- **未完成**：13 篇全文逐页/逐句核验、缺失的历史 PDF/JPG 恢复、旧新版本逐页语义比对、外部复制/商用/Provider 外送许可、PAISHU 对来源及当前适用性的正式复核。上述缺口不由格式校验或外部同题网页自动消除；权利未明的完整第三方报告保持 `hold`。
- **下一安全动作**：若后续选择正式版本或状态处置，先对具体 ID 给出逐条修订文本、来源登记与权利范围，冻结当时 MD/SOURCE/四索引/根标记前态，独立验证备份及权限门；太保现时 PDF 须先核差异并作为新的候选来源而非覆盖旧登记件。未获上述门前，13 项继续 `review/pending_review/internal`，`last_verified_at=null`，不进入活动 internal 向量。
- **本批写入范围**：仅三份 A/B/C 治理证据报告和本集成验收；没有修改正式 KB、SOURCE、四索引、r08、根标记、数据库、向量、集合、Provider、Portable、Live 或 Current。
- **写后机器验收**：`validate_markdown_first_knowledge_assets.py` 为 80 资产、853 SOURCE、782 正式 MD、320 索引、`0 error`；在线只读 G10 为 `0 Finding`、`0 mutation`、活动发布清单 80/80 对账，`changed_documents=missing_documents=enabled_extras=0`。r08 JSON、根 marker、本地 KNOWLEDGE_INDEX 与 SOURCE_INDEX 的写后 SHA 仍分别为 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`、`fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413`、`d7ce5eabe656b839052173288faad0ffda6ba67056a7ed281fd071df391e3b3d`、`bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052`，与审计前一致。格式与投影对账不证明第三方报告的再用权利或全文现时适用性。

<!-- PAISHU_META created_at=2026-09-26T10:25:42+08:00 updated_at=2026-09-26T10:25:42+08:00 last_verified_at=2026-09-26T10:25:42+08:00 authority_scope=project-governance-evidence source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
