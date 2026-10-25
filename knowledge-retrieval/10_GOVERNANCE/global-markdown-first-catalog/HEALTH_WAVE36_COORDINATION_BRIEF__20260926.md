# 健康行业第二组 18 ID 一方来源核验 · 协同边界

- 业务日：2026-09-26（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 当前基线：`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；前一独立批[Wave18 验收](HEALTH_WAVE18_ACCEPTANCE__20260926.md)真 SHA `91796307de5e594b4ef0385e33359bcfe798e0a1f42e9f226df1a8a909727aa6`。本表 18 个 ID 与 Wave18 及已扫描的实质单项审计报告不重叠。这里的 Wave36 表示第二组 18 项的交付序列，不代表已激活 36 项。
- 只读证据任务，唯一主责复用既有 `paishu-cio-agent`；A/B/C 子任务各独占一份新报告、每组 6 项，主责独占一份集成验收；Root 独占全局控制页。所有人保留其它编辑，不覆盖彼此文件。
- `mutation_authority=false`：不改正式 MD、登记 SOURCE、四索引、根标记、r08、访问级别、数据库、向量、Provider、Portable、Live、Current；不下载新 PDF 冒充历史原件，不自动激活 `review`。

## 精确 18 ID 与当前 MD 指纹

| 组 | knowledge_id 后缀 | r08 当前 MD SHA-256 |
| --- | --- | --- |
| A | `15B69147515F` | `592402aa6e1e53b577ea8c02e2f7bb41730fb01a3e1ae39a06b1e96efec6382f` |
| A | `16CA714B14D2` | `7c33cda1f1310dd7a09b3831b7734bd76f154fa47295199d393508629212711c` |
| A | `1A6469B740E8` | `dce37f8c541878b70e9144ac3a6fe62bf85daeb7d4c6016ba191f26f0842139a` |
| A | `1DF48C46AF40` | `6d580291f11a83baf815eabbffad96a5bf8cbfe2ebb5ead2e22f917bd6710ea6` |
| A | `219E23A62A0C` | `7eb1e19f60e3a31557f07afd091163a69938e7c18b57cc3a2550c634fc8bfa16` |
| A | `21898D5DAC8F` | `608c0c8d156f545c370c08438bda9dba6bd783fa736ce3524d14185d7ff4275d` |
| B | `3AD0DC416B10` | `6375ce4e9f578cb75a11d510645fc925051bf378324a14be087d4a0fa6d53cc5` |
| B | `10DA5FD368D6` | `3c33545f4fe1035b511d74515866b6b3c170fafa7cda1694177509eeb67cde59` |
| B | `1B45FFA14AE3` | `9b442a754e81a1f23aff4fb85ebc98cadddd0d517421f083bf23c1294b790346` |
| B | `2594EFD924EC` | `9be92c243dd7636f513468a65c88a075d3ad6b35955c97d972a4b59f8c5f1dc6` |
| B | `356F2C3279C5` | `90ad009ebec12895dd7eac1adf5d2692f7cd5ea853e20c70f4be6402021c23e2` |
| B | `36FE4369C504` | `ce82d68a3461b7c78409a0f32eacda9177ec053347a66e51febd7cc2a3e3a6fc` |
| C | `011666CBDA17` | `480d76ec9fd903cba79973c54c4993d2cf88d0197a8cd38ef6ec13025a295bb3` |
| C | `015A3C384E00` | `d92fa554e8ccbc9b5ab80b9a6f0c40aecce64b10604c63b5937b31a11480f211` |
| C | `07B86EEF724B` | `ab1dcccf63e51c3f7dbda1f4285d24caaf12c48453bc498c680d1942a4449687` |
| C | `099F04E5BA0C` | `565fac54cfb1d9482d23516d606a2568b615fa6879b38ee1007c24118d743ef4` |
| C | `0AC5ECC9A054` | `dff078ef726fc11d99002acdbb74d2abe2cf7cd7b996fe911ba213ebf5961c40` |
| C | `0F639F7487B8` | `e8e568a9c9365d2020424dde7150f18065f436b45ba45ff884f58ac383c65216` |

## 派发前范围勘误

初稿 A 组 `21A89477CB99` 与 B 组 `0BC5298DBBEA` 虽未命中其它一方来源报告，却已在 `HEALTH_FORECAST_118_SEMANTIC_REVIEW__20260926.md` 逐 ID 人工语义矩阵中处理。CIO 主责在**派发前**发现，旧简报绑定作废且没有子任务写入。保守执行“已处理 ID 不重复”，以 A 组 `21898D5DAC8F`、B 组 `3AD0DC416B10` 替换；两项均为 r08 `review_health_pdf_missing`，其当前 MD 真 SHA 列于执行表。最终执行表对治理目录实质报告的完整后缀扫描包括人工语义矩阵，排除的仅是索引、历史台账、机器队列和模板。三组仍各 6 个唯一 ID。此节保留修订过程，不将初稿 ID 当作已审本批成果。

## 三组任务和验收

- A（养老产品、养老社区、地产）仅写 `HEALTH_WAVE36_A_FIRST_PARTY_AUDIT__20260926.md`；B（医疗与健康产品）仅写 `HEALTH_WAVE36_B_FIRST_PARTY_AUDIT__20260926.md`；C（保健食品、跨境及企业数据）仅写 `HEALTH_WAVE36_C_FIRST_PARTY_AUDIT__20260926.md`。Primary 仅写 `HEALTH_WAVE36_ACCEPTANCE__20260926.md`。
- 每 ID 重新计算当前 MD 与已登记 SOURCE 真 SHA，对照 r08 和资产/全局来源索引；历史原 PDF 缺失与新版可得分开。核能实际读取的一方报告/官网/监管原文，标原发、转载、官方后续资料或第三方线索；搜索摘要与标题不当作已读原文。
- 至少选一个会影响使用的代表主张，写出原转写定位、时间/地区/样本/数字范围、对应一方证据、`supported/partial/misleading/insufficient` 窄判定与 `qualified/hold/exclude` 下游边界；预测不等于实绩，公开可读不等于再版/Provider 许可。没有可读一方材料可明确 `insufficient/hold`，不造页数、哈希、发布日期和权利。
- 三个报告各 6 个且仅 6 个 ID；主责交集 0、并集 18，复核每个当前 MD/SOURCE SHA、访问级别、`last_verified_at`、报告真 SHA 和官方链接，形成唯一集成收据。Root 再独立验收并运行 Markdown-first 和在线 G10。即使报告完成，18 篇仍 `review/internal/pending_review`，不自动向量化或刷新知识有效性。

<!-- PAISHU_META created_at=2026-09-26T11:30:36+08:00 updated_at=2026-09-26T11:32:25+08:00 last_verified_at=2026-09-26T11:32:25+08:00 authority_scope=project-governance-coordination source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
