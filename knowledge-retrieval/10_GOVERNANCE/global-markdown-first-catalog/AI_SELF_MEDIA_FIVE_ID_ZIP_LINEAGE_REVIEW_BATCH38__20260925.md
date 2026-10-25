# Batch 38｜五份 AI 自媒体工作流的 ZIP—原件—正式知识血缘核验

- 核查时间：2026-09-25 23:18（Asia/Shanghai）；知识库负责人：PAISHU；本证据记录不授予激活、发布或向量写入权限。前态为 [r07 全库处置台账](FULL_CORPUS_DISPOSITION_LEDGER__r07__20260925.md)，JSON 真 SHA-256 `0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207`。
- 有界范围为同一资产 `ai-self-media-workflow-corpus` 中尚未单项核验的五个 `review/pending_review/internal` ID。对五个已登记 ZIP 重算 SHA-256、执行 `unzip -tq`，逐个读取 66 个 ZIP 成员字节，并与 66 个已登记解包 SOURCE 真字节及其资产 SOURCE_INDEX 指纹对照。五份正式 `Core knowledge` 与各自遗留编纂 KB 除首尾空白外相同；这只是本地编纂血缘，不是原平台身份或权利证明。

| 当前知识 ID / 旧 MD 真 SHA-256 | ZIP 来源 ID / 真 SHA-256 | ZIP 成员与登记副本 | 当前主来源核查 |
| --- | --- | --- | --- |
| `KB-65-AIGC-XIAOHONGSHU-PREDICTION-AIGC-E83D3A3ABE7A` / `ad7e682f570cf7dfeb7e78ec0b3dd9ea307be511177b3e6fa814d61510974c1b` | `SRC-20260917-001-0038` / `1b093ed84aca0afaa0f6492bfeb1b4ba818fc79665df738402bcc2a6667f9718` | 37/37；原 MD `0001` | `source_ref` 指向已登记的原 MD；ZIP 尚未列入正式 `source_ids`。 |
| `KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5` / `999ada73231e3debdd57cee695377aabe59321d2d789129c81735ee58309676e` | `SRC-20260917-001-0043` / `fb6369e7f43936875c698b77e28b51c0e6bd4aa1989a1aa86777adf63844f22c` | 4/4；原 MD `0066` | `source_ref` 指向已登记的原 MD；ZIP 尚未列入正式 `source_ids`。 |
| `KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872` / `cd1236869d3a7990a9de3ecd05f08994b71e3c0ab477c4c287c7dc87134fc46a` | `SRC-20260917-001-0045` / `4ea2ec21a19d20924893aba5846d213278e8ee0c3e555b31062edfd1ff719631` | 2/2；原 MD `0071`，SHA `073ac57fbc4002f48730a863238759f838aeacfb722cec9f944b65cb0ab60955` | 当前 `source_ref` 误指图片 `0070`；应指向登记原 MD `0071`，但只可在新知识版本修正。 |
| `KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F` / `d49d66f2d88a293e5421ef3680d5c481e21c64750f9b0e575666e46c6a85a71d` | `SRC-20260917-001-0046` / `a404ed2f9f09a7d2e296800ae3a492717ddff61fe9ee222f00992be6a2c825af` | 9/9；原 MD `0080`，SHA `246287e20115e9f6a41228e517c48d70568701023ee5c854dbe400d15022f71c` | 当前 `source_ref` 误指图片 `0072`；应指向登记原 MD `0080`，但只可在新知识版本修正。 |
| `KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45` / `e99f6d9622ee18692a356ff772a1e238d83624a5aa1645e006b00c064e152518` | `SRC-20260917-001-0039` / `71fef3c868fadc9cd666f3722f18917f55574253c9973709e59c35c464210a64` | 14/14；原 MD `0081` | `source_ref` 指向已登记的原 MD；ZIP 尚未列入正式 `source_ids`。 |

合计 **5/5 ZIP 容器完整、66/66 成员与已登记 SOURCE 副本字节一致、66/66 解包 SOURCE 指纹与资产 SOURCE_INDEX 一致**。五 ZIP 的 `linked_knowledge_ids` 目前仍是 `typed in document frontmatter` 占位；以上严格一对一归属由各遗留 `metadata.yml` 的 `source_archive`、正式 ID 的原 MD 和逐成员字节一致性共同支持。ZIP 中中文成员名的终端乱码不能作为文件身份依据；核对采用成员内容与已登记副本的 SHA 多重集，不据乱码名推断作者。

## 正式状态与未解决问题

- 五份当前正式 MD 的前层状态均为 `review/pending_review/internal`，`source_date=null`、`last_verified_at=null`。Core 机械嵌入的旧内层 YAML 含 `source_status: active`、`updated_at: 2026-07-15`；遗留 `metadata.yml` 的 `last_reviewed: 2026-07-15` 也只代表旧编纂记录，均不能当作当前正式有效性、来源明示日期或 PAISHU 的现时复核签字。
- 五份均沿用旧 `../../current-sources.md` 相对链接，迁到正式 `10_知识文档_KB` 后不能解析。两份 `source_ref` 指向图片，是独立的来源主引用错误。下一版本应只修复这些治理标注，不覆盖旧 v1.0、原 ZIP 或解包 SOURCE。
- 本地字节血缘未确认 Feishu 原页作者、导出者/再用权限、图片及文本版权、个人信息授权，也未核对平台现行规则、产品功能/额度或内容效果。AIGC 研究框架不构成流量预测准确性证明；公众号与爆款拆解模板不构成可直接发布的合规审稿。五份均保持 `review/hold`，不得凭相似文本或 ZIP 一致性激活。

## 下一步有界处置

可在绑定前态与备份后，为上述五个稳定 `knowledge_id` 另建 v1.1 `review` 版本：各追加一份已登记 ZIP 来源 ID；两份修正 `source_ref` 为已登记原 MD；剥离 Core 中误导的旧状态 YAML、改正断链与迁移期适用性说明；同步该资产四索引、全局受影响投影和根 marker，并独立刷新全库处置台账。保持来源日期/核验日期为 null，保持 `internal`，不改知识模板主体，不写数据库、向量、Provider、Portable、Live 或 Current。执行事务前必须另冻精确写集、前态 SHA、目标空位、差异门和仓库外备份；任一前态漂移即停该事务。

<!-- PAISHU_META created_at=2026-09-25T23:18:00+08:00 updated_at=2026-09-25T23:18:00+08:00 last_verified_at=2026-09-25T23:18:00+08:00 authority_scope=project-governance-evidence source_hash=sha256:0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207 freshness_status=current supersedes=none superseded_by=none -->
