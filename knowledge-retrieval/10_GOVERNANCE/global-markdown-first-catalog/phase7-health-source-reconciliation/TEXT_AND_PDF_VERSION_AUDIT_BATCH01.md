# TXT 汇编与八条 PDF 历史指纹差异的只读核验

核查日期：2026-09-24（Asia/Shanghai）。负责人：PAISHU。范围绑定 `INVENTORY_V2.json` 摘要 `e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57`。本报告不改来源、正式知识、索引、访问级别、数据库或向量；网页检索仅用于识别上游线索，不能替换已登记的历史原件。

## 一、`KB-71-HEALTH-REPORT-3FE40F44D1CC`：TXT 汇编

现存的是历史 TXT 的 Markdown 转写，原 `养老文章汇总.txt` 字节缺失。正文含 `�` 替换字符，标题/正文编码信息已损失；可用 ASCII 模式抽出 12 个不同 URL。逐 URL 打开：1 个可读、10 个在当前网页工具中不可访问、1 个返回不支持的二进制内容类型。不可访问不证明页面不存在或内容虚假。

唯一可读的 [新浪科技 2017-11-17 页面](https://tech.sina.com.cn/roll/2017-11-17/doc-ifynwxum2262692.shtml)注明来源为动脉网，讨论当时养老行业的投融资与服务模式；它只证明汇编中这一条链接所指向的页面和历史叙述，不能证明其余 11 条链接、整份 TXT 的作者或汇编日期。`chyxx.com/industry/201802/613928.html` 的域名和路径来自乱码行中的字符串，本轮打开失败，不能认定该页已核实。其余 URL 作为本地转写线索保留，不将搜索摘要冒充原文。

判定：`insufficient / hold`。汇编不是单一研究报告，不应以 `www.chyxx.com` 作为整个知识的发布者，也不应把 12 篇文章合成一份已核验事实。后续如要保留其内容，需找回原 TXT 或逐篇有界重建来源、日期、权利和引用位置；不得覆盖现有 `SRC-20260917-001-0196`。

## 二、8 条知识与 5 份现存 PDF

8 条正式知识均处于 `review`。它们宣称的历史原件 SHA-256 与现存登记 PDF 的真实 SHA-256 **8/8 不同**；这不是现存文件在本轮发生变化。本轮重新计算 5 份不同的现存 PDF：真实字节均与当前登记指纹一致。`pdfinfo` 能读取标题与页数，但本轮没有完成全页内容、图表和当前适用性核验。

| 现存来源与知识 ID 末段 | 本轮本机实算 SHA-256、页数 | 上游字节核查 | 判定 |
|---|---|---|---|
| `SRC-20260922-005/jmylghh.pdf`：`4798`、`D2FC`、`E6FF` | `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331`；75 页。`pdfinfo` 报 xref 重建警告，仍读出页数。 | [中国太保发布页](https://www.cpic.com.cn/c/2021-10-28/1628746.shtml)确认同题白皮书；其[现时下载 URL](https://www.cpic.com.cn/upload/pdf/bxzx/jmylghh.pdf)的 GET 返回 `%PDF-1.4` 且完整下载 SHA-256 为 `c59b4b0ee06b57ba67e033ebc8c5a82b593d63f98b0827be9310a80c312ca129`，**与本地登记文件不同**。HEAD 返回 403，故以成功 GET 的字节为准；不能仅凭差异解释是新版、旧版还是服务端变化。 | `publisher_pdf_bytes_differ / hold`；3 个历史指纹也各不相同，禁止自动合并 ID 或重写登记。 |
| `SRC-20260922-002/a-i7967e.pdf`：`52E9` | `635f779352e2ea31a8e1e4d92feff9c5b22ff4050caf3a992b0752b4a7c0c5bd`；108 页。 | [FAO 目录页](https://www.fao.org/family-farming/detail/en/c/1062954/)确认同题、2017 年及官方 PDF 地址。PDF 下载超时，仅取得部分字节；部分流的哈希**无效且未用于比较**。 | `upstream_identity_candidate / hold`；历史指纹未匹配。 |
| `SRC-20260922-006/ZGRXG9DX.pdf`：`5530`、`74E0` | `6df59d726a2e31320663ce3f778d7d362deff08fc634411845ebf68c097e89a5`；23 页；PDF 元数据题名为 *A booster shot for health and wellness*，作者字段为 Heather Fraser。 | 本轮未取得可字节比较的原发布 PDF。 | `local_pdf_verified_only / hold`；两条不同历史指纹均不匹配，不能仅按标题判为同一历史版本。 |
| `SRC-20260922-004/Summary-of-Third-Expert-Report-2018.pdf`：`7CA4` | `7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa`；116 页。 | [WCRF 正式下载页](https://www.wcrf.org/research-policy/library/diet-and-cancer-report-2018-summary/)指向[当前 PDF](https://www.wcrf.org/wp-content/uploads/2021/02/Summary-of-Third-Expert-Report-2018.pdf)；完整下载实算 SHA-256 与本地登记文件**相同**。 | `publisher_current_bytes_match / hold`；这证实当前登记件与当前官方 PDF 字节一致，**不**证明它等于历史声称指纹，也不授予 2026 年医学结论的适用性。 |
| `SRC-20260922-003/a-i8194e.pdf`：`DF9B` | `76a4e51111006de22fc909e141cf156846189bfc45a1bc50f2faaecfb20e9836`；80 页。 | FAO 资料引用[该 PDF 路径](https://www.fao.org/3/a-i8194e.pdf)，但本轮访问该 URL 返回 HTML 落地页而非 PDF。HTML 哈希**无效且未用于 PDF 比较**。 | `upstream_pdf_unobtained / hold`；历史指纹未匹配。 |

### 对账边界

- `8 条知识 → 5 份现存登记 PDF` 是文件复用关系，不等于 8 条知识语义重复，更不等于可弃用或合并。5 份现存 PDF 的 SHA-256 是当前真实文件指纹；8 个 `claimed_original_sha256` 是不同的历史声明，均不得被覆盖成当前值来制造“匹配”。
- 官方站同题或当前 URL 字节一致，只能支持各自范围的来源血缘。旧报告年份、后来发布版本、PDF 内部创建时间、网页发布时间和知识复核时间必须分开；本轮不刷新任何 `last_verified_at`。
- 继续核验时，优先完成 5 份现存 PDF 的版本/页码/权利对应，再判断 8 份历史原件是否可按原指纹找回。若需新增来源，只能另编来源编号并保留原文件名；不得原地替换已登记 PDF。

<!-- PAISHU_META updated_at=2026-09-24 last_verified_at=2026-09-24 authority_scope=project source_hash=sha256:e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57 freshness_status=current supersedes=none superseded_by=none -->
