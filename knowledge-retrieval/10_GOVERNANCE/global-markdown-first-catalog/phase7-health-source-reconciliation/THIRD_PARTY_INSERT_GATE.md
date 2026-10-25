# 第三方资料社群插页：全资产待复核门禁

核查日期：2026-09-24（Asia/Shanghai）。负责人：PAISHU。基线绑定 `INVENTORY_V2.json` 摘要 `e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57`。性质：正式知识当前版本的只读内容质量核查及激活前验证门禁；不是对历史原件或知识正文的自动清理。

2026-09-25 更正：原候选分流把 `BE1DA37DCB0D`、`DAD86059790A`、`E84FF33F9F80` 误列为有无广告同文候选，并把不存在于正式索引的 `3C2A588E88A8` 写作无广告知识 ID。已按现存正式索引与 `NORMALIZED_TEXT_CANDIDATES.json` 改为 **15／7／50** 分流；74 份插页命中总数不变。证据见 `AGECLUB_SOURCE_SEARCH_AND_CANDIDATE_CORRECTION_BATCH07.md`。下述 2026-09-24 运行态对账段落仍是当时快照，不因本次分类纠错刷新为现时服务证据。

## 可复核状态

| 项目 | 数量与判断 |
|---|---|
| 健康报告正式知识当前版本中命中已知第三方资料社群标记 | 74 个唯一 `knowledge_id`；全部为 `review / internal`。匹配仅代表需要逐份复核插页，不能断定整份报告均不可信。 |
| 与正式向量发布审计清单交集 | 0；本轮未检查数据库 enabled 实况。 |
| 本轮修改正式知识、SOURCE、索引、向量、数据库 | 0。 |
| 已做页面级实证示例 | `KB-71-HEALTH-REPORT-FBD789507EB0` 和 `KB-71-HEALTH-REPORT-F815B8208B0D` 的第 2 页为第三方广告；两份正式 KB Markdown 也保留了该页。详见 `PUBLISHER_REPORT_FAMILY_BATCH04.md`。 |

## 2026-09-25 独立下载站水印安全门（A1）

[Batch 14](MOJING_2024_PAGE_RECONCILIATION_BATCH14.md) 与 [Batch 15](THIRD_PARTY_MIRROR_WATERMARK_BATCH15.md) 的只读证据发现另一类风险：当前正式 KB 的报告页内含 `sgpjbg.com` 与 `userid`、`docid`、日期/下载信息共同组成的第三方下载站水印。它**不是**上文四个资料社群促销 marker；水印不自动证明存在独立广告插页或整份报告失效。已登记 SOURCE 转写保持原字节，后续须与第一方 PDF 核版本、页码、图表和权利。

本次只扩展 Markdown-first 校验器的**独立门**：在当前正式知识的 `## 第 N 页` 正文范围内，只有同一行同时包含该域名、用户编号、文档编号及日期/下载信息才命中；普通引用 `sgpjbg.com` URL 不命中。`review` 只计入新字段 `review_third_party_mirror_watermarks`，`active` 报独立错误 `active_third_party_mirror_watermark`；原四 marker、`active_third_party_insert` 和 `review_third_party_inserts` 完全保留。该检测是已知文本形态的安全下限，换行、纯图片水印或其他站点水印仍需人工复核。

| 当前正式知识交叉集合 | 数量 | 范围 |
|---|---:|---|
| 四 marker 既有资料社群命中 | 74 | 原计数不变 |
| 新下载站水印命中 | 8 | 均为 `review`，未激活 |
| 同时命中两门 | 1 | `KB-71-HEALTH-REPORT-8CB313BB9B63` |
| 仅新水印、不在既有 74 中 | 7 | Batch 13 哈药、Batch 14 魔镜及 Batch 15 五份；不能把 74 与 8 直接相加为独立知识数 |

交叉集合从**全部当前** `KNOWLEDGE_INDEX` 所指正式 KB 逐 ID 只读复算，不把非当前版本或治理证据文件算入。安全门只阻止将未复核水印文本静默激活；本次没有清除任何正文、修改访问级别或授予外部处理权。focused validator 测试从 11 项增至 16 项，覆盖 review、active、普通 URL 阴性、非报告页阴性和两门交集；16/16 通过。全库 Markdown-first 验证器退出码 0、`errors=[]`，新旧计数为 `74 / 8`，交集另算为 1。

现有 Markdown-first 校验器现会分别执行两道门：当前知识 frontmatter 的 `status`、`freshness_status` 必须与本地 `KNOWLEDGE_INDEX` 相同；当前知识如标 `active` 且包含已知资料社群标记，报 `active_third_party_insert` 并拒绝通过。仍为 `review` 的命中数以 `review_third_party_inserts` 输出，不删除、不降级、也不误报为全库格式错误。激活脚本和全局目录构建脚本均调用该 `validate_asset` 函数，因此未来同一路径的批量激活不会静默跳过此门。

同一校验器还读取登记的 Markdown 来源中**明示**的 `access_tier`，与当前正式知识对照；如果来源未声明则不推断。全库当前检出 `review_source_access_mismatches=1`，对应 `ACCESS_TIER_MISMATCH_PLAN.md` 的签到材料。该条目继续保留 `review` 并等待精确权限纠偏；若在冲突未解决时被标为 `active`，校验器报 `active_source_access_mismatch`。本安全门没有改动任何来源、正式知识或索引的访问级别。

