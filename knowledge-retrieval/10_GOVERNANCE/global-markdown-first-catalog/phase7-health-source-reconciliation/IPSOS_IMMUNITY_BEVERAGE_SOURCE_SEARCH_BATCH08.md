# 益普索《免疫力提升功能饮料创新趋势扫描》双版本来源核验（Batch 08）

核查日期：2026-09-25（Asia/Shanghai）。知识库负责人：PAISHU。性质：仅针对两份 `review` 知识的只读来源核验；`mutation_authority=false`。本报告不登记新来源、不改正式知识或索引，也不授权激活或向量发布。

## 判定

**继续待复核，不能以现有无广告文本候选替代含广告版本。** 本次未取得益普索第一方发布的同名 2022 PDF，也未取得两份历史 PDF 的真实字节；因此没有可实算的当前官方 PDF SHA-256、PDF 类型及实际页数，更无法证明与历史指纹相同。公开第三方镜像显示相似题名及“31 页”，只可作为线索，不是原件匹配或发布日期证据。

| 知识 ID | 当前状态 / 来源 ID | 历史 PDF 指纹（仅旧转写声明，非本次实算） | 本地实存证据 / 实算 SHA-256 | 页面与问题 |
|---|---|---|---|---|
| `KB-71-HEALTH-REPORT-D55C5B4163BB` | `review / pending_review / internal`；`SRC-20260917-001-0420` | `sha256:d55c5b4163bb6096fd17390f8ce47372346686495dd5245aaf887929a8c485c5`；旧文件名 `益普索-免疫力提升功能饮料创新趋势扫描-31页(1)(1).pdf` | 登记 SOURCE 为历史转写 `.md`，实算 `sha256:8b27570585c67987df76843979d6fb8d9c698bc5a75f09925cebae80f3375f29` | 转写有第 1–32 页标题；治理门禁标记第 2 页第三方资料社群插页。题名中的“31 页”不等于转写页数，也不能证明原 PDF 页数。 |
| `KB-71-HEALTH-REPORT-DF7E83820EF1` | `review / pending_review / internal`；`SRC-20260917-001-0421` | `sha256:df7e83820ef1229bb3c2f2970a2194b3f3e8e49e42a5daaee42ff894619503b3`；旧文件名 `益普索-免疫力提升功能饮料创新趋势扫描-31页(2).pdf` | 登记 SOURCE 为历史转写 `.md`，实算 `sha256:6aab03ff605f73ec7228b764ba3af294f393208e22e7897d0fe02e45bfab9000` | 转写有第 1–31 页标题；已有规范化文本分析仅将它列为去插页后的“无广告文本候选”。这不是版式、图表或 PDF 字节级校验。 |

两份当前正式 Markdown 的实算 SHA-256 依次为 `14a3696bb586fdc1cad8eb9625588ef6bfbbe6787c99d22a40e3cb09cf34622b` 和 `69ad28f2b606cb0b0765f7909ceaa6308ea7ae42b32f4edb17bfa0bbda8a169a`，与 `INVENTORY_V2.json` 相同。历史转写 frontmatter 的 `source_url: null`；`publication_date: "2022"` 只有年精度，且 `attribution_evidence: source_filename`、`attribution_verification_status: auto_extracted_pending_human_source_page_review`。故不能把第三方上传日或转载日填作原报告出版日。原来指向 `Downloads/行业文件/功能性食品饮料/` 的两份 PDF 当前均不存在。

## 第一方检索与排除

- 在 Ipsos 域名内以报告全称、`免疫力` + `功能饮料`、`创新趋势扫描` 以及 `site:ipsos.com/sites/default/files` 搜索；本次检索未返回同名第一方发布页或 PDF。**未找到不等于证明 Ipsos 从未发布。**
- 已直接读到 Ipsos 的 [2024 年《益普索 x 小红书 | 食品饮料行业洞察报告》](https://www.ipsos.com/zh-cn/yipusuo-x-xiaohongshu-shipinyinliaoxingyedongchabaogao)和 [2020 年《以人为本，乳品功能趋势洞察报告》](https://www.ipsos.com/zh-cn/yirenweibenrupingongnengqushidongchabaogao)。二者出版时间、研究对象和题名都不同，不能当作本案 2022 报告的第一方来源或新版同版替换。
- 搜到的 [三个皮匠报告页面](https://www.sgpjbg.com/baogao/75987.html)把类似题名列为“31 页”、显示第三方上传日期；[原创力文档页面](https://max.book118.com/html/2022/0621/8053004003004112.shtm)还显示资料社群免责插页。二者均非 Ipsos 第一方，不用于确定原 PDF 字节、出版日期、权利或页码对应。

## 缺口与下一安全动作

1. 由 PAISHU 提供保留的两份历史 PDF，或取得 Ipsos 可核实的原始发布链接/官方提供文件；先在临时区验证 HTTPS、PDF 类型、真实页数与 SHA-256，逐一比对上述两个旧指纹。任何同题但不同哈希的 PDF 都是**新来源候选**，不可冒充旧来源。
2. 对第 2 页插页、封面、全部图表及页码偏移做页面级对照；独立确认 2022 年的实际资料日期、使用权及当前适用性。无广告规范化文本相同只支持后续核查优先级，不支持自动合并或激活。
3. 在缺口关闭前保留两份 `review / pending_review`、`last_verified_at=null`；不改 SOURCE、正式 KB、四索引、目录、访问级别及向量投影。

核查基线：`phase7-health-source-reconciliation/INVENTORY_V2.json`、`THIRD_PARTY_INSERT_GATE.md`，该资产 `SOURCE_INDEX.md` / `KNOWLEDGE_INDEX.md` / 两份正式知识及两份登记 SOURCE 转写。以上网页为 2026-09-25 当次可访问证据，不代表未来可访问性。

## 只读验收

- `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：退出码 0，`ok=true`，来源 853、正式知识 Markdown 767、索引 320，`errors=[]`；74 个待复核第三方插页命中和 1 个来源访问级别冲突仍被如实保留。
- `env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required`：退出码 0，`finding_count=0`，`mutations=0`；正式发布清单 80 份，线上对账 `missing_documents=0`、`enabled_extras=0`、`unknown_extras=0`，另有 1323 条停用历史记录。该验收仅证明治理结构与当前向量投影对账，不证明本案内容已核实。

<!-- PAISHU_META created_at=2026-09-25T12:38:16+08:00 updated_at=2026-09-25T12:38:16+08:00 last_verified_at=2026-09-25T12:38:16+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
