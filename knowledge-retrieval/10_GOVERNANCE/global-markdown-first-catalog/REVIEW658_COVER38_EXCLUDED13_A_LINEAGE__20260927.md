# REVIEW658 COVER38 excluded13 · A 组四对本地谱系裁决

- 业务日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；仅选定 A 组 4 个完整 `knowledge_id` 及冻结表中的各自 partner。唯一写面为本报告，`mutation_authority=false`。
- 冻结选择 `REVIEW658_COVER38_EXCLUDED13_LINEAGE_SELECTION__20260927.json`，实算 SHA-256 `5ff5d3068ac2b2d84e1e15be2962c1d2aa8b9613a4c591810183884ccf938592`；4 行 `group=A` 的 ID、partner、正式 MD/SOURCE 相对路径和登记哈希均逐项对现存字节。下表的 `target_*`/`partner_*` 路径精确绑定该 JSON 的同名字段，不另造候选路径。
- 方法：本地逐对读取 SOURCE 的元数据及最少必要封面/页标记，用题名、发行者、观察/刊期线索作第一判据；再将按 `## 第 N 页` 分段的**转写正文**逐页比对，使用原文相同页的序号和页面位置作第二判据。未上传任何内部全文或私人字段，未联网。相同转写底层不等于历史 PDF 原字节相同、两份独立发行版次、权利许可、主张有效或现时适用。

## 逐对裁决

1. `KB-71-HEALTH-REPORT-520A68BD3E94` ↔ `KB-71-HEALTH-REPORT-A65F0618404B`：两份 SOURCE 首页面对面同为“参照系”智慧健康养老报告，封面标 2018.4 / 数据截至当月，题名均含 152 家关联企业。目标有 53 个转换页标记，伙伴为 52；首页逐字节相同。目标第 2 页是独立推广/资料分享插页；目标第 3–53 页与伙伴第 2–52 页**51 页逐页逐字节相同且顺序相同**。裁 `same_underlying`（转写报告及插页关系），不是 53 页的另一发行版次。历史两份 PDF 路径均不存在，登记 PDF SHA 不同；插页带来第三方分发与版权风险，不能继承许可。旧 `phase7-health-source-reconciliation/THIRD_PARTY_INSERT_GATE.md` 已把本对列为插页家族，不将这次重复算新外部一方版次。
2. `KB-71-HEALTH-REPORT-7781B5F32CC8` ↔ `KB-71-HEALTH-REPORT-2594EFD924EC`：两份封面转写均有长江证券标识、2010 回顾／2011 策略及近同题，均为 20 个转换页。按相同页号，**18/20 页逐字节相同**，含首、尾及大部分中间页；伙伴第 18、19 页仅是“本页未抽取可用文本”的占位，目标对应两页可读，而非看到不同报告的反证。裁 `same_underlying`（同一转写内容的抽取完整度差异），不声称缺字两页的原始影像相同。两份旧 PDF 路径均不存在，发行方同版原页和精确出刊日仍未得。旧 `HEALTH_R23_COVER38_A_FIRSTPARTY_BIBLIO__20260927.md` 对伙伴仅完成书目/权利风险定位且保持 `hold`；本 ID 不继承主张、权利或正式核验状态。
3. `KB-71-HEALTH-REPORT-A3ABF96F56D8` ↔ `KB-71-HEALTH-REPORT-5B3353732DBE`：两份 SOURCE 的封面均为 2011-12-17 的长江 2012 年度医疗保健策略，27 个转换页的**每一页逐字节同序相同**。裁 `same_underlying`，仅限现存转写；两份登记旧 PDF 哈希不同且路径均不存在。旧 `HEALTH_R20_NEXT29_R02_C_SOURCE_CLAIM_AUDIT__20260927.md` 第 24、41–44、85 行早已说明本 pair 同底层、2011 年预测不等于现时事实、一方同版及许可未得；本轮是重新实算谱系回执，**不增加**一个独立一方版次或新的代表主张通过数。
4. `KB-71-HEALTH-REPORT-BA639EFE4ABA` ↔ `KB-71-HEALTH-REPORT-141E0EA82D50`：两份 SOURCE 元数据均以 IBM 为发行者候选，封面 OCR 同见 IBM 品牌片段，题名均为医疗保健行业数字化重塑，日期元数据均为 null；21 个转换页**逐页逐字节同序相同**。裁 `same_underlying`（现存转写内容），不据品牌片段补造精确发布日期或商业再用许可。两份旧 PDF 路径均不存在，正式适用、调研样本和权利保持 `hold`。

## machine_rows

`path_ref` = 冻结选择 JSON 中相同完整 ID 的 `target_md_path/target_source_links[0].path/partner_md_path/partner_source_links[0].path`；SHA 均为本轮对这些现存路径实算，不是旧 PDF 哈希。`page_evidence` 为 SOURCE Markdown 的转换页序而非本轮下载原 PDF 页数。

