# 友邦 2021 蓝皮书知识摘要 v1.1：本地 current 切换回执

- 执行日期：2026-09-25（Asia/Shanghai）；知识库负责人：PAISHU。
- 范围：仅 `KB-71-HEALTH-REPORT-047A28960710` 的受治理知识摘要版本与派生目录；旧 `KB-71-HEALTH-REPORT-C9B2498AFB14` 不变。
- 结果：`source_ready -> current_review_summary`，**不是** `active`、负责人有效性复核或向量发布。当前正式知识为 `10_知识文档_KB/2021大中城市中产人群养老风险蓝皮书-知识摘要__20260925.md`，版本 `1.1`、`review/pending_review`、`last_verified_at=null`。
- 本回执更新先前 `AIA_2021_OFFICIAL_PDF_SOURCE_READINESS__20260925.md` 和 `AIA_2021_42_PAGE_OCR_AUDIT__20260925.md` 的**阶段处置状态**，不推翻其中的原件不等价、OCR 错误与未核图表证据。后一报告判断“不能用未校完全文直接替换”的门禁仍成立；本次改为范围明确、只采可视核对主张的知识摘要。

## 来源、内容与版本链

- 第一方 PDF：`SRC-20260925-001-01`，路径 `00_知识源文件_SOURCE/SRC-20260925-001/bluebook2021.pdf`，真实 SHA-256 `sha256:8e122d7b2fa08736609e6f58f3c4f0c4aa5b35549c7e85272e1e870c94d71b18`。来源登记原名与 42 页字节均未改变；它不冒充两个已缺失的历史 PDF。
- 新摘要将事实限制于 PDF 第 3–4、8、12、32–35 页经放大检查的调查对象、模型情景、健康与规划观察以及作者建议。第 16、24、38 页用于章节/方法结构抽查；第 38 页公式表未转录。新摘要显式呈现第 3 页与第 35 页调查期表述不一致，并排除未核逐城市、逐分组图表值及 2026 年现时推断。
- 旧 `v1.0` 文件 SHA-256 `3752a2aee47055467cea00bbaf707404e290bb2c0f55b7d2939b1c70bb50fa18` 原样保留，VERSION_INDEX 标为非 current 并指向新文件；新 `v1.1` 反向标记 `supersedes`。含广告的 `C9B2498AFB14` 旧知识 SHA-256 `8087cd668d0dce3ca339c1a603d889ec0a17bacaa7003d3f9569eb0887cc3b59` 原样保留 `review`，未合并、删除或投影。

## 精确变更与索引验收

| 目标 | 前置 SHA-256 / 状态 | 当前 SHA-256 / 状态 | 限定变化 |
|---|---|---|---|
| 新 `v1.1` Markdown | 路径不存在 | `444efae4cabf3aa06ee0274f44a7e1bd3239a9dae827f1a58cd991406c294f79` | 同一稳定 knowledge_id 的完整主题摘要，仍待复核。 |
| 资产 `KNOWLEDGE_INDEX.md` | `d6d4569b000a67f22df42afbb8d5fbe2954d1ed4fc40b6a7ed6fa5921ee21e37` | `d7ce5eabe656b839052173288faad0ffda6ba67056a7ed281fd071df391e3b3d` | 仅 `047A` 当前版本、题名、路径和来源。 |
| 资产 `SOURCE_INDEX.md` | `87959d7bd7368fa337dbadb43f0dea581a52f9223ca0034eac773a6795973125` | `fc01d5df37bdb2bac5c4dfc19caad81073902229f383d9fb9f54290e81cb221f` | 新 PDF 来源行链接 `047A`；原有来源行不变。 |
| 资产 `VERSION_INDEX.md` | `ed678232001d731a5ae513d7cf92c3833026bb52d111dbaed4f0d2771eadedc9` | `a952229736ff76c054d2fccc4cbdf409448064b33d048d5c85f17d2a0ef38d2f` | `v1.0` 非 current、新增 `v1.1` current，互指路径。 |
| 资产 `TAG_INDEX.md` | `51c74b619d767f53406ecf8d521ca5c8af84c64ffad244443a1afb2b4e0e213b` | `7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d` | 四个原标签仅将 `047A` 的 current 文件指向新版；标签集合不变。 |
| 根 `.paishu-knowledge-root.json` | `e2045932adcab0184a72a97155059bc7da80bd6d896e4647e6566d05d3612e68` | `7ac02b516796f34fc501ef4595354370deee56b41535b990d8ce2716f8227787` | `exclude_globs` 精确增加该旧 `v1.0` 路径，与既有三条历史版本排除同机制；不扩大 glob，不删除版本。 |

全局目录由本地索引确定性生成，`KNOWLEDGE_INDEX.md`、`SOURCE_INDEX.md`、`VERSION_INDEX.md`、`TAG_INDEX.md` 与 `catalog.json` 是五个变更的派生目标；`README.md`、`ASSET_INDEX.md`、`REVIEW_QUEUE.md` 与预演字节完全一致。新旧全局标签成员集合与数量均一致，四个标签的行顺序因 current 文件路径排序变化而调整。当前全局五目标与同日预演逐字节一致。

## 验证与剩余边界

- 本地链对账：`047A` 恰有一个 current `v1.1`、两个版本互指；来源索引登记新 PDF 真实指纹且链接 `047A`；四个标签都指向新 current、旧 current 不再被标签引用。旧 `C9` 与旧 `v1.0` 原文件指纹不变。
- `validate_markdown_first_knowledge_assets.py`：80 资产、853 来源、767 正式 Markdown 文件、320 索引，0 错误；74 条待复核第三方插页命中与 1 条访问级别不一致仍按原状态隔离。
- 首次在线 G10 在新旧 `047A` 共存时报告 `KG-METADATA-DUPLICATE-ID`；按既有三组历史版本的精确路径排除机制更新根 marker 后复跑，G10 **0 Finding**。`paishu-kb health` 为 `ok`；活动清单 80 与数据库 enabled 80 对账，缺失、额外启用和未知额外均为 0，另有 1323 条 disabled 历史记录。未写数据库或向量。
- 未完成 PAISHU 对来源及当前适用性的正式核对、全部图表/公式逐项审查、两个历史 PDF 的字节恢复、`C9` 重复关系裁定与商业再分发许可核查。因此 `review/pending_review` 和 local-only 检索隔离继续有效，不得宣称全库或本报告已激活。

<!-- PAISHU_META updated_at=2026-09-25T04:47:15+08:00 last_verified_at=2026-09-25T04:47:15+08:00 authority_scope=project source_hash=sha256:8e122d7b2fa08736609e6f58f3c4f0c4aa5b35549c7e85272e1e870c94d71b18 freshness_status=current supersedes=AIA_2021_OFFICIAL_PDF_SOURCE_READINESS__20260925.md,AIA_2021_42_PAGE_OCR_AUDIT__20260925.md superseded_by=none -->