## 72 份缺失 PDF 的去插页文本候选分流

74 份命中中，72 份属于“历史 PDF 缺失、仅有 SOURCE Markdown 转写”；另 2 份（`4798E4272FF3`、`D2FCDB5630B4`）属于“现存 PDF 与历史版本指纹不符”。对 533 份 PDF 转写逐页解析后，每一份命中的 72 份都恰有 1 个已知广告标记页，均为第 2 页。仅在计算候选指纹时跳过该页，按页优先原生文本、无原生文本时取 OCR，做 NFKC、只保留字母数字并转小写，再对拼接文本计算 SHA-256；**未写回任何来源或知识**。

| 候选类别 | 文档数 | 含义 |
|---|---:|---|
| 去插页后有一份无广告转写的规范化文本完全相同 | 15 | 优先做来源版本、图表、权利和页码关系复核；只是文本候选，不能自动合并。 |
| 去插页后与另一有广告转写同文，但没有无广告转写 | 7 | 包含三份 AgeClub／维达／京东报告转写；仍须寻找原报告或发布方版本。 |
| 去插页后无同文候选 | 50 | 需逐份找回上游或明确保留边界，不能只靠去广告生成已核验知识。 |

15 个“广告转写 → 无广告文本候选”的 ID 末段映射如下。两端均须保留各自来源编号与历史指纹。候选文本完全相同不证明 PDF 字节、封面、图表、水印、授权或当前适用性相同。

| 广告转写 ID 末段 | 无广告候选 ID 末段 |
|---|---|
| `7470BA41A302` | `02B5484048DA` |
| `C9B2498AFB14` | `047A28960710` |
| `DE81DA0D036A` | `073BC7E2B200` |
| `559B88C99767` | `08BDA99F78EA` |
| `A109028A4D1A` | `20D23AE90249` |
| `2E7E5093BCCA` | `2CE502F4D326` |
| `37571EE95355` | `CF9B615D41A4` |
| `3F8462331A06` | `38D92E371CE2` |
| `507C57A57C8D`、`E2BDA68C79B2` | `6B95D90ACDB7` |
| `520A68BD3E94` | `A65F0618404B` |
| `FBD789507EB0` | `B463CA4875A9` |
| `CB6F45307E9B` | `C0D68CC0F70E` |
| `D55C5B4163BB` | `DF7E83820EF1` |
| `F815B8208B0D` | `E8D7355F4C50` |

另有 `BE1DA37DCB0D`、`DAD86059790A`、`E84FF33F9F80` 三份**仅广告转写之间**同文；未找到其无广告当前知识 ID，不能把 `3C2A588E88A8` 当作知识身份。这三份计入上表第二类的 7 份，不计入 15 份无广告候选。

## 复核与修订原则

1. 74 是已知标记的**检出下限**，不是第三方插页的全量真实数。扫描词是具体的资料社群促销短句；合法引用、其他广告形式、纯图片广告或 OCR 错字仍需人工或视觉核验。
2. 按报告家族及来源指纹聚类，再逐份定位插页与正文页的关系。旧 SOURCE 转写作为历史证据保持原样；不能在原文件上删页、改名、覆盖指纹或把官网同题 PDF 冒充历史原件。
3. 若要整理新知识，应生成新的正式 Markdown 版本，保留稳定 `knowledge_id`、访问级别和可追溯的 source ID，明确排除非报告广告，更新本地四索引与全局目录并重新验证。不能只从当前正式知识中原地删几个关键词，以免页码、版本关系和来源证据错位。
4. 修订内容仍保持 `review`，直到负责人核对来源、权利和当前适用性。历史金融、医疗及投资观点不得因广告移除就自动成为现时建议；`last_verified_at` 不因排版或去广告刷新。

复现命令：`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`。2026-09-24 验收输出 `review_third_party_inserts=74`、`review_source_access_mismatches=1`、`errors=[]`；验证器单元测试 11/11 通过，离线 G10 0 Finding。以上通过状态不包括数据库向量实况，也不构成内容语义验收。

## 本地向量运行态只读复验

首次直接运行 `paishu-kb health` 返回 HTTP 502；只读诊断证明 `127.0.0.1:8765/health` 实际为 200，PostgreSQL `127.0.0.1:5432` 接受连接，故 502 来自当前终端的 HTTP 代理未绕过 localhost。仅对单次命令使用 `env -u HTTP_PROXY -u HTTPS_PROXY` 后，`paishu-kb health` 返回 `status=ok`、唯一活动集合 `paishu-global-v4-siliconflow-qwen3-text06b`、enabled 文档 80、disabled 历史文档 1323。没有修改系统代理、服务配置、Provider、模型、数据库或集合。

同样仅在单次只读命令中取消代理变量后运行 `audit_knowledge_governance.py --service-mode required`：80 份来源发布清单与数据库逐项对账，`missing_documents=0`、`enabled_extras=0`、`unknown_extras=0`、Finding 0；1323 份 disabled 历史记录不计为 enabled 污染。此结果确认**当前向量投影**未纳入 74 份待复核广告命中或那份访问级别冲突知识，但不证明这 75 份来源内容已可激活。

<!-- PAISHU_META updated_at=2026-09-25T14:56:36+08:00 last_verified_at=2026-09-25T14:56:36+08:00 authority_scope=project source_hash=sha256:e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57 freshness_status=current supersedes=none superseded_by=none -->