| knowledge_id | partner_id | target_md_sha256 | target_source_id | target_source_sha256 | partner_md_sha256 | partner_source_id | partner_source_sha256 | page_evidence | cover_period_issuer | verdict | unresolved | use_policy | path_ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `KB-71-HEALTH-REPORT-520A68BD3E94` | `KB-71-HEALTH-REPORT-A65F0618404B` | `ae13deb57b57f43d1b7fc90a9a5aa8a8e7c7569e9737a5712b04df46d4d00f98` | `SRC-20260917-001-0313` | `c197696f80777c58c65ee56b5f7904f5289edb8d006e0fb412f2ad6ea1002808` | `61e12c6dbe84bfbb3c3e2d8d6ba823730776df04a46021e9b225ffe8afb9bab9` | `SRC-20260917-001-0312` | `57e7db752e134762ac0f6761ca20a1e6d1ca52fd59e27aed027d29dd0a4838f1` | 53↔52；P1同；目标P3–P53=伙伴P2–P52，51页同序；目标P2推广插页 | 参照系、2018.4、152家 | same_underlying | 旧PDF原字节、插页权利、正式刊期、全文主张/现时适用 | hold | selection:A:520A68BD3E94 |
| `KB-71-HEALTH-REPORT-7781B5F32CC8` | `KB-71-HEALTH-REPORT-2594EFD924EC` | `4479a4f235f03f75f6d38ccca2e27ef43e9248a1aee51a8e0e645e553669f74b` | `SRC-20260917-001-0257` | `a83d02e4ea93907a13d9776e5cf2d107db23b60ac28b75acaa240177eb53b097` | `9be92c243dd7636f513468a65c88a075d3ad6b35955c97d972a4b59f8c5f1dc6` | `SRC-20260917-001-0258` | `40523cbd1b0307bc774ee610fb3e5ecafe2c2b8ebb495b4f23752a3eb0982aca` | 20↔20；同页18/20同序；伙伴P18–P19不可抽取、目标可读 | 长江证券、2010回顾/2011策略、精确日null | same_underlying | 旧PDF原字节、缺字页影像、发行方同版、权利/现时适用 | hold | selection:A:7781B5F32CC8 |
| `KB-71-HEALTH-REPORT-A3ABF96F56D8` | `KB-71-HEALTH-REPORT-5B3353732DBE` | `65941d970c3f184ad484113591ad1af107d2a19f2e603e04b0928b80b7dee263` | `SRC-20260917-001-0253` | `0f0d4edc8a86023243c72b92ea5838c809a1f938184e3a639df77451fa18761a` | `7db2d5d3361a6045ee50400a85eb9d49fdc38233bb3b49a6bbb91456f49b337a` | `SRC-20260917-001-0252` | `c983419f345d2f6bf79da687a9dd095b87cd170634e135cba78bb10f5f1913d8` | 27↔27；27/27同页同序逐字节相同 | 长江证券、2011-12-17封面、2012策略 | same_underlying | 旧PDF原字节、一方同版、Wind底表、权利/现时适用 | hold | selection:A:A3ABF96F56D8 |
| `KB-71-HEALTH-REPORT-BA639EFE4ABA` | `KB-71-HEALTH-REPORT-141E0EA82D50` | `069509f65f8d4bf0bd6eaebf31221e2855aebb81d7d6776520f66f97b9a1b14f` | `SRC-20260917-001-0279` | `55222a5b7e46a73109729f4e52b9423fcb6d71aa8e494a1f5d4e0c6a85dd44e6` | `cd92d9f543116299cfdb9545c779ddc2fa1d4a64e082b7a046771e8a1e67c659` | `SRC-20260917-001-0280` | `78cd479e29b6a09dfed7159960cd5f2c14c76f973b47fb78393aa2dfef0bb791` | 21↔21；21/21同页同序逐字节相同 | IBM候选；刊期null | same_underlying | 旧PDF原字节、发行方同版、版权、样本/现时适用 | hold | selection:A:BA639EFE4ABA |

本 A 组 4/4 为**现存转写层**同底层，0 个 `different_period`、0 个 `uncertain`；不代表 4 个新独立报告，也不声称旧原 PDF 内容/版式一致。8 个登记历史 PDF 路径本轮均不存在；登记 SOURCE Markdown 字节 8/8 匹配。所有对象保持 `review/internal`，`source_date`、`last_verified_at`、权利、主张、现时适用及 PAISHU 接受不因谱系裁决而变更。任何版次替代/正式状态变更须另有实际发行方同版、权利与 Owner 审批门。

<!-- PAISHU_META updated_at=2026-09-27T09:39:48+08:00 last_verified_at=2026-09-27T09:39:48+08:00 authority_scope=governance-evidence source_hash=5ff5d3068ac2b2d84e1e15be2962c1d2aa8b9613a4c591810183884ccf938592 freshness_status=current supersedes=none superseded_by=none -->
