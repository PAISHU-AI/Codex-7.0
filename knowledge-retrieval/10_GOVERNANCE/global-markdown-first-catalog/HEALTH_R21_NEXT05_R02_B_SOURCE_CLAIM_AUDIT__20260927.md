# 健康 r21→r22 r02 B：国联行业与 Blackmores 两项核验

- 业务日 2026-09-27（Asia/Shanghai）；负责人 PAISHU；CIO Primary 首验修订；`mutation_authority=false`。[唯一 r02 选择](HEALTH_R21_NEXT05_SELECTION__r02__20260927.md)真 SHA-256 `5b97ba00b75e82feca762d926c2315dae3f6d453557f786e236b85b7c4c0d383`，[r21 JSON](HEALTH_559_EVIDENCE_COVERAGE__r21__20260927.json)真 SHA-256 `61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66`，旧[54 项专项排重](HEALTH_R21_LEGACY_SCOPED_54_RECONCILIATION__20260927.json)真 SHA `cd4dcd1d5518d19e5445eed45ac1672f3cf28914a03fa59b93dd46afbd346b67`。旧初选15及 B 子稿只作失效线索，不作为本次台账输入。本件恰核 B02/B03 两个完整 ID，均当前 `review/internal`、r21 代表主张/同版/权利三字段原为 null。
- 两份正式 MD 与对应登记 SOURCE **转写 Markdown** 分别在健康报告资产的 `10_知识文档_KB/` 与 `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/`，完整路径以 r21 `records[].path` / `source_links[].path` 为准；当前真实字节及来源编号：B02 `KB-71-HEALTH-REPORT-04E31FC3D018` 正式 MD SHA `bdcd1b5833660369f59373f739678cf27d7dc17a036fc9c6913b5e90c7d108a1`、`SRC-20260917-001-0139` 转写 SHA `0870416e5503220e7fb42c7f417ecf65e88c3acb6447f503957a4a90935b8285`；B03 `KB-71-HEALTH-REPORT-0C140EAD54BF` 正式 MD SHA `2945d6b54c981481219db957ef2684fd358deabf084eea3afaad5178572d71b9`、`SRC-20260917-001-0513` 转写 SHA `01eb61ea71e92be39c91c5c8268d19edebe885a83e6cc61eebe4fab99e23c14b`。四个 SHA 与 r21/r02/当前文件逐项相同。历史原件均为 PDF 且已删除，旧 PDF 的登记指纹不可重算，不把转写页数或外网同题页数当原 PDF 真页。

## B02 国联证券保健品行业：旧预测与原底表分开

SOURCE 封面 2021-06-29，77–81 行登记转换 **43 页全 OCR**而文件名标 **42 页**；旧 PDF 缺失，也未取得可实读的国联证券同版原件，不能凭题名消解页差。SOURCE 135、1597–1599 行的 **2025年约3273亿元**是 2021 年所作“未来五年”市场预测，不是 2026 年已实现规模；欧睿/券商模型的原始样本、定义、净口径与图表底表未获核。SOURCE 3963–3964 行是发行人事先书面授权/版权限制，登记本地使用不授商业转载。故本轮 `direct_external_subclaim=null`、`first_party_same_version=null`、权利风险已审；行业规模、法规与投资建议均 `insufficient/not_assessed/hold`，不能被下游当现时医学/金融事实。若未来修复，需当期发行版、底表及授权，且先锁正式 MD/索引现时前态。

## B03 长江 Blackmores：公司财报窄核，第三方插页隔离

SOURCE 89–117 行为长江证券 **2018-12-09** “海外保健品龙头洞察之三”，内印 `1/17`；转换记录 **18 页**，其第 2 页 SOURCE 158–172 行夹“扫码免费领取”的第三方引流插页。旧 PDF 已删、今日无可对比的纯净长江发行版，不能把这 18 页转写授 `first_party_same_version=true`，也不能视插页为长江授权内容。SOURCE 109–117 行的 Blackmores FY2018 营收约6.02亿澳元、净利润约7000万澳元，CIO 实际读取 Blackmores 发布于 ASX 的[2018-08-28 FY2018公告 PDF](https://www.asx.com.au/asxpdf/20180828/pdf/43xr6r3x8m84g4.pdf)，该现时可见 PDF **4 页**，首页概述与第4页表格列 revenue **601,136 千澳元**、NPAT **70,005 千澳元**。这仅支持公司当期财务数量级；不证明长江旧 PDF 同版、市场份额、健康功效、2026 业绩或投资结论。CIO 注意其 PDF 页面索引从 P0 起，第4页即 P3，不把新公告4页误当旧券商报告页数。旧报告和第三方插页的版权/再用权分开，均未获对外发布许可。结论仅该财务窄句 `supported/high/qualified`，其余 `hold`；不能复用先前康宝莱同系列公司的不同底表作为本卡证据。

## 机器汇总与边界

| knowledge_id | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | 定位 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-04E31FC3D018` | null | null | true | B02 SOURCE 77–81、135、1597–1599、3963–3964；旧预测/原表/版权未核。 |
| `KB-71-HEALTH-REPORT-0C140EAD54BF` | true | null | true | B03 SOURCE 89–117、158–172；Blackmores ASX FY2018 PDF 首页及第4页财务表。 |

两项均继续 `review/internal/last_verified_at=null/hold`；一方公开公告只提供一个历史财务窄事实，不授旧券商研报全文、医疗效果、复制、商业外发或向量启用。本件只新增治理证据，不改正式 KB/SOURCE/四索引/status/access、数据库、向量、集合、Provider、Portable、Live、Current、删除或外部发布。

<!-- PAISHU_META created_at=2026-09-27T02:48:51+08:00 updated_at=2026-09-27T02:49:45+08:00 last_verified_at=2026-09-27T02:49:45+08:00 authority_scope=project source_hash=sha256:61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66 freshness_status=blocked-review supersedes=none superseded_by=none -->
